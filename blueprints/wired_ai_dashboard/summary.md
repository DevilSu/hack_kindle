# Stage 2 Summary: Wired USB AI Workstation Dashboard and Touch Cockpit

### **Filename:** `summary.md`

| **Field** | **Details** |
| :--- | :--- |
| **Subproject** | `wired_ai_dashboard` (`Stage 2`) |
| **Completed** | `2026-11-30 19:00:22 PST` |
| **Parent Plan / Phase** | [overall.md](../overall.md) / [phase_1.md](phase_1.md) |
| **Evidence Archive** | [backup_evidences.md](backup_evidences.md) |
| **Status** | **Completed & Verified (`5/5` Steps PASSED)** |

---

## 1. Verified Architecture and Performance Benchmarks

| Subsystem / Metric | Verified Result (`2026-11-30`) | Implementation Module |
| :--- | :--- | :--- |
| **Locked UI Layout (`XL-1`)** | `Option A` Swiss Cockpit (`24–78 px` / `5.8–18.7 pt` @ `300 PPI`, `0` text `< 24 px`) | [eink_canvas.py](../../sw/common/eink_canvas.py), [render_dashboard.py](../../sw/subprojects/wired_ai_dashboard/render_dashboard.py) |
| **Adaptive Orientations** | `land_r` (`1448 x 1072`, `ROTATE_270`), `land_l` (`ROTATE_90`), `portrait` (`1072 x 1448`) | `63/63` forward/inverse hitbox coordinate assertions passed |
| **End-to-End Frame Latency** | `0.170–0.273 s` (`GC16` full flash), `0.199–0.258 s` (`GL16` partial update) | [kindle_ssh.py](../../sw/common/kindle_ssh.py) (`ControlMaster=auto`) + `fbink` |
| **Touch Input & Exclusivity** | `/mnt/us/usbnet/bin/evtest --grab /dev/input/event1` (`EVIOCGRAB` over `ssh -tt`) | [push_daemon.py](../../sw/subprojects/wired_ai_dashboard/push_daemon.py) (`EvtestTapDecoder` MT-B persistence) |
| **Crash-Safe Reader Pause/Resume** | `SIGSTOP`/`SIGCONT` on `cvm`, `awesome`, `pillowd` (`0.65 s` resume + `EXIT HUP INT TERM` trap) | [dashboard_ctl.sh](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/dashboard_ctl.sh), [touch_stream.sh](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/touch_stream.sh) |
| **True-Zero LED Backlight Cut** | `brightness=0`, `actual_brightness=0`, `bl_power=4` (`FB_BLANK_POWERDOWN`) | Bypasses `powerd` `flIntensity=0 -> flRawIntensity=1` floor on `max77696-bl` |
| **Background Telemetry Refresh** | `45 s` live auto-refresh (`GL16` ticks + automatic `GC16` de-ghosting every `15` frames) | [collectors.py](../../sw/subprojects/wired_ai_dashboard/collectors.py), [dashboard_config.json](../../sw/subprojects/wired_ai_dashboard/dashboard_config.json) |

---

## 2. Interactive Touchscreen Controls and KUAL SOPs

| On-Screen Button / KUAL Entry | Location | Verified Behavior |
| :--- | :--- | :--- |
| **`RDR`** | Top-left header (`118 x 54 px`) | Closes `evtest --grab`, fires `SIGCONT` on `cvm`/`awesome`/`pillowd`, restores Reader UI (`~0.65 s`), and watches `state.json` |
| **`<> LAND-R` / `LAND-L` / `PORT`** | Top-right header (`224 x 54 px`) | Cycles `land_r -> land_l -> portrait -> land_r` with a clean `GC16` full-flash refresh and persists orientation to `state.json` |
| **`< PREV` / `NEXT >`** | Projects header (`156 x 54 px` each) | Pages `7` structured `projects_with_AI` repos (`2` cards/page `1/4..4/4` in Landscape; `1` card/page `1/7..7/7` in Portrait) |
| **`< 1/3 ●○○ >`** | Live Carousel header (`248 x 46 px`) | Cycles tap-only `3`-card status strip: `1/3 Threads` -> `2/3 Daemons & Net` -> `3/3 host & PW3 Vitals` |
| **`KUAL -> AI Workstation Dashboard`** | `/mnt/us/extensions/ai_dashboard/` | 1-tap `Start Wired [LAND-R / LAND-L / PORTRAIT]` and `Stop & Return to Reader` directly from the Kindle library |
