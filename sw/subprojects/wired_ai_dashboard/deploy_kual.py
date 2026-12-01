#!/usr/bin/env python3
"""Deploy /mnt/us/extensions/ai_dashboard KUAL extension and verify SIGSTOP/SIGCONT trap recovery."""

from __future__ import annotations

import argparse
import io
import json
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
REMOTE_EXT_DIR = "/mnt/us/extensions/ai_dashboard"


def validate_local_bundle() -> None:
    ET.parse(EXT_SRC / "config.xml")
    menu = json.loads((EXT_SRC / "menu.json").read_text(encoding="utf-8"))
    assert "items" in menu and len(menu["items"]) >= 1
    for sh in ("dashboard_ctl.sh", "touch_stream.sh"):
        assert (EXT_SRC / "bin" / sh).is_file(), f"Missing {sh}"


def deploy(k: KindleSSH) -> list[str]:
    validate_local_bundle()
    buf = io.BytesIO()
    deployed: list[str] = []
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for rel in ("config.xml", "menu.json", "bin/dashboard_ctl.sh", "bin/touch_stream.sh"):
            src = EXT_SRC / rel
            ti = tarfile.TarInfo(name=rel)
            data = src.read_bytes()
            ti.size = len(data)
            ti.mode = 0o755 if rel.startswith("bin/") else 0o644
            tf.addfile(ti, io.BytesIO(data))
            deployed.append(f"{REMOTE_EXT_DIR}/{rel}")

    cmd = (
        f"mkdir -p '{REMOTE_EXT_DIR}/bin' && "
        f"tar -xzf - -C '{REMOTE_EXT_DIR}' && "
        f"chmod 755 '{REMOTE_EXT_DIR}/bin/'*.sh"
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
        # Read first line of evtest banner to prove grab + start completed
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
    parser.add_argument("--verify", action="store_true", help="Deploy and run Step 2.4 verification suite.")
    args = parser.parse_args()
    k = KindleSSH()
    if args.verify:
        print(json.dumps(verify_kual_and_trap(k), indent=2))
    else:
        print(json.dumps({"deployed": deploy(k)}, indent=2))


if __name__ == "__main__":
    main()
