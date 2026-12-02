#!/usr/bin/env python3
"""Deploy /mnt/us/extensions/ai_dashboard KUAL extension (wired + wireless) and verify trap recovery."""

from __future__ import annotations

import argparse
import io
import json
import socket
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.kindle_ssh import KindleSSH  # noqa: E402

EXT_SRC = Path(__file__).resolve().parent / "kual_extension"
WIRELESS_CFG_PATH = REPO_ROOT / "sw" / "subprojects" / "wireless_rtc_dashboard" / "wireless_config.json"
REMOTE_EXT_DIR = "/mnt/us/extensions/ai_dashboard"

BUNDLE_FILES = (
    "config.xml",
    "menu.json",
    "bin/dashboard_ctl.sh",
    "bin/touch_stream.sh",
    "bin/ev_pty_stream.sh",
    "bin/wireless_client.lua",
    "bin/rtc_pull_loop.sh",
)


def detect_host_lan_ip() -> str:
    """Discover the Linux host's primary LAN IPv4 address via UDP route lookup (zero packets sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    if ip.startswith("127.") or ip.startswith("192.168.15."):
        raise RuntimeError(f"Expected Wi-Fi/LAN IPv4 address, got {ip}")
    return ip


def build_wireless_endpoint_conf(lan_ip: str | None = None) -> str:
    wcfg = json.loads(WIRELESS_CFG_PATH.read_text(encoding="utf-8")) if WIRELESS_CFG_PATH.is_file() else {}
    host_ip = lan_ip or detect_host_lan_ip()
    port = int(wcfg.get("http_port", 8766))
    orient = str(wcfg.get("default_wireless_orientation", "portrait"))
    refresh_sec = int(wcfg.get("refresh_interval_sec", 300))
    gc16_every = int(wcfg.get("gc16_every_n_pulls", 12))
    window_sec = int(wcfg.get("onkey_touch_window_sec", 20))
    return (
        f'SERVER_URL="http://{host_ip}:{port}"\n'
        f'DEFAULT_ORIENT="{orient}"\n'
        f'REFRESH_SEC="{refresh_sec}"\n'
        f'GC16_EVERY="{gc16_every}"\n'
        f'WINDOW_SEC="{window_sec}"\n'
    )


def validate_local_bundle() -> None:
    ET.parse(EXT_SRC / "config.xml")
    menu = json.loads((EXT_SRC / "menu.json").read_text(encoding="utf-8"))
    assert "items" in menu and len(menu["items"]) >= 1
    for rel in BUNDLE_FILES:
        assert (EXT_SRC / rel).is_file(), f"Missing {rel}"


def deploy(k: KindleSSH, *, lan_ip: str | None = None) -> list[str]:
    validate_local_bundle()
    buf = io.BytesIO()
    deployed: list[str] = []
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for rel in BUNDLE_FILES:
            src = EXT_SRC / rel
            ti = tarfile.TarInfo(name=rel)
            data = src.read_bytes()
            ti.size = len(data)
            ti.mode = 0o755 if rel.startswith("bin/") else 0o644
            tf.addfile(ti, io.BytesIO(data))
            deployed.append(f"{REMOTE_EXT_DIR}/{rel}")

        # Generate gitignored wireless_endpoint.conf in-memory for target Kindle deployment
        conf_bytes = build_wireless_endpoint_conf(lan_ip=lan_ip).encode("utf-8")
        ti_conf = tarfile.TarInfo(name="wireless_endpoint.conf")
        ti_conf.size = len(conf_bytes)
        ti_conf.mode = 0o644
        tf.addfile(ti_conf, io.BytesIO(conf_bytes))
        deployed.append(f"{REMOTE_EXT_DIR}/wireless_endpoint.conf")

    cmd = (
        f"mkdir -p '{REMOTE_EXT_DIR}/bin' && "
        f"tar -xzf - -C '{REMOTE_EXT_DIR}' && "
        f"chmod 755 '{REMOTE_EXT_DIR}/bin/'*.sh '{REMOTE_EXT_DIR}/bin/'*.lua && "
        "rm -f /var/tmp/KUAL.cache && "
        "if [ -f /mnt/us/documents/KUAL.sh ]; then "
        "sed -i \"s|^nohup sh -c 'sleep [0-9]*; lipc-set-prop com.lab126.appmgrd start app://com.mobileread.ixtab.kindlelauncher'.*|nohup sh -c 'sleep 2; lipc-set-prop com.lab126.appmgrd start app://com.mobileread.ixtab.kindlelauncher' </dev/null >/dev/null 2>\\&1 \\&|\" /mnt/us/documents/KUAL.sh; "
        "fi"
    )
    k.run(cmd, input_bytes=buf.getvalue(), timeout=15.0, check=True)
    return deployed


def _parse_proc_states(status_text: str) -> dict[str, str]:
    states: dict[str, str] = {}
    for line in status_text.splitlines():
        if line.startswith("proc="):
            kv = dict(p.split("=", 1) for p in line.split() if "=" in p)
            states[kv["proc"]] = kv["stat"]
    return states


def verify_kual_and_trap(k: KindleSSH) -> dict[str, object]:
    deployed = deploy(k)

    # 1. Test explicit start -> status (procs must enter state 'T') -> stop (procs resume != 'T')
    t0 = time.monotonic()
    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' start land_r")
    st_paused = k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' status")
    paused_map = _parse_proc_states(st_paused)
    assert paused_map, f"Expected Reader UI procs on PW3, got: {st_paused}"
    assert all(v == "T" for v in paused_map.values()), f"Expected SIGSTOP ('T'), got {paused_map}"
    assert "preventScreenSaver=1" in st_paused, st_paused

    t_stop0 = time.monotonic()
    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' stop")
    stop_elapsed = round(time.monotonic() - t_stop0, 3)
    st_resumed = k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' status")
    resumed_map = _parse_proc_states(st_resumed)
    assert all(v != "T" for v in resumed_map.values()), f"Expected resumed procs, got {resumed_map}"

    # 2. Test disconnect safety trap: start touch_stream.sh over PTY, verify 'T', kill SSH, verify auto-resume!
    stream = k.open_touch_stream(f"'{REMOTE_EXT_DIR}/bin/touch_stream.sh' land_r")
    try:
        banner = stream.stdout.readline() if stream.stdout else ""
        assert "Input driver version" in banner, f"Unexpected banner: {banner!r}"
        during_stream = _parse_proc_states(k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' status"))
        assert all(v == "T" for v in during_stream.values()), during_stream
    finally:
        if stream.stdin:
            try:
                stream.stdin.write("\x03")
                stream.stdin.flush()
            except OSError:
                pass
        stream.terminate()
        stream.wait(timeout=5)

    time.sleep(0.6)
    after_kill_raw = k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' status")
    after_kill_map = _parse_proc_states(after_kill_raw)
    assert all(v != "T" for v in after_kill_map.values()), f"Trap failed to resume UI: {after_kill_map}"
    assert "preventScreenSaver=0" in after_kill_raw, after_kill_raw

    return {
        "status": "VERIFIED PASS",
        "deployed_files": deployed,
        "paused_states": paused_map,
        "resumed_states_after_stop": resumed_map,
        "resumed_states_after_ssh_kill_trap": after_kill_map,
        "stop_resume_latency_sec": stop_elapsed,
        "total_verify_sec": round(time.monotonic() - t0, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deploy and verify Kindle KUAL dashboard extension.")
    parser.add_argument("--lan-ip", default=None, help="Explicit host LAN IPv4 address for wireless_endpoint.conf.")
    parser.add_argument("--verify", action="store_true", help="Deploy and run KUAL trap verification suite.")
    args = parser.parse_args()
    k = KindleSSH()
    if args.verify:
        print(json.dumps(verify_kual_and_trap(k), indent=2))
    else:
        print(json.dumps({"deployed": deploy(k, lan_ip=args.lan_ip)}, indent=2))


if __name__ == "__main__":
    main()
