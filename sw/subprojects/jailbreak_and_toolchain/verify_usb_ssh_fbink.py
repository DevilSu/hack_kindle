#!/usr/bin/env python3
"""Bootstrap wired SSH keys, verify PW3 OTA lock, and run FBInk smoke test."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
PROFILE_PATH = REPO_ROOT / "hw" / "common" / "pw3_hardware_profile.json"
SSH_DIR = REPO_ROOT / "downloads" / "ssh"
KEY_PATH = SSH_DIR / "id_ed25519_kindle"
PUB_PATH = SSH_DIR / "id_ed25519_kindle.pub"
KNOWN_HOSTS_PATH = SSH_DIR / "known_hosts"
CARD_PNG_PATH = (
    REPO_ROOT / "hw" / "subprojects" / "jailbreak_and_toolchain" / "stage1_smoke_card.png"
)

FONT_REGULAR_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
)
FONT_BOLD_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
)


def load_font(candidates: tuple[str, ...], size: int) -> ImageFont.ImageFont:
    """Load a TrueType monospace font at the requested size, with fallback."""
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def ensure_ssh_keypair() -> None:
    """Create a dedicated gitignored Ed25519 SSH keypair for Kindle access."""
    SSH_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(SSH_DIR, stat.S_IRWXU)
    if not KEY_PATH.is_file() or not PUB_PATH.is_file():
        subprocess.run(
            [
                "ssh-keygen",
                "-t",
                "ed25519",
                "-N",
                "",
                "-C",
                "hack_kindle_usbnet",
                "-f",
                str(KEY_PATH),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    os.chmod(KEY_PATH, stat.S_IRUSR | stat.S_IWUSR)
    os.chmod(PUB_PATH, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


def base_ssh_args(target: str, batch_mode: bool = True) -> list[str]:
    """Build hardened OpenSSH CLI flags compatible with Dropbear on PW3."""
    args = [
        "ssh",
        "-F",
        "/dev/null",
        "-i",
        str(KEY_PATH),
        "-o",
        "ConnectTimeout=5",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        f"UserKnownHostsFile={KNOWN_HOSTS_PATH}",
        "-o",
        "HostKeyAlgorithms=+ssh-rsa,ssh-ed25519",
        "-o",
        "PubkeyAcceptedAlgorithms=+ssh-rsa,ssh-ed25519",
    ]
    if batch_mode:
        args.extend(["-o", "BatchMode=yes"])
    args.append(target)
    return args


def run_ssh(
    target: str,
    remote_cmd: str,
    *,
    batch_mode: bool = True,
    input_bytes: bytes | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    """Execute a command over SSH on the Kindle."""
    cmd = base_ssh_args(target, batch_mode=batch_mode) + [remote_cmd]
    return subprocess.run(
        cmd,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        timeout=20,
    )


def ensure_authorized_key(target: str) -> bool:
    """Ensure our dedicated Ed25519 pubkey works via BatchMode=yes SSH."""
    probe = run_ssh(target, "true", batch_mode=True)
    if probe.returncode == 0:
        return False

    pubkey = PUB_PATH.read_text(encoding="utf-8").strip()
    fd, askpass_name = tempfile.mkstemp(prefix="kindle_askpass_", text=True)
    askpass_path = Path(askpass_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/sh\nprintf '\\n'\n")
        os.chmod(askpass_path, stat.S_IRWXU)

        ask_env = os.environ.copy()
        ask_env["SSH_ASKPASS"] = str(askpass_path)
        ask_env["SSH_ASKPASS_REQUIRE"] = "force"
        ask_env.setdefault("DISPLAY", ":0")

        install_cmd = (
            "mkdir -p /mnt/us/usbnet/etc && "
            "touch /mnt/us/usbnet/etc/authorized_keys && "
            "grep -Fqx \"$1\" /mnt/us/usbnet/etc/authorized_keys || "
            "printf '%s\\n' \"$1\" >> /mnt/us/usbnet/etc/authorized_keys && "
            "chmod 600 /mnt/us/usbnet/etc/authorized_keys"
        )
        # Pass pubkey safely via stdin so shell quoting cannot break.
        remote = (
            "mkdir -p /mnt/us/usbnet/etc && "
            "KEY=$(cat) && "
            "touch /mnt/us/usbnet/etc/authorized_keys && "
            "grep -Fqx \"$KEY\" /mnt/us/usbnet/etc/authorized_keys || "
            "printf '%s\\n' \"$KEY\" >> /mnt/us/usbnet/etc/authorized_keys && "
            "chmod 600 /mnt/us/usbnet/etc/authorized_keys"
        )
        _ = install_cmd
        push = run_ssh(
            target,
            remote,
            batch_mode=False,
            input_bytes=(pubkey + "\n").encode("utf-8"),
            env=ask_env,
        )
        if push.returncode != 0:
            raise RuntimeError(
                f"Failed to install SSH public key ({push.returncode}): "
                f"{push.stderr.decode('utf-8', errors='replace').strip()}"
            )
    finally:
        askpass_path.unlink(missing_ok=True)

    verify = run_ssh(target, "true", batch_mode=True)
    if verify.returncode != 0:
        raise RuntimeError(
            "BatchMode SSH still failed after installing authorized_keys: "
            + verify.stderr.decode("utf-8", errors="replace").strip()
        )
    return True


def measure_ping(host_ip: str) -> dict:
    """Run a 3-packet ICMP ping test over the wired USB interface."""
    proc = subprocess.run(
        ["ping", "-c", "3", "-W", "1", host_ip],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=10,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Ping to {host_ip} failed ({proc.returncode}): {proc.stderr.strip()}"
        )
    rtt_match = re.search(
        r"rtt min/avg/max/mdev = ([0-9.]+)/([0-9.]+)/([0-9.]+)/([0-9.]+) ms",
        proc.stdout,
    )
    return {
        "packets": 3,
        "loss_pct": 0 if "0% packet loss" in proc.stdout else None,
        "rtt_ms": {
            "min": float(rtt_match.group(1)),
            "avg": float(rtt_match.group(2)),
            "max": float(rtt_match.group(3)),
            "mdev": float(rtt_match.group(4)),
        }
        if rtt_match
        else proc.stdout.strip(),
    }


def ssh_text(target: str, cmd: str) -> str:
    """Run an SSH command and return stripped UTF-8 stdout, raising on failure."""
    res = run_ssh(target, cmd, batch_mode=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"SSH command failed ({res.returncode}) for `{cmd}`: "
            f"{res.stderr.decode('utf-8', errors='replace').strip()}"
        )
    return res.stdout.decode("utf-8", errors="replace").strip()


def parse_fbink_eval(raw_eval: str) -> dict:
    """Parse `fbink -e` shell KEY=VALUE; pairs (with JSON fallback)."""
    stripped = raw_eval.strip()
    if stripped.startswith("{"):
        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            pass
    parsed: dict[str, object] = {}
    for token in stripped.split(";"):
        token = token.strip()
        if "=" not in token:
            continue
        key, val = token.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val.startswith("'") and val.endswith("'"):
            parsed[key] = val[1:-1]
        elif val.isdigit():
            parsed[key] = int(val)
        else:
            parsed[key] = val
    return parsed


def probe_fbink(target: str, candidates: list[str]) -> tuple[str, str, dict]:
    """Find a working fbink executable and read its version + screen geometry."""
    for path in candidates:
        ver_res = run_ssh(
            target,
            f"[ -e '{path}' ] && chmod +x '{path}' 2>/dev/null; '{path}' -V 2>&1 | head -n 1",
            batch_mode=True,
        )
        if ver_res.returncode != 0:
            continue
        eval_res = run_ssh(target, f"'{path}' -e", batch_mode=True)
        if eval_res.returncode != 0:
            continue
        version_line = ver_res.stdout.decode("utf-8", errors="replace").strip()
        raw_eval = eval_res.stdout.decode("utf-8", errors="replace").strip()
        geom = parse_fbink_eval(raw_eval)
        return path, version_line, geom
    raise RuntimeError(f"No working fbink binary found in {candidates}")


def render_smoke_card(
    width: int,
    height: int,
    *,
    firmware: str,
    kmc_version: str,
    fbink_version: str,
    rtt_avg_ms: float | None,
    ota_locked: bool,
    battery_line: str,
    mem_line: str,
    out_path: Path,
) -> None:
    """Render a crisp 1072x1448 8-bit grayscale Stage 1 verification card PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("L", (width, height), color=255)
    draw = ImageDraw.Draw(img)

    font_title = load_font(FONT_BOLD_CANDIDATES, 54)
    font_sub = load_font(FONT_BOLD_CANDIDATES, 36)
    font_body = load_font(FONT_REGULAR_CANDIDATES, 32)
    font_small = load_font(FONT_REGULAR_CANDIDATES, 26)

    # Outer frame & top header bar
    draw.rectangle([28, 28, width - 28, height - 28], outline=0, width=6)
    draw.rectangle([28, 28, width - 28, 210], fill=0)
    draw.text((64, 58), "HACK_KINDLE // STAGE 1 OK", fill=255, font=font_title)
    draw.text(
        (64, 134),
        "PW3 (1072 x 1448 @ 300 PPI) | USB g_ether + FBInk",
        fill=220,
        font=font_small,
    )

    y = 260
    rows = [
        ("FIRMWARE", firmware),
        ("JAILBREAK", f"WinterBreak / jb.sh ({kmc_version})"),
        ("OTA LOCK", "ACTIVE (otaupd.bck + otav3.bck)" if ota_locked else "UNVERIFIED"),
        ("USB SSH", f"USB RNDIS (RTT {rtt_avg_ms:.2f} ms)" if rtt_avg_ms is not None else "USB RNDIS"),
        ("FBINK", fbink_version),
        ("MEMORY", mem_line),
        ("BATTERY", battery_line),
    ]

    for label, value in rows:
        draw.text((64, y), f"{label:<11}:", fill=0, font=font_sub)
        draw.text((340, y + 3), value[:33], fill=30, font=font_body)
        y += 74
        draw.line([64, y - 16, width - 64, y - 16], fill=180, width=2)

    # E-ink 16-level grayscale ramp calibration strip
    y += 28
    draw.text((64, y), "16-LEVEL GRAYSCALE CALIBRATION STRIP", fill=0, font=font_sub)
    y += 60
    bar_x0 = 64
    bar_w = (width - 128) // 16
    for idx in range(16):
        shade = min(255, idx * 17)
        x0 = bar_x0 + idx * bar_w
        draw.rectangle([x0, y, x0 + bar_w - 4, y + 96], fill=shade, outline=0, width=2)

    y += 140
    draw.rectangle([64, y, width - 64, y + 200], fill=240, outline=0, width=4)
    draw.text((92, y + 32), "NEXT UP: STAGE 2 (wired_ai_dashboard)", fill=0, font=font_sub)
    draw.text((92, y + 92), "- Antigravity token usage & quota reset", fill=20, font=font_body)
    draw.text((92, y + 140), "- projects_with_AI stage tracker via FBInk", fill=20, font=font_body)

    ts = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    draw.text(
        (64, height - 92),
        f"Verified from host via USB RNDIS | {ts}",
        fill=60,
        font=font_small,
    )
    img.save(out_path, format="PNG", optimize=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify PW3 wired USBNetwork SSH, OTA lock, and FBInk smoke card."
    )
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Run read-only SSH & geometry checks without pushing the PNG test card",
    )
    parser.add_argument(
        "--render-demo-card",
        action="store_true",
        help="Regenerate sanitized Stage 1 smoke card PNG locally without SSH.",
    )
    args = parser.parse_args()

    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    kindle_ip = profile["usbnet"]["kindle_ip"]
    ssh_user = profile["usbnet"]["ssh_user"]
    target = f"{ssh_user}@{kindle_ip}"
    width = int(profile["display"]["width_px"])
    height = int(profile["display"]["height_px"])

    if args.render_demo_card:
        render_smoke_card(
            width,
            height,
            firmware="Kindle 5.13.7",
            kmc_version="v2.6.0",
            fbink_version="v1.25.0-179-gacf31a3 (Muscat)",
            rtt_avg_ms=0.43,
            ota_locked=True,
            battery_line="98% | 4.20V | Full (1400 mAh)",
            mem_line="Total 502 MB | Free 128 MB",
            out_path=CARD_PNG_PATH,
        )
        return 0

    ensure_ssh_keypair()
    key_newly_installed = ensure_authorized_key(target)
    ping_stats = measure_ping(kindle_ip)

    pretty_version = ssh_text(target, "cat /etc/prettyversion.txt")
    uname_str = ssh_text(target, "uname -a")
    kmc_version = ssh_text(
        target, "cat /var/local/kmc/version 2>/dev/null || echo unknown"
    )
    jailbroken_txt = ssh_text(
        target, "cat /mnt/us/documents/JAILBROKEN.txt 2>/dev/null || true"
    )

    ota_ls = ssh_text(target, "ls -la /usr/bin/otaupd* /usr/bin/otav3* 2>&1 || true")
    ota_active_check = ssh_text(
        target,
        "python3 -c '' 2>/dev/null; "
        "printf 'otaupd=%s otaupd.bck=%s otav3=%s otav3.bck=%s\\n' "
        "\"$( [ -e /usr/bin/otaupd ] && echo YES || echo NO )\" "
        "\"$( [ -e /usr/bin/otaupd.bck ] && echo YES || echo NO )\" "
        "\"$( [ -e /usr/bin/otav3 ] && echo YES || echo NO )\" "
        "\"$( [ -e /usr/bin/otav3.bck ] && echo YES || echo NO )\"",
    )
    ota_locked = (
        "otaupd=NO" in ota_active_check
        and "otaupd.bck=YES" in ota_active_check
        and "otav3=NO" in ota_active_check
        and "otav3.bck=YES" in ota_active_check
    )
    if not ota_locked:
        raise AssertionError(f"OTA binaries are NOT locked: {ota_active_check}\n{ota_ls}")

    mrpackages_bins = ssh_text(
        target, "ls -1 /mnt/us/mrpackages/*.bin 2>/dev/null || true"
    )
    mrpi_log_tail = ssh_text(
        target, "tail -n 20 /mnt/us/extensions/MRInstaller/log/mrinstaller.log 2>/dev/null || true"
    )

    meminfo_raw = ssh_text(
        target, "grep -E '^(MemTotal|MemFree|Buffers|Cached):' /proc/meminfo"
    )
    mem_vals = {}
    for line in meminfo_raw.splitlines():
        parts = line.replace(":", "").split()
        if len(parts) >= 2:
            mem_vals[parts[0]] = int(parts[1]) // 1024
    mem_line = (
        f"Total {mem_vals.get('MemTotal', '?')} MB | Free {mem_vals.get('MemFree', '?')} MB"
    )

    battery_raw = ssh_text(
        target,
        "for d in /sys/class/power_supply/*; do "
        "if [ -f \"$d/capacity\" ]; then "
        "printf '%s cap=%s%% volt_uv=%s status=%s cycles=%s mAh=%s\\n' \"$(basename \"$d\")\" "
        "\"$(cat \"$d/capacity\" 2>/dev/null)\" "
        "\"$(cat \"$d/voltage_now\" 2>/dev/null)\" "
        "\"$(cat \"$d/status\" 2>/dev/null)\" "
        "\"$(cat \"$d/cycle_count\" 2>/dev/null || echo '?')\" "
        "\"$(cat \"$d/charge_full\" 2>/dev/null || echo '?')\"; "
        "fi; "
        "done; true",
    )
    battery_line = "unavailable"
    if battery_raw:
        kv = dict(part.split("=", 1) for part in battery_raw.splitlines()[0].split() if "=" in part)
        volt_raw = kv.get("volt_uv", "")
        if volt_raw.isdigit():
            v_num = int(volt_raw)
            volt_v = f"{v_num / 1000:.2f}V" if v_num < 100_000 else f"{v_num / 1_000_000:.2f}V"
        else:
            volt_v = "?"
        mah = kv.get("charge_full", kv.get("mAh", "?"))
        battery_line = f"{kv.get('cap', '?')} | {volt_v} | {kv.get('status', '?')} ({mah} mAh)"

    fbink_bin, fbink_version, fbink_geom = probe_fbink(
        target, profile["kindle_paths"]["fbink_candidates"]
    )
    fbink_short = f"{fbink_geom.get('FBINK_VERSION', 'ok')} ({fbink_geom.get('deviceCodename', 'PW3')})"
    view_w = fbink_geom.get("viewWidth") or fbink_geom.get("screenWidth")
    view_h = fbink_geom.get("viewHeight") or fbink_geom.get("screenHeight")
    if view_w != width or view_h != height:
        raise AssertionError(
            f"FBInk geometry mismatch: got {view_w}x{view_h}, expected {width}x{height} ({fbink_geom})"
        )

    render_status = "skipped (--no-render)"
    if not args.no_render:
        rtt_avg = (
            ping_stats["rtt_ms"]["avg"]
            if isinstance(ping_stats.get("rtt_ms"), dict)
            else None
        )
        render_smoke_card(
            width,
            height,
            firmware=pretty_version,
            kmc_version=kmc_version,
            fbink_version=fbink_short,
            rtt_avg_ms=rtt_avg,
            ota_locked=ota_locked,
            battery_line=battery_line,
            mem_line=mem_line,
            out_path=CARD_PNG_PATH,
        )
        png_bytes = CARD_PNG_PATH.read_bytes()
        upload = run_ssh(
            target,
            "cat > /tmp/stage1_smoke_card.png",
            batch_mode=True,
            input_bytes=png_bytes,
        )
        if upload.returncode != 0:
            raise RuntimeError(
                f"Failed to stream smoke card PNG: "
                f"{upload.stderr.decode('utf-8', errors='replace').strip()}"
            )
        draw_res = run_ssh(
            target,
            f"'{fbink_bin}' -c -f -g file=/tmp/stage1_smoke_card.png",
            batch_mode=True,
        )
        if draw_res.returncode != 0:
            raise RuntimeError(
                f"FBInk render failed ({draw_res.returncode}): "
                f"{draw_res.stderr.decode('utf-8', errors='replace').strip()}"
            )
        render_status = (
            f"VERIFIED ({len(png_bytes)} B PNG -> {fbink_bin} -c -f)"
        )

    report = {
        "status": "VERIFIED PASS",
        "target": target,
        "ssh_key_newly_installed": key_newly_installed,
        "ping": ping_stats,
        "prettyversion": pretty_version,
        "uname": uname_str,
        "kmc_version": kmc_version,
        "jailbroken_marker_present": bool(jailbroken_txt),
        "ota_lock": {
            "locked": ota_locked,
            "flags": ota_active_check,
            "ls": ota_ls.splitlines(),
        },
        "mrpackages_leftover_bins": [
            line for line in mrpackages_bins.splitlines() if line.strip()
        ],
        "mrpi_log_tail": mrpi_log_tail.splitlines(),
        "memory_mb": mem_vals,
        "battery": battery_raw.splitlines(),
        "fbink": {
            "binary": fbink_bin,
            "version": fbink_version,
            "geometry": fbink_geom,
            "smoke_render": render_status,
            "smoke_png_relpath": str(CARD_PNG_PATH.relative_to(REPO_ROOT)),
        },
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
