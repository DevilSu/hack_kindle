#!/usr/bin/env python3
"""Stage 3 host LAN HTTP frame & framebuffer hitbox server (:8766) for cordless PW3 modes."""

from __future__ import annotations

import argparse
import dataclasses
import io
import json
import signal
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.eink_canvas import (  # noqa: E402
    FB_HEIGHT,
    FB_WIDTH,
    Orientation,
    encode_png_bytes,
    logical_to_fb,
)
from sw.subprojects.wired_ai_dashboard.collectors import (  # noqa: E402
    DashboardSnapshot,
    build_demo_snapshot,
    collect_snapshot,
    load_dashboard_config,
)
from sw.subprojects.wired_ai_dashboard.render_dashboard import (  # noqa: E402
    UIState,
    render_dashboard,
)

WIRELESS_CONFIG_PATH = Path(__file__).resolve().parent / "wireless_config.json"
HW_STAGE3_OUT_DIR = REPO_ROOT / "hw" / "subprojects" / "wireless_rtc_dashboard"


def load_wireless_config(path: Path = WIRELESS_CONFIG_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _normalize_voltage_v(raw: str | None) -> float | None:
    if raw is None or raw == "":
        return None
    try:
        val = float(raw)
    except ValueError:
        return None
    if val <= 0:
        return None
    if val >= 100_000:
        return round(val / 1_000_000.0, 2)
    if val >= 100:
        return round(val / 1000.0, 2)
    return round(val, 2)


def _normalize_current_ma(raw: str | None) -> float | None:
    if raw is None or raw == "":
        return None
    try:
        val = float(raw)
    except ValueError:
        return None
    if abs(val) > 5000:
        return round(val / 1000.0, 1)
    return round(val, 1)


def _normalize_orient(raw: str | None, default_orient: Orientation = "portrait") -> Orientation:
    if raw in ("portrait", "land_r", "land_l"):
        return raw  # type: ignore[return-value]
    return default_orient


class FrameServerState:
    """Thread-safe snapshot cache, PNG cache, and battery telemetry logger for wireless PW3 pulls."""

    def __init__(self, wireless_cfg: dict[str, Any] | None = None, *, demo_mode: bool = False) -> None:
        self.wcfg = wireless_cfg or load_wireless_config()
        self.dcfg = load_dashboard_config()
        self.demo_mode = demo_mode
        self.default_orient: Orientation = _normalize_orient(
            str(self.wcfg.get("default_wireless_orientation", "portrait")),
            "portrait",
        )
        self.refresh_interval_sec = int(self.wcfg.get("refresh_interval_sec", 300))
        self.host_cache_sec = float(self.wcfg.get("host_snapshot_cache_sec", 45.0))
        self.gc16_every_n_pulls = int(self.wcfg.get("gc16_every_n_pulls", 12))
        self.onkey_touch_window_sec = int(self.wcfg.get("onkey_touch_window_sec", 20))
        self.battery_log_path = REPO_ROOT / str(
            self.wcfg.get("battery_log_relpath", "downloads/wireless_battery_log.jsonl")
        )

        self._collect_lock = threading.Lock()
        self._cache_lock = threading.Lock()
        self._log_lock = threading.Lock()
        self._stop_event = threading.Event()

        self.snapshot: DashboardSnapshot | None = None
        self.snapshot_seq: int = 0
        self.snapshot_epoch_ms: int = 0
        self._png_cache: dict[tuple[int, str, int, int, str], tuple[bytes, int, int]] = {}
        self._layout_cache: dict[tuple[int, str], dict[str, Any]] = {}

    def refresh_snapshot(self) -> tuple[DashboardSnapshot, int, int]:
        with self._collect_lock:
            snap = build_demo_snapshot() if self.demo_mode else collect_snapshot(config=self.dcfg)
            now_ms = int(time.time() * 1000)
            with self._cache_lock:
                self.snapshot = snap
                if now_ms <= self.snapshot_epoch_ms:
                    now_ms = self.snapshot_epoch_ms + 1
                self.snapshot_epoch_ms = now_ms
                self.snapshot_seq += 1
                self._png_cache.clear()
                self._layout_cache.clear()
                return snap, self.snapshot_seq, self.snapshot_epoch_ms

    def get_snapshot(self, *, force: bool = False) -> tuple[DashboardSnapshot, int, int]:
        if force:
            return self.refresh_snapshot()
        with self._cache_lock:
            if self.snapshot is not None:
                return self.snapshot, self.snapshot_seq, self.snapshot_epoch_ms
        return self.refresh_snapshot()

    def start_background_refresher(self) -> threading.Thread:
        def _worker() -> None:
            while not self._stop_event.wait(timeout=max(5.0, self.host_cache_sec)):
                try:
                    self.refresh_snapshot()
                except Exception as exc:
                    print(f"[http-dashboard] background snapshot warning: {exc}", flush=True)

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        return t

    def stop(self) -> None:
        self._stop_event.set()

    def _apply_wireless_telemetry(
        self,
        snap: DashboardSnapshot,
        *,
        batt_pct: int | None,
        volt_v: float | None,
        curr_ma: float | None,
        mode: str,
    ) -> tuple[DashboardSnapshot, str]:
        daemons = dict(snap.daemons)
        vitals = dict(snap.vitals)
        daemons["link_title"] = "Wi-Fi Pull & AGY"
        daemons["usb_ssh"] = f"OK ({mode or '2.4G HTTP'})"
        vitals["hdr_mode"] = "WIFI"

        if batt_pct is not None or volt_v is not None or curr_ma is not None:
            pct_s = f"{batt_pct}%" if batt_pct is not None else vitals.get("pw3_batt", "?%").split()[0]
            if volt_v is not None:
                vitals["pw3_batt"] = f"{pct_s} ({volt_v:.2f}V)"
            else:
                vitals["pw3_batt"] = f"{pct_s} (Wi-Fi)"
            if curr_ma is not None:
                vitals["pw3_batt_sub"] = f"MAX77696 Wi-Fi · {curr_ma:+.0f}mA"
            else:
                vitals["pw3_batt_sub"] = "MAX77696 2.4GHz Wi-Fi"
        else:
            vitals["pw3_batt_sub"] = "MAX77696 2.4GHz Wi-Fi"

        batt_key = f"{batt_pct}:{volt_v}:{curr_ma}:{mode}"
        return dataclasses.replace(snap, daemons=daemons, vitals=vitals), batt_key

    def log_battery_sample(
        self,
        *,
        orient: Orientation,
        force: bool,
        mode: str,
        batt_pct: int | None,
        volt_v: float | None,
        curr_ma: float | None,
    ) -> None:
        if batt_pct is None and volt_v is None and curr_ma is None:
            return
        entry = {
            "ts_utc": datetime.now(timezone.utc).isoformat(),
            "mode": mode or "wireless",
            "orient": orient,
            "force": force,
            "batt_pct": batt_pct,
            "voltage_v": volt_v,
            "current_ma": curr_ma,
        }
        with self._log_lock:
            self.battery_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.battery_log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")

    def render_frame_png(
        self,
        *,
        orient: Orientation,
        page: int,
        carousel: int,
        force: bool,
        batt_pct: int | None = None,
        volt_v: float | None = None,
        curr_ma: float | None = None,
        mode: str = "wifi",
    ) -> dict[str, Any]:
        t0 = time.monotonic()
        snap, seq, epoch_ms = self.get_snapshot(force=force)
        eff_snap, batt_key = self._apply_wireless_telemetry(
            snap, batt_pct=batt_pct, volt_v=volt_v, curr_ma=curr_ma, mode=mode
        )
        ui = UIState(orientation=orient, repo_page=page, carousel_idx=carousel, fl_intensity=0)
        ui.clamp(len(eff_snap.repos))
        tot_pages = ui.total_repo_pages(len(eff_snap.repos))
        cache_key = (seq, ui.orientation, ui.repo_page, ui.carousel_idx, batt_key)

        with self._cache_lock:
            cached = self._png_cache.get(cache_key)
        if cached is not None:
            png_bytes, pg_out, tot_out = cached
        else:
            _, fb_img, _ = render_dashboard(eff_snap, ui)
            png_bytes = encode_png_bytes(fb_img)
            pg_out, tot_out = ui.repo_page, tot_pages
            with self._cache_lock:
                if seq == self.snapshot_seq:
                    self._png_cache[cache_key] = (png_bytes, pg_out, tot_out)

        self.log_battery_sample(
            orient=ui.orientation,
            force=force,
            mode=mode,
            batt_pct=batt_pct,
            volt_v=volt_v,
            curr_ma=curr_ma,
        )
        dt_ms = round((time.monotonic() - t0) * 1000.0, 2)
        return {
            "png_bytes": png_bytes,
            "seq": seq,
            "epoch_ms": epoch_ms,
            "captured_at": eff_snap.captured_at_local,
            "orient": ui.orientation,
            "page": pg_out,
            "total_pages": tot_out,
            "carousel": ui.carousel_idx,
            "render_ms": dt_ms,
        }

    def get_layout_payload(self, orient: Orientation) -> dict[str, Any]:
        snap, seq, _ = self.get_snapshot(force=False)
        cache_key = (seq, orient)
        with self._cache_lock:
            cached = self._layout_cache.get(cache_key)
        if cached is not None:
            return cached

        ui = UIState(orientation=orient, repo_page=0, carousel_idx=0, fl_intensity=0)
        _, _, reg = render_dashboard(snap, ui)
        payload = {
            "orientation": orient,
            "fb_width": FB_WIDTH,
            "fb_height": FB_HEIGHT,
            "repo_count": len(snap.repos),
            "total_repo_pages": ui.total_repo_pages(len(snap.repos)),
            "carousel_slides": 3,
            "refresh_interval_sec": self.refresh_interval_sec,
            "gc16_every_n_pulls": self.gc16_every_n_pulls,
            "onkey_touch_window_sec": self.onkey_touch_window_sec,
            "hitboxes": reg.to_fb_boxes(orient),
        }
        with self._cache_lock:
            if seq == self.snapshot_seq:
                self._layout_cache[cache_key] = payload
        return payload


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def make_handler(state: FrameServerState, *, quiet: bool = False) -> type[BaseHTTPRequestHandler]:
    class DashboardHTTPHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args: Any) -> None:
            if not quiet:
                msg = fmt % args
                print(f"[http-dashboard] {msg}", flush=True)

        def _send_bytes(
            self,
            status: int,
            body: bytes,
            content_type: str,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlsplit(self.path)
            qs = urllib.parse.parse_qs(parsed.query)

            if parsed.path == "/healthz":
                snap, seq, epoch_ms = state.get_snapshot(force=False)
                doc = {
                    "status": "ok",
                    "default_orientation": state.default_orient,
                    "refresh_interval_sec": state.refresh_interval_sec,
                    "gc16_every_n_pulls": state.gc16_every_n_pulls,
                    "onkey_touch_window_sec": state.onkey_touch_window_sec,
                    "snapshot_seq": seq,
                    "snapshot_epoch_ms": epoch_ms,
                    "captured_at_local": snap.captured_at_local,
                    "repo_count": len(snap.repos),
                }
                self._send_bytes(
                    HTTPStatus.OK,
                    (json.dumps(doc, indent=2) + "\n").encode("utf-8"),
                    "application/json; charset=utf-8",
                )
                return

            if parsed.path == "/layout.json":
                orient = _normalize_orient(qs.get("orient", [None])[0], state.default_orient)
                payload = state.get_layout_payload(orient)
                self._send_bytes(
                    HTTPStatus.OK,
                    (json.dumps(payload, indent=2) + "\n").encode("utf-8"),
                    "application/json; charset=utf-8",
                )
                return

            if parsed.path == "/layout.tsv":
                orient = _normalize_orient(qs.get("orient", [None])[0], state.default_orient)
                payload = state.get_layout_payload(orient)
                lines = [
                    f"META\t{payload['orientation']}\t{payload['total_repo_pages']}\t"
                    f"{payload['carousel_slides']}\t{payload['refresh_interval_sec']}\t"
                    f"{payload['gc16_every_n_pulls']}"
                ]
                for hb in payload["hitboxes"]:
                    lines.append(f"BOX\t{hb['action']}\t{hb['x0']}\t{hb['y0']}\t{hb['x1']}\t{hb['y1']}")
                self._send_bytes(
                    HTTPStatus.OK,
                    ("\n".join(lines) + "\n").encode("utf-8"),
                    "text/plain; charset=utf-8",
                )
                return

            if parsed.path == "/frame.png":
                orient = _normalize_orient(qs.get("orient", [None])[0], state.default_orient)
                try:
                    page = int(qs.get("page", ["0"])[0])
                except ValueError:
                    page = 0
                try:
                    carousel = int(qs.get("carousel", ["0"])[0])
                except ValueError:
                    carousel = 0
                force_raw = qs.get("force", ["0"])[0].strip().lower()
                force = force_raw in ("1", "true", "yes", "sync")

                batt_pct: int | None = None
                if "batt_pct" in qs and qs["batt_pct"][0].strip().lstrip("-").isdigit():
                    batt_pct = max(0, min(100, int(qs["batt_pct"][0].strip())))
                volt_v = _normalize_voltage_v(qs.get("batt_v", [None])[0])
                curr_ma = _normalize_current_ma(qs.get("curr_ma", [None])[0])
                mode = qs.get("mode", ["wifi"])[0].strip()[:24]

                res = state.render_frame_png(
                    orient=orient,
                    page=page,
                    carousel=carousel,
                    force=force,
                    batt_pct=batt_pct,
                    volt_v=volt_v,
                    curr_ma=curr_ma,
                    mode=mode,
                )
                headers = {
                    "X-Snapshot-Seq": str(res["seq"]),
                    "X-Snapshot-Epoch-Ms": str(res["epoch_ms"]),
                    "X-Captured-At": str(res["captured_at"]),
                    "X-Orientation": str(res["orient"]),
                    "X-Repo-Page": f"{res['page'] + 1}/{res['total_pages']}",
                    "X-Render-Ms": str(res["render_ms"]),
                }
                if not quiet:
                    print(
                        f"[http-dashboard] served /frame.png orient={res['orient']} "
                        f"page={res['page'] + 1}/{res['total_pages']} carousel={res['carousel'] + 1}/3 "
                        f"force={int(force)} seq={res['seq']} dt={res['render_ms']}ms",
                        flush=True,
                    )
                self._send_bytes(HTTPStatus.OK, res["png_bytes"], "image/png", extra_headers=headers)
                return

            self._send_bytes(
                HTTPStatus.NOT_FOUND,
                b'{"error":"not_found"}\n',
                "application/json; charset=utf-8",
            )

    return DashboardHTTPHandler


def run_self_test() -> int:
    HW_STAGE3_OUT_DIR.mkdir(parents=True, exist_ok=True)
    state = FrameServerState(demo_mode=True)
    state.refresh_snapshot()

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(state, quiet=True))
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv_thread.start()

    try:
        # 1. Verify /healthz defaults (PORTRAIT + 300s 5-min cadence)
        with urllib.request.urlopen(f"{base_url}/healthz", timeout=5) as resp:
            assert resp.status == 200
            health = json.loads(resp.read().decode("utf-8"))
        assert health["default_orientation"] == "portrait", health
        assert health["refresh_interval_sec"] == 300, health
        seq0 = int(health["snapshot_seq"])
        epoch0 = int(health["snapshot_epoch_ms"])

        # 2. Verify /layout.json & /layout.tsv across all 3 orientations including force_refresh ([SYNC])
        required_actions = {
            "reader_exit",
            "force_refresh",
            "side_flip",
            "repo_prev",
            "repo_next",
            "carousel_prev",
            "carousel_next",
        }
        for orient in ("portrait", "land_r", "land_l"):
            with urllib.request.urlopen(f"{base_url}/layout.json?orient={orient}", timeout=5) as resp:
                assert resp.status == 200
                layout = json.loads(resp.read().decode("utf-8"))
            assert layout["orientation"] == orient
            found = {hb["action"] for hb in layout["hitboxes"]}
            assert required_actions.issubset(found), (orient, found)
            for hb in layout["hitboxes"]:
                assert 0 <= hb["x0"] <= hb["x1"] < FB_WIDTH, hb
                assert 0 <= hb["y0"] <= hb["y1"] < FB_HEIGHT, hb

        with urllib.request.urlopen(f"{base_url}/layout.tsv?orient=portrait", timeout=5) as resp:
            tsv_txt = resp.read().decode("utf-8")
        assert "BOX\tforce_refresh\t" in tsv_txt, tsv_txt

        # 3. Verify default cordless GET /frame.png (no orient param -> portrait) & cached latency (< 60 ms)
        with urllib.request.urlopen(f"{base_url}/frame.png", timeout=5) as resp:
            assert resp.status == 200
            assert resp.headers["X-Orientation"] == "portrait"
            png_default = resp.read()
        assert png_default[:8] == b"\x89PNG\r\n\x1a\n"
        img_p = Image.open(io.BytesIO(png_default))
        assert img_p.size == (1072, 1448) and img_p.mode == "L", (img_p.size, img_p.mode)

        t_cached0 = time.monotonic()
        with urllib.request.urlopen(f"{base_url}/frame.png?orient=portrait&page=0&carousel=0&force=0", timeout=5) as resp:
            png_warm = resp.read()
            seq_cached = int(resp.headers["X-Snapshot-Seq"])
        cached_ms = round((time.monotonic() - t_cached0) * 1000.0, 2)
        assert cached_ms < 60.0, f"Cached HTTP pull exceeded 60 ms: {cached_ms} ms"
        assert seq_cached == seq0 and png_warm == png_default

        t_cold_render0 = time.monotonic()
        with urllib.request.urlopen(f"{base_url}/frame.png?orient=portrait&page=1&carousel=2&force=0", timeout=5) as resp:
            _ = resp.read()
        cold_render_ms = round((time.monotonic() - t_cold_render0) * 1000.0, 2)
        assert cold_render_ms < 60.0, f"Cached-snapshot new-page render exceeded 60 ms: {cold_render_ms} ms"

        # 4. Verify [SYNC] (force=1) triggers immediate live snapshot refresh & logs battery query overrides
        time.sleep(0.01)
        t_force0 = time.monotonic()
        sync_url = (
            f"{base_url}/frame.png?orient=portrait&page=0&carousel=2&force=1"
            "&batt_pct=96&batt_v=4118&curr_ma=-74&mode=3b_touch"
        )
        with urllib.request.urlopen(sync_url, timeout=10) as resp:
            assert resp.status == 200
            png_sync_portrait = resp.read()
            seq_force = int(resp.headers["X-Snapshot-Seq"])
            epoch_force = int(resp.headers["X-Snapshot-Epoch-Ms"])
        force_ms = round((time.monotonic() - t_force0) * 1000.0, 2)
        assert seq_force == seq0 + 1, (seq0, seq_force)
        assert epoch_force > epoch0, (epoch0, epoch_force)

        # Save verified PORTRAIT & LAND-R preview PNGs (in logical reading orientation) for visual inspection
        out_portrait = HW_STAGE3_OUT_DIR / "portrait_sync_verified.png"
        out_portrait.write_bytes(png_sync_portrait)

        with urllib.request.urlopen(
            f"{base_url}/frame.png?orient=land_r&page=0&carousel=2&force=0&batt_pct=96&batt_v=4118&curr_ma=-74&mode=3b_touch",
            timeout=5,
        ) as resp:
            png_land_r_fb = resp.read()
        img_land_r_logical = Image.open(io.BytesIO(png_land_r_fb)).transpose(Image.Transpose.ROTATE_90)
        out_land_r = HW_STAGE3_OUT_DIR / "land_r_sync_verified.png"
        img_land_r_logical.save(out_land_r, optimize=True)

        assert state.battery_log_path.is_file()
        last_log = json.loads(state.battery_log_path.read_text(encoding="utf-8").splitlines()[-1])
        assert last_log["batt_pct"] == 96 and last_log["voltage_v"] == 4.12 and last_log["current_ma"] == -74.0

        # Confirm logical coordinate of [SYNC] button maps cleanly in layout.json
        snap_now, _, _ = state.get_snapshot(force=False)
        _, _, reg_p = render_dashboard(snap_now, UIState(orientation="portrait"))
        sync_hb = next(h for h in reg_p.boxes if h.action_id == "force_refresh")
        sx_fb, sy_fb = logical_to_fb(*sync_hb.center, "portrait")
        p_layout = state.get_layout_payload("portrait")
        matched = [
            b["action"]
            for b in p_layout["hitboxes"]
            if b["x0"] <= sx_fb <= b["x1"] and b["y0"] <= sy_fb <= b["y1"]
        ]
        assert matched == ["force_refresh"], matched

        print(
            json.dumps(
                {
                    "status": "VERIFIED PASS",
                    "default_orientation": health["default_orientation"],
                    "refresh_interval_sec": health["refresh_interval_sec"],
                    "cached_warm_http_ms": cached_ms,
                    "cached_new_page_http_ms": cold_render_ms,
                    "force_sync_http_ms": force_ms,
                    "snapshot_seq_progression": [seq0, seq_force],
                    "sync_button_fb_center_portrait": [sx_fb, sy_fb],
                    "saved_samples": [
                        str(out_portrait.relative_to(REPO_ROOT)),
                        str(out_land_r.relative_to(REPO_ROOT)),
                    ],
                },
                indent=2,
            )
        )
        return 0
    finally:
        httpd.shutdown()
        httpd.server_close()
        state.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 3 host LAN HTTP frame & layout server (:8766).")
    parser.add_argument("--host", default=None, help="Bind host (default from wireless_config.json: 0.0.0.0).")
    parser.add_argument("--port", type=int, default=None, help="Bind TCP port (default: 8765).")
    parser.add_argument("--self-test", action="store_true", help="Run Step 3.1 verification suite.")
    args = parser.parse_args()

    if args.self_test:
        raise SystemExit(run_self_test())

    state = FrameServerState()
    bind_host = args.host or str(state.wcfg.get("bind_host", "0.0.0.0"))
    bind_port = int(args.port or state.wcfg.get("http_port", 8765))

    state.refresh_snapshot()
    state.start_background_refresher()

    httpd = ReusableThreadingHTTPServer((bind_host, bind_port), make_handler(state, quiet=False))

    def _shutdown(_signum: int, _frame: object) -> None:
        state.stop()
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    print(
        f"[http-dashboard] listening on {bind_host}:{bind_port} "
        f"(default_orient={state.default_orient}, refresh_sec={state.refresh_interval_sec})",
        flush=True,
    )
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
        state.stop()


if __name__ == "__main__":
    main()
