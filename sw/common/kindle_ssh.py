#!/usr/bin/env python3
"""Shared sandbox-safe OpenSSH, FBInk framebuffer push, LIPC powerd, and evtest helper."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
PROFILE_PATH = REPO_ROOT / "hw" / "common" / "pw3_hardware_profile.json"
SSH_DIR = REPO_ROOT / "downloads" / "ssh"
PRIV_KEY_PATH = SSH_DIR / "id_ed25519_kindle"
KNOWN_HOSTS_PATH = SSH_DIR / "known_hosts"
CONTROL_SOCK_TEMPLATE = "/tmp/hack_kindle_ssh_%h_%p"


def load_hardware_profile(profile_path: Path = PROFILE_PATH) -> dict[str, Any]:
    return json.loads(profile_path.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class KindleTarget:
    host: str
    user: str = "root"
    port: int = 22
    fbink_bin: str = "/mnt/us/usbnet/bin/fbink"
    evtest_bin: str = "/mnt/us/usbnet/bin/evtest"
    touch_dev: str = "/dev/input/event1"

    @classmethod
    def from_profile(cls, profile: dict[str, Any] | None = None) -> KindleTarget:
        prof = profile or load_hardware_profile()
        usb = prof["usbnet"]
        touch = prof["touch"]
        fbink_list = prof["kindle_paths"]["fbink_candidates"]
        return cls(
            host=usb["kindle_ip"],
            user=usb["ssh_user"],
            port=int(usb["ssh_port"]),
            fbink_bin=fbink_list[0],
            evtest_bin=touch["evtest_bin"],
            touch_dev=touch["device_node"],
        )


def build_ssh_args(
    target: KindleTarget,
    *,
    tty: bool = False,
    use_mux: bool = True,
    connect_timeout: int = 4,
) -> list[str]:
    args = [
        "ssh",
        "-F",
        "/dev/null",
        "-p",
        str(target.port),
        "-i",
        str(PRIV_KEY_PATH),
        "-o",
        "BatchMode=yes",
        "-o",
        "LogLevel=ERROR",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        f"UserKnownHostsFile={KNOWN_HOSTS_PATH}",
        "-o",
        f"ConnectTimeout={connect_timeout}",
        "-o",
        "HostKeyAlgorithms=+ssh-rsa,ssh-ed25519",
        "-o",
        "PubkeyAcceptedAlgorithms=+ssh-rsa,ssh-ed25519",
    ]
    if use_mux:
        args.extend(
            [
                "-o",
                "ControlMaster=auto",
                "-o",
                f"ControlPath={CONTROL_SOCK_TEMPLATE}",
                "-o",
                "ControlPersist=300",
            ]
        )
    if tty:
        args.append("-tt")
    args.append(f"{target.user}@{target.host}")
    return args


class KindleSSH:
    """Thin wrapper over OpenSSH for fast PW3 command execution, PNG blits, and touch capture."""

    def __init__(self, target: KindleTarget | None = None) -> None:
        self.profile = load_hardware_profile()
        self.target = target or KindleTarget.from_profile(self.profile)

    def run(
        self,
        remote_cmd: str,
        *,
        input_bytes: bytes | None = None,
        timeout: float = 12.0,
        check: bool = True,
        use_mux: bool = True,
    ) -> subprocess.CompletedProcess[bytes]:
        cmd = build_ssh_args(self.target, tty=False, use_mux=use_mux) + [remote_cmd]
        proc = subprocess.run(
            cmd,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
        if check and proc.returncode != 0:
            err = proc.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"SSH command failed ({proc.returncode}): {remote_cmd!r} -> {err}")
        return proc

    def run_text(self, remote_cmd: str, *, timeout: float = 10.0) -> str:
        res = self.run(remote_cmd, timeout=timeout, check=True)
        return res.stdout.decode("utf-8", errors="replace").strip()

    def measure_ping_ms(self, count: int = 2) -> float | None:
        proc = subprocess.run(
            ["ping", "-c", str(count), "-W", "1", self.target.host],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return None
        m = re.search(r"=\s*[\d.]+/([\d.]+)/[\d.]+/[\d.]+\s*ms", proc.stdout)
        return float(m.group(1)) if m else None

    def probe_fbink(self) -> dict[str, Any]:
        raw = self.run_text(f"'{self.target.fbink_bin}' -e")
        parsed: dict[str, Any] = {}
        for item in raw.split(";"):
            item = item.strip()
            if "=" not in item:
                continue
            k, v = item.split("=", 1)
            v_clean = v.strip().strip("'\"")
            parsed[k.strip()] = int(v_clean) if v_clean.lstrip("-").isdigit() else v_clean
        return parsed

    def read_battery(self) -> dict[str, Any]:
        script = (
            "for d in /sys/class/power_supply/*battery* /sys/class/power_supply/*; do "
            "if [ -f \"$d/capacity\" ]; then "
            "printf 'cap=%s volt=%s status=%s\\n' "
            "\"$(cat \"$d/capacity\" 2>/dev/null || echo 0)\" "
            "\"$(cat \"$d/voltage_now\" 2>/dev/null || echo 0)\" "
            "\"$(cat \"$d/status\" 2>/dev/null || echo Unknown)\"; "
            "break; "
            "fi; "
            "done; true"
        )
        line = self.run_text(script)
        kv = dict(p.split("=", 1) for p in line.split() if "=" in p)
        cap = int(kv.get("cap", "0") or 0)
        v_raw = int(kv.get("volt", "0") or 0)
        volt_v = (v_raw / 1000.0) if v_raw < 100_000 else (v_raw / 1_000_000.0)
        return {
            "capacity_pct": cap,
            "voltage_v": round(volt_v, 2),
            "status": kv.get("status", "Unknown"),
        }

    def get_frontlight(self) -> int:
        out = self.run_text("lipc-get-prop com.lab126.powerd flIntensity")
        return int(out.splitlines()[-1].strip())

    def set_frontlight(self, level: int) -> None:
        """Set frontlight; level 0 enforces true 0mA hardware cut via max77696-bl sysfs (powerd clamps flIntensity=0 to raw=1)."""
        lvl = max(0, min(24, int(level)))
        if lvl == 0:
            self.run_text(
                "lipc-set-prop com.lab126.powerd flIntensity 0 && "
                "echo 0 > /sys/class/backlight/max77696-bl/brightness && "
                "echo 4 > /sys/class/backlight/max77696-bl/bl_power"
            )
        else:
            self.run_text(
                "echo 0 > /sys/class/backlight/max77696-bl/bl_power && "
                f"lipc-set-prop com.lab126.powerd flIntensity {lvl}"
            )

    def read_backlight_sysfs(self) -> dict[str, int]:
        out = self.run_text(
            "printf 'bl=%s actual=%s bl_power=%s\\n' "
            "\"$(cat /sys/class/backlight/max77696-bl/brightness)\" "
            "\"$(cat /sys/class/backlight/max77696-bl/actual_brightness)\" "
            "\"$(cat /sys/class/backlight/max77696-bl/bl_power)\""
        )
        kv = dict(p.split("=", 1) for p in out.split() if "=" in p)
        return {k: int(v) for k, v in kv.items()}

    def get_powerd_state(self) -> str:
        return self.run_text("lipc-get-prop com.lab126.powerd state").splitlines()[-1].strip()

    def wake_and_prevent_screensaver(self, fl_intensity: int | None = 0) -> str:
        if fl_intensity is None:
            fl_cmd = ""
        elif fl_intensity <= 0:
            fl_cmd = (
                "lipc-set-prop com.lab126.powerd flIntensity 0 && "
                "echo 0 > /sys/class/backlight/max77696-bl/brightness && "
                "echo 4 > /sys/class/backlight/max77696-bl/bl_power && "
            )
        else:
            lvl = min(24, int(fl_intensity))
            fl_cmd = (
                "echo 0 > /sys/class/backlight/max77696-bl/bl_power && "
                f"lipc-set-prop com.lab126.powerd flIntensity {lvl} && "
            )
        cmd = (
            "st=$(lipc-get-prop com.lab126.powerd state); "
            "if [ \"$st\" != \"active\" ]; then /usr/bin/powerd_test -p; sleep 0.8; fi; "
            "lipc-set-prop com.lab126.powerd preventScreenSaver 1 && "
            f"{fl_cmd}"
            "lipc-get-prop com.lab126.powerd state"
        )
        return self.run_text(cmd).splitlines()[-1].strip()

    def push_png_and_draw(
        self,
        png_bytes: bytes,
        *,
        full_flash: bool = False,
        ensure_backlight_off: bool = True,
        remote_tmp: str = "/tmp/ai_dashboard_frame.png",
    ) -> None:
        flags = "-q -c -f" if full_flash else "-q -f"
        bl_guard = (
            " && echo 0 > /sys/class/backlight/max77696-bl/brightness"
            " && echo 4 > /sys/class/backlight/max77696-bl/bl_power"
            if ensure_backlight_off
            else ""
        )
        cmd = f"cat > {remote_tmp} && '{self.target.fbink_bin}' {flags} -g file={remote_tmp}{bl_guard}"
        self.run(cmd, input_bytes=png_bytes, timeout=12.0, check=True)

    def open_touch_stream(self, remote_script: str | None = None) -> subprocess.Popen[str]:
        """Start line-buffered PTY SSH session running either touch_stream.sh or evtest --grab."""
        remote = remote_script or f"'{self.target.evtest_bin}' --grab '{self.target.touch_dev}'"
        # Do NOT multiplex interactive -tt stream onto the non-PTY ControlMaster socket
        cmd = build_ssh_args(self.target, tty=True, use_mux=False) + [remote]
        return subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )


def run_self_test() -> int:
    k = KindleSSH()
    prof = k.profile
    assert prof["touch"]["driver"] == "cyttsp4_mt"
    assert prof["touch"]["x_max"] == 1071 and prof["touch"]["y_max"] == 1447
    assert set(prof["display"]["orientations"].keys()) == {"land_r", "land_l", "portrait"}

    ping_ms = k.measure_ping_ms()
    fb = k.probe_fbink()
    assert fb.get("viewWidth") == 1072 and fb.get("viewHeight") == 1448, fb

    batt = k.read_battery()
    assert 0 <= batt["capacity_pct"] <= 100
    assert 3.0 <= batt["voltage_v"] <= 4.5, batt

    touch_check = k.run_text(
        f"test -c '{k.target.touch_dev}' && test -x '{k.target.evtest_bin}' && "
        "cat /sys/class/input/event1/device/name"
    )
    assert "cyttsp4_mt" in touch_check, touch_check

    prev_fl = k.get_frontlight()
    k.set_frontlight(0)
    bl_zero = k.read_backlight_sysfs()
    assert bl_zero["bl"] == 0 and bl_zero["actual"] == 0 and bl_zero["bl_power"] == 4, bl_zero
    k.set_frontlight(prev_fl)

    report = {
        "status": "VERIFIED PASS",
        "kindle_ip": k.target.host,
        "ping_avg_ms": ping_ms,
        "fbink": {
            "version": fb.get("FBINK_VERSION"),
            "width": fb.get("viewWidth"),
            "height": fb.get("viewHeight"),
            "codename": fb.get("deviceCodename"),
        },
        "touch_driver": touch_check.splitlines()[-1].strip(),
        "battery": batt,
        "true_off_backlight_sysfs": bl_zero,
        "restored_fl_intensity": prev_fl,
    }
    print(json.dumps(report, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Kindle PW3 SSH & FBInk transport helper.")
    parser.add_argument("--self-test", action="store_true", help="Run Step 2.1 hardware & schema check.")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(run_self_test())


if __name__ == "__main__":
    main()
