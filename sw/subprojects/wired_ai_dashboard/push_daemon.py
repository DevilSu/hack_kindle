#!/usr/bin/env python3
"""Interactive Stage 2 wired USB dashboard push & cyttsp4_mt touch daemon."""

from __future__ import annotations

import argparse
import json
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.eink_canvas import (  # noqa: E402
    HitboxRegistry,
    Orientation,
    encode_png_bytes,
    logical_to_fb,
)
from sw.common.kindle_ssh import KindleSSH  # noqa: E402
from sw.subprojects.wired_ai_dashboard.collectors import (  # noqa: E402
    DashboardSnapshot,
    collect_snapshot,
    load_dashboard_config,
)
from sw.subprojects.wired_ai_dashboard.deploy_kual import (  # noqa: E402
    REMOTE_EXT_DIR,
    deploy,
)
from sw.subprojects.wired_ai_dashboard.render_dashboard import (  # noqa: E402
    UIState,
    render_dashboard,
)

ORIENT_CYCLE: dict[Orientation, Orientation] = {
    "land_r": "land_l",
    "land_l": "portrait",
    "portrait": "land_r",
}


class EvtestTapDecoder:
    """Stateful Linux Type-B Multi-Touch evtest line parser for Cypress cyttsp4_mt."""

    _HDR_CODE_RE = re.compile(r"Event code\s+(\d+)\s+\(([A-Z0-9_]+)\)")
    _HDR_VAL_RE = re.compile(r"^\s*Value\s+(-?\d+)")
    _EV_RE = re.compile(r"code\s+(\d+)\s+\(([A-Z0-9_]+)\),\s+value\s+(-?\d+)")

    def __init__(self) -> None:
        self.cur_slot: int = 0
        self.slot_x: dict[int, int] = {0: 0}
        self.slot_y: dict[int, int] = {0: 0}
        self.finger_down: bool = False
        self.pending_down: bool = False
        self._hdr_code: str | None = None

    def feed_line(self, line: str) -> tuple[int, int] | None:
        """Process one evtest stdout line; return (x_fb, y_fb) once per finger tap-down."""
        s = line.strip()
        if not s:
            return None

        # Parse initial evtest axis state dump before capture starts
        hm = self._HDR_CODE_RE.search(s)
        if hm:
            self._hdr_code = hm.group(2)
            return None
        vm = self._HDR_VAL_RE.match(line)
        if vm and self._hdr_code:
            val = int(vm.group(1))
            if self._hdr_code == "ABS_MT_SLOT":
                self.cur_slot = max(0, val)
            elif self._hdr_code == "ABS_MT_POSITION_X":
                self.slot_x[self.cur_slot] = val
            elif self._hdr_code == "ABS_MT_POSITION_Y":
                self.slot_y[self.cur_slot] = val
            self._hdr_code = None
            return None

        if "SYN_REPORT" in s:
            if self.pending_down:
                self.pending_down = False
                self.finger_down = True
                return (self.slot_x.get(0, 0), self.slot_y.get(0, 0))
            return None

        em = self._EV_RE.search(s)
        if not em:
            return None

        code_name = em.group(2)
        val = int(em.group(3))

        if code_name == "ABS_MT_SLOT":
            self.cur_slot = max(0, val)
        elif code_name == "ABS_MT_POSITION_X":
            self.slot_x[self.cur_slot] = val
        elif code_name == "ABS_MT_POSITION_Y":
            self.slot_y[self.cur_slot] = val
        elif code_name == "ABS_MT_TRACKING_ID" and self.cur_slot == 0:
            if val >= 0 and not self.finger_down:
                self.pending_down = True
            elif val < 0:
                self.finger_down = False
                self.pending_down = False
        elif code_name == "BTN_TOUCH":
            if val == 1 and not self.finger_down:
                self.pending_down = True
            elif val == 0:
                self.finger_down = False
                self.pending_down = False

        return None


class WiredDashboardDaemon:
    """Coordinates snapshot collection, XL-1 rendering, FBInk draws, and evtest touch actions."""

    def __init__(
        self,
        *,
        refresh_sec: float | None = None,
        initial_orient: Orientation | None = None,
        exit_on_rdr: bool = False,
    ) -> None:
        self.cfg = load_dashboard_config()
        self.k = KindleSSH()
        self.refresh_sec = (
            float(self.cfg.get("refresh_interval_sec", 0))
            if refresh_sec is None
            else float(refresh_sec)
        )
        orient: Orientation = initial_orient or self.cfg.get("default_orientation", "land_r")
        self.state = UIState(
            orientation=orient,
            repo_page=0,
            carousel_idx=0,
            fl_intensity=int(self.cfg.get("fl_intensity", 0)),
        )
        self.gc16_every = max(1, int(self.cfg.get("gc16_every_n_frames", 15)))
        self.debounce_sec = float(self.cfg.get("touch_debounce_ms", 220)) / 1000.0
        self.exit_on_rdr = exit_on_rdr

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self.snapshot: DashboardSnapshot | None = None
        self.hitboxes: HitboxRegistry = HitboxRegistry()
        self.frames_since_gc16: int = 0
        self.last_tap_ts: float = 0.0
        self._touch_proc: subprocess.Popen[str] | None = None

    def refresh_snapshot(self) -> DashboardSnapshot:
        ping_ms = self.k.measure_ping_ms(count=1)
        batt = self.k.read_battery()
        snap = collect_snapshot(usb_ping_ms=ping_ms, pw3_battery=batt, config=self.cfg)
        with self._lock:
            self.snapshot = snap
        return snap

    def render_and_push(self, *, force_gc16: bool = False, reason: str = "init") -> float:
        t0 = time.monotonic()
        with self._lock:
            snap = self.snapshot
        if snap is None:
            snap = self.refresh_snapshot()

        with self._lock:
            _, fb_img, reg = render_dashboard(snap, self.state)
            self.hitboxes = reg
            do_gc16 = force_gc16 or (self.frames_since_gc16 >= self.gc16_every)
            if do_gc16:
                self.frames_since_gc16 = 0
            else:
                self.frames_since_gc16 += 1
            png_bytes = encode_png_bytes(fb_img)
            orient = self.state.orientation
            pg = self.state.repo_page
            tot_pg = self.state.total_repo_pages(len(snap.repos))
            c_idx = self.state.carousel_idx
            bl_off = self.state.fl_intensity <= 0

        self.k.push_png_and_draw(png_bytes, full_flash=do_gc16, ensure_backlight_off=bl_off)
        elapsed = round(time.monotonic() - t0, 3)
        print(
            f"[dashboard] drew reason={reason} orient={orient} page={pg + 1}/{tot_pg} "
            f"carousel={c_idx + 1}/3 waveform={'GC16' if do_gc16 else 'GL16'} dt={elapsed}s",
            flush=True,
        )
        return elapsed

    def apply_action(self, action_id: str) -> str:
        """Mutate UIState for a hitbox action and return 'redraw_gl16' | 'redraw_gc16' | 'exit_reader'."""
        with self._lock:
            repo_cnt = len(self.snapshot.repos) if self.snapshot else 7
            tot_pages = self.state.total_repo_pages(repo_cnt)
            if action_id == "reader_exit":
                return "exit_reader"
            if action_id == "force_refresh":
                return "force_sync_gc16"
            if action_id == "side_flip":
                self.state.orientation = ORIENT_CYCLE[self.state.orientation]
                self.state.repo_page = 0
                return "redraw_gc16"
            if action_id == "repo_next":
                self.state.repo_page = (self.state.repo_page + 1) % tot_pages
                return "redraw_gl16"
            if action_id == "repo_prev":
                self.state.repo_page = (self.state.repo_page - 1) % tot_pages
                return "redraw_gl16"
            if action_id == "carousel_next":
                self.state.carousel_idx = (self.state.carousel_idx + 1) % 3
                return "redraw_gl16"
            if action_id == "carousel_prev":
                self.state.carousel_idx = (self.state.carousel_idx - 1) % 3
                return "redraw_gl16"
        return "noop"

    def _close_touch_stream(self) -> None:
        proc = self._touch_proc
        self._touch_proc = None
        if proc is None:
            return
        if proc.stdin:
            try:
                proc.stdin.write("\x03")
                proc.stdin.flush()
            except OSError:
                pass
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except Exception:
            proc.kill()

    def _read_remote_state(self) -> tuple[str, Orientation]:
        try:
            raw = self.k.run_text(
                f"cat '{REMOTE_EXT_DIR}/state.json' 2>/dev/null || echo '{{}}'"
            )
            data = json.loads(raw.splitlines()[-1])
            mode = str(data.get("mode", "wired"))
            orient_raw = str(data.get("orientation", self.state.orientation))
            orient: Orientation = (
                orient_raw if orient_raw in ("land_r", "land_l", "portrait") else "land_r"
            )
            return mode, orient
        except Exception:
            return "wired", self.state.orientation

    def _periodic_worker(self) -> None:
        while not self._stop_event.wait(timeout=max(5.0, self.refresh_sec)):
            if self.refresh_sec <= 0 or self._touch_proc is None:
                continue
            try:
                self.refresh_snapshot()
                self.render_and_push(force_gc16=False, reason="periodic")
            except Exception as exc:
                print(f"[dashboard] periodic refresh warning: {exc}", flush=True)

    def run_forever(self) -> int:
        deploy(self.k)
        self.refresh_snapshot()

        if self.refresh_sec > 0:
            t = threading.Thread(target=self._periodic_worker, daemon=True)
            t.start()

        def _sig_handler(_signum: int, _frame: object) -> None:
            self._stop_event.set()
            self._close_touch_stream()

        signal.signal(signal.SIGINT, _sig_handler)
        signal.signal(signal.SIGTERM, _sig_handler)

        print(
            f"[dashboard] starting wired interactive session "
            f"(orient={self.state.orientation}, refresh_sec={self.refresh_sec})",
            flush=True,
        )

        try:
            while not self._stop_event.is_set():
                # Attach exclusive touch stream (starts dashboard_ctl.sh + evtest --grab)
                self._touch_proc = self.k.open_touch_stream(
                    f"'{REMOTE_EXT_DIR}/bin/touch_stream.sh' '{self.state.orientation}'"
                )
                # Wait for evtest startup line so dashboard_ctl.sh start has finished pausing UI
                if self._touch_proc.stdout:
                    first = self._touch_proc.stdout.readline()
                    if not first:
                        time.sleep(1.0)
                        continue

                self.render_and_push(force_gc16=True, reason="session_start")
                decoder = EvtestTapDecoder()
                exited_to_reader = False

                assert self._touch_proc.stdout is not None
                for line in self._touch_proc.stdout:
                    if self._stop_event.is_set():
                        break
                    tap = decoder.feed_line(line)
                    if tap is None:
                        continue
                    now = time.monotonic()
                    if (now - self.last_tap_ts) < self.debounce_sec:
                        continue

                    x_fb, y_fb = tap
                    with self._lock:
                        orient = self.state.orientation
                        action = self.hitboxes.hit_test_fb(x_fb, y_fb, orient)

                    print(
                        f"[dashboard] tap fb=({x_fb}, {y_fb}) orient={orient} -> action={action}",
                        flush=True,
                    )
                    if action is None:
                        continue

                    self.last_tap_ts = now
                    outcome = self.apply_action(action)
                    if outcome == "exit_reader":
                        exited_to_reader = True
                        print("[dashboard] RDR tapped -> resuming Kindle Reader UI", flush=True)
                        break
                    if outcome == "force_sync_gc16":
                        self.refresh_snapshot()
                        self.render_and_push(force_gc16=True, reason="force_refresh")
                    elif outcome == "redraw_gc16":
                        self.k.run_text(
                            f"'{REMOTE_EXT_DIR}/bin/dashboard_ctl.sh' orient '{self.state.orientation}'"
                        )
                        self.render_and_push(force_gc16=True, reason=action)
                    elif outcome == "redraw_gl16":
                        self.render_and_push(force_gc16=False, reason=action)

                self._close_touch_stream()

                if self._stop_event.is_set():
                    break

                if exited_to_reader:
                    if self.exit_on_rdr:
                        break
                    print(
                        "[dashboard] Kindle is in Reader mode; watching state.json "
                        "(tap KUAL -> AI Workstation Dashboard -> Start Wired to re-enter)...",
                        flush=True,
                    )
                    while not self._stop_event.wait(timeout=2.0):
                        mode, picked_orient = self._read_remote_state()
                        if mode == "wired":
                            with self._lock:
                                self.state.orientation = picked_orient
                                self.state.repo_page = 0
                            self.refresh_snapshot()
                            break
                else:
                    # Stream dropped unexpectedly; brief backoff before reconnecting
                    time.sleep(1.5)
        finally:
            self._close_touch_stream()

        return 0


def run_verify_loop() -> int:
    """Step 2.5 automated verification: synthetic MT-B packet replay + live PW3 frame push."""
    daemon = WiredDashboardDaemon(refresh_sec=0, initial_orient="land_r", exit_on_rdr=True)
    deploy(daemon.k)
    snap = daemon.refresh_snapshot()
    _, _, reg = render_dashboard(snap, daemon.state)
    daemon.hitboxes = reg

    # 1. Verify EvtestTapDecoder handles repeated same-coordinate taps (MT Type-B axis persistence)
    hb_next = next(h for h in reg.boxes if h.action_id == "repo_next")
    cx_l, cy_l = hb_next.center
    xfb, yfb = logical_to_fb(cx_l, cy_l, "land_r")

    dec = EvtestTapDecoder()
    # Tap 1 sets X and Y
    tap1_lines = [
        "Event code 47 (ABS_MT_SLOT)",
        "   Value      0",
        f"Event: time 1.0, type 3 (EV_ABS), code 57 (ABS_MT_TRACKING_ID), value 10",
        f"Event: time 1.0, type 3 (EV_ABS), code 53 (ABS_MT_POSITION_X), value {xfb}",
        f"Event: time 1.0, type 3 (EV_ABS), code 54 (ABS_MT_POSITION_Y), value {yfb}",
        "Event: time 1.0, type 1 (EV_KEY), code 330 (BTN_TOUCH), value 1",
        "Event: time 1.0, -------------- SYN_REPORT ------------",
        "Event: time 1.1, type 3 (EV_ABS), code 57 (ABS_MT_TRACKING_ID), value -1",
        "Event: time 1.1, type 1 (EV_KEY), code 330 (BTN_TOUCH), value 0",
        "Event: time 1.1, -------------- SYN_REPORT ------------",
        # Tap 2 at EXACT SAME X/Y (kernel omits unchanged ABS_MT_POSITION_X/Y!)
        "Event: time 2.0, type 3 (EV_ABS), code 57 (ABS_MT_TRACKING_ID), value 11",
        "Event: time 2.0, type 1 (EV_KEY), code 330 (BTN_TOUCH), value 1",
        "Event: time 2.0, -------------- SYN_REPORT ------------",
    ]
    emitted = [pt for ln in tap1_lines if (pt := dec.feed_line(ln)) is not None]
    assert emitted == [(xfb, yfb), (xfb, yfb)], f"MT-B persistence failed: {emitted}"
    assert reg.hit_test_fb(*emitted[0], "land_r") == "repo_next"

    # Verify action transitions across force_refresh, repo_next, carousel_next, side_flip, reader_exit
    assert daemon.apply_action("force_refresh") == "force_sync_gc16"
    assert daemon.apply_action("repo_next") == "redraw_gl16" and daemon.state.repo_page == 1
    assert daemon.apply_action("carousel_next") == "redraw_gl16" and daemon.state.carousel_idx == 1
    assert daemon.apply_action("side_flip") == "redraw_gc16" and daemon.state.orientation == "land_l"
    assert daemon.apply_action("reader_exit") == "exit_reader"

    # Reset state to land_r page 0 carousel 0 and measure live GC16 + GL16 push latency on PW3
    daemon.state = UIState(orientation="land_r", repo_page=0, carousel_idx=0, fl_intensity=0)
    daemon.k.wake_and_prevent_screensaver(fl_intensity=0)
    dt_gc16 = daemon.render_and_push(force_gc16=True, reason="verify_gc16")
    dt_gl16 = daemon.render_and_push(force_gc16=False, reason="verify_gl16")
    assert dt_gc16 < 3.0 and dt_gl16 < 3.0, (dt_gc16, dt_gl16)

    print(
        json.dumps(
            {
                "status": "VERIFIED PASS",
                "mt_b_same_coord_taps_decoded": len(emitted),
                "gc16_push_sec": dt_gc16,
                "gl16_push_sec": dt_gl16,
            },
            indent=2,
        )
    )
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2 wired AI dashboard push & touch daemon.")
    parser.add_argument(
        "--refresh-sec",
        type=float,
        default=None,
        help="Periodic telemetry refresh interval in seconds (0 = static snapshot, buttons live).",
    )
    parser.add_argument(
        "--orient",
        choices=["land_r", "land_l", "portrait"],
        default=None,
        help="Initial screen orientation.",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Render and push one frame without starting touch capture.",
    )
    parser.add_argument(
        "--exit-on-rdr",
        action="store_true",
        help="Terminate daemon process when RDR button is tapped instead of waiting for KUAL restart.",
    )
    parser.add_argument(
        "--verify-loop",
        action="store_true",
        help="Run Step 2.5 synthetic touch + live hardware push verification.",
    )
    args = parser.parse_args()

    if args.verify_loop:
        raise SystemExit(run_verify_loop())

    daemon = WiredDashboardDaemon(
        refresh_sec=args.refresh_sec,
        initial_orient=args.orient,
        exit_on_rdr=args.exit_on_rdr,
    )
    if args.once:
        daemon.k.wake_and_prevent_screensaver(fl_intensity=daemon.state.fl_intensity)
        daemon.refresh_snapshot()
        daemon.render_and_push(force_gc16=True, reason="once")
        return

    raise SystemExit(daemon.run_forever())


if __name__ == "__main__":
    main()
