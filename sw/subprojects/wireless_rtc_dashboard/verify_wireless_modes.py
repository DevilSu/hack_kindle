#!/usr/bin/env python3
"""Stage 3 automated hardware verification for Mode 3B (Lua cordless touch) & Mode 3A (MAX77696 RTC)."""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.kindle_ssh import KindleSSH  # noqa: E402
from sw.subprojects.wired_ai_dashboard.deploy_kual import (  # noqa: E402
    REMOTE_EXT_DIR,
    deploy,
    detect_host_lan_ip,
)
from sw.subprojects.wireless_rtc_dashboard.http_frame_server import (  # noqa: E402
    load_wireless_config,
)


def _fetch_local_health(port: int) -> dict[str, Any]:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def _fetch_local_layout(port: int, orient: str) -> dict[str, Any]:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/layout.json?orient={orient}", timeout=5) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


def _box_center(layout: dict[str, Any], action: str) -> tuple[int, int]:
    hb = next(b for b in layout["hitboxes"] if b["action"] == action)
    return ((int(hb["x0"]) + int(hb["x1"])) // 2, (int(hb["y0"]) + int(hb["y1"])) // 2)


def _build_evtest_tap_block(t_sec: int, tracking_id: int, x_fb: int, y_fb: int) -> str:
    return (
        f"Event: time {t_sec}.100000, type 3 (EV_ABS), code 57 (ABS_MT_TRACKING_ID), value {tracking_id}\n"
        f"Event: time {t_sec}.100000, type 3 (EV_ABS), code 53 (ABS_MT_POSITION_X), value {x_fb}\n"
        f"Event: time {t_sec}.100000, type 3 (EV_ABS), code 54 (ABS_MT_POSITION_Y), value {y_fb}\n"
        f"Event: time {t_sec}.100000, type 1 (EV_KEY), code 330 (BTN_TOUCH), value 1\n"
        f"Event: time {t_sec}.100000, -------------- SYN_REPORT ------------\n"
        f"Event: time {t_sec}.180000, type 3 (EV_ABS), code 57 (ABS_MT_TRACKING_ID), value -1\n"
        f"Event: time {t_sec}.180000, type 1 (EV_KEY), code 330 (BTN_TOUCH), value 0\n"
        f"Event: time {t_sec}.180000, -------------- SYN_REPORT ------------\n"
    )


def verify_lua_mode_3b(k: KindleSSH, port: int, lan_ip: str) -> dict[str, Any]:
    """Step 3.2: Verify PW3 Lua 5.1.4 client pulls PORTRAIT over wlan0 & executes [SYNC], NEXT, SIDE, RDR."""
    h_before = _fetch_local_health(port)
    seq_before = int(h_before["snapshot_seq"])

    # Measure direct PW3 -> host:8766 curl round-trip time over 2.4 GHz Wi-Fi
    t_curl0 = time.monotonic()
    pw3_health_raw = k.run_text(f"/usr/bin/curl -fsS --connect-timeout 4 'http://{lan_ip}:{port}/healthz'")
    wlan_rtt_ms = round((time.monotonic() - t_curl0) * 1000.0, 2)
    pw3_health = json.loads(pw3_health_raw)
    assert pw3_health["status"] == "ok" and pw3_health["default_orientation"] == "portrait"

    p_layout = _fetch_local_layout(port, "portrait")
    lr_layout = _fetch_local_layout(port, "land_r")

    sync_xy = _box_center(p_layout, "force_refresh")
    next_xy = _box_center(p_layout, "repo_next")
    flip_xy = _box_center(p_layout, "side_flip")
    # After side_flip from portrait -> land_r, RDR is at land_r's reader_exit coordinates!
    rdr_lr_xy = _box_center(lr_layout, "reader_exit")

    replay_txt = (
        "Event code 47 (ABS_MT_SLOT)\n   Value      0\n"
        + _build_evtest_tap_block(100, 1, *sync_xy)
        + _build_evtest_tap_block(101, 2, *next_xy)
        + _build_evtest_tap_block(102, 3, *flip_xy)
        + _build_evtest_tap_block(103, 4, *rdr_lr_xy)
    )
    k.run("cat > /var/tmp/test_lua_3b.evtest", input_bytes=replay_txt.encode("utf-8"), check=True)

    # Pause Kindle UI, run wireless_client.lua in default orientation (PORTRAIT!), and inspect logs + exit code
    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' start portrait")
    t0 = time.monotonic()
    proc = k.run(
        f"/usr/bin/lua '{REMOTE_EXT_DIR}/bin/wireless_client.lua' "
        "--replay-file /var/tmp/test_lua_3b.evtest; "
        "printf 'LUA_RC=%s\\n' \"$?\"; "
        "rm -f /var/tmp/test_lua_3b.evtest",
        timeout=35.0,
        check=True,
    )
    total_lua_sec = round(time.monotonic() - t0, 3)
    lua_out = proc.stdout.decode("utf-8", errors="replace")

    assert "drew reason=wireless_start orient=portrait page=1/7" in lua_out, lua_out
    assert "action=force_refresh" in lua_out and "drew reason=sync_tap orient=portrait" in lua_out, lua_out
    assert "action=repo_next" in lua_out and "drew reason=repo_next orient=portrait page=2/7" in lua_out, lua_out
    assert "action=side_flip" in lua_out and "drew reason=side_flip orient=land_r page=1/4" in lua_out, lua_out
    assert "action=reader_exit" in lua_out and "LUA_RC=42" in lua_out, lua_out

    bl = k.read_backlight_sysfs()
    assert bl["actual"] == 0 and bl["bl_power"] == 4, f"Backlight leak in Mode 3B: {bl}"

    # Verify [SYNC] tap actually incremented snapshot_seq on host HTTP server!
    h_after = _fetch_local_health(port)
    seq_after = int(h_after["snapshot_seq"])
    assert seq_after > seq_before, f"Expected [SYNC] force=1 to advance snapshot_seq ({seq_before} -> {seq_after})"

    # Also test real background Mode 3B KUAL launch + clean stop recovery
    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' start_wireless_touch portrait")
    time.sleep(2.2)
    pty_check = k.run_text(
        "ps aux | grep -E 'wireless_client\\.lua|evtest' | grep -v grep || true"
    )
    assert "wireless_client.lua" in pty_check and "evtest" in pty_check, f"Mode 3B daemon not live: {pty_check}"

    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' stop")
    st_after = k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' status")
    assert "preventScreenSaver=0" in st_after, st_after
    for ln in st_after.splitlines():
        if ln.startswith("proc="):
            assert "stat=T" not in ln, f"Reader proc still paused after stop: {st_after}"

    return {
        "step": "3.2_mode_3b_lua",
        "status": "VERIFIED PASS",
        "wlan_healthz_rtt_ms": wlan_rtt_ms,
        "five_frame_sequence_sec": total_lua_sec,
        "snapshot_seq_before_after_sync": [seq_before, seq_after],
        "backlight_sysfs": bl,
        "verified_actions": ["wireless_start(portrait)", "force_refresh([SYNC])", "repo_next(2/7)", "side_flip(land_r)", "reader_exit(RDR)"],
    }


def verify_rtc_mode_3a(k: KindleSSH, port: int) -> dict[str, Any]:
    """Step 3.3: Verify MAX77696 rtc1/wakealarm arm/clear, PORTRAIT pull, bl_power=4, & early-wake window."""
    h_before = _fetch_local_health(port)
    seq_before = int(h_before["snapshot_seq"])

    p_layout = _fetch_local_layout(port, "portrait")
    sync_xy = _box_center(p_layout, "force_refresh")
    rdr_xy = _box_center(p_layout, "reader_exit")
    replay_rtc = (
        "Event code 47 (ABS_MT_SLOT)\n   Value      0\n"
        + _build_evtest_tap_block(200, 10, *sync_xy)
        + _build_evtest_tap_block(201, 11, *rdr_xy)
    )
    k.run("cat > /var/tmp/test_rtc_3a.evtest", input_bytes=replay_rtc.encode("utf-8"), check=True)

    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' start portrait")
    t0 = time.monotonic()
    out = k.run_text(
        f"'{REMOTE_EXT_DIR}/bin/rtc_pull_loop.sh' --verify-rtc --replay-file /var/tmp/test_rtc_3a.evtest; "
        "rm -f /var/tmp/test_rtc_3a.evtest",
        timeout=30.0,
    )
    rtc_elapsed = round(time.monotonic() - t0, 3)

    assert "RTC_VERIFY " in out and "cleared=empty" in out, out
    assert "BL_VERIFY actual=0 bl_power=4" in out, out
    assert "EARLY_WAKE_BRANCH=taken" in out, out
    assert "EARLY_WAKE_WINDOW_EXIT=42" in out, out

    h_after = _fetch_local_health(port)
    seq_after = int(h_after["snapshot_seq"])
    assert seq_after > seq_before, f"Expected early-wake [SYNC] to increment snapshot_seq: {seq_before} -> {seq_after}"

    # Return cleanly to Reader UI and verify 0 residual wakealarm on rtc1
    k.run_text(f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' stop")
    residual_wake = k.run_text("cat /sys/class/rtc/rtc1/wakealarm 2>/dev/null || true").strip()
    assert residual_wake == "", f"Residual rtc1 wakealarm after stop: {residual_wake!r}"

    return {
        "step": "3.3_mode_3a_rtc",
        "status": "VERIFIED PASS",
        "rtc_verify_elapsed_sec": rtc_elapsed,
        "residual_rtc1_wakealarm": residual_wake,
        "early_wake_sync_seq": [seq_before, seq_after],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Stage 3 cordless Mode 3B (Lua) and Mode 3A (RTC).")
    parser.add_argument("--check-lua", action="store_true", help="Run Step 3.2 Lua cordless client verification.")
    parser.add_argument("--check-rtc", action="store_true", help="Run Step 3.3 MAX77696 RTC loop verification.")
    args = parser.parse_args()

    run_lua = args.check_lua or (not args.check_lua and not args.check_rtc)
    run_rtc = args.check_rtc or (not args.check_lua and not args.check_rtc)

    wcfg = load_wireless_config()
    port = int(wcfg.get("http_port", 8766))
    lan_ip = detect_host_lan_ip()

    k = KindleSSH()
    deployed = deploy(k, lan_ip=lan_ip)

    results: dict[str, Any] = {
        "deployed_count": len(deployed),
        "http_port": port,
    }
    if run_lua:
        results["mode_3b"] = verify_lua_mode_3b(k, port=port, lan_ip=lan_ip)
    if run_rtc:
        results["mode_3a"] = verify_rtc_mode_3a(k, port=port)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
