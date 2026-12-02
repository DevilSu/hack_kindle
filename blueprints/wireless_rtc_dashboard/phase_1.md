# <span style="color: #88C0D0;">**Stage 3: Cordless Portrait Wi-Fi Dashboard, On-Demand [SYNC] & MAX77696 RTC Deep-Sleep**</span>

### <span style="color: #81A1C1;">**Filename:** `phase_1.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | hack_kindle |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-30 20:10 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-12-01 19:26 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.1.0 |
| <span style="color: #EBCB8B;">**Parent Blueprint**</span> | [overall.md](../overall.md) |
| <span style="color: #EBCB8B;">**Evidence Repository**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Completed 2026-12-01 19:26:20**</span> |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>](#1-overview-eli5--sources)
  - [<span style="color: #81A1C1;">1.1 TL;DR</span>](#11-tldr)
  - [<span style="color: #81A1C1;">1.2 ELI5 (Explain Like I'm 5)</span>](#12-eli5-explain-like-im-5)
  - [<span style="color: #81A1C1;">1.3 Sources</span>](#13-sources)
- [<span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>](#2-high-level-architecture--flowchart)
- [<span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>](#3-assumptions--prerequisites)
  - [<span style="color: #81A1C1;">3.1 Environment & Dependencies Table</span>](#31-environment--dependencies-table)
  - [<span style="color: #81A1C1;">3.2 Architectural Assumptions</span>](#32-architectural-assumptions)
- [<span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>](#4-detailed-flow--component-breakdown)
  - [<span style="color: #81A1C1;">4.1 Core Stage 3 Modules & Target Scripts</span>](#41-core-stage-3-modules--target-scripts)
  - [<span style="color: #81A1C1;">4.2 Cordless Execution Modes & Power-Button Wake Detection</span>](#42-cordless-execution-modes--power-button-wake-detection)
- [<span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>](#5-step-by-step-implementation-roadmap--verification-specifications)
  - [<span style="color: #81A1C1;">Step 3.1: Top-Bar [SYNC] Hitbox & host LAN HTTP Frame/Layout Server</span>](#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server)
  - [<span style="color: #81A1C1;">Step 3.2: Autonomous On-Kindle Lua Cordless Touch & 5-Min Auto-Refresh Client (Mode 3B)</span>](#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b)
  - [<span style="color: #81A1C1;">Step 3.3: MAX77696 5-Min RTC Deep-Sleep Pull Loop & Power-Button Touch Window (Mode 3A)</span>](#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a)
  - [<span style="color: #81A1C1;">Step 3.4: Unplugged 2.4 GHz Wi-Fi Hardware Verification & Live Tap Sign-Off</span>](#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off)
- [<span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>](#6-verification--sign-off-checklist)
- [<span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>](#7-risks-trade-offs--mitigation)
- [<span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>](#8-post-execution-retrospective--delta-analysis)

---

## <span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>

### <span style="color: #81A1C1;">**1.1 TL;DR**</span>

* <span style="color: #EBCB8B;">**Cordless `PORTRAIT` Default & `5 min` Cadence:**</span> Unplugs the USB cable and defaults wireless startup to **`PORTRAIT` (`1072 x 1448`, `PG 1/7`)** with automatic **`5 min` (`300 s`)** telemetry updates over `2.4 GHz` Wi-Fi (`bl_power=4` LED off).
* <span style="color: #EBCB8B;">**On-Screen `[SYNC]` Button (`on_demand_refresh`):**</span> Adds a dedicated **`[SYNC]`** button (`128 x 54 px`) beside `[RDR]` in the top header bar across all orientations, forcing an immediate live `host` snapshot (`GET /frame.png?...&force=1`) and crisp screen update whenever tapped.
* <span style="color: #EBCB8B;">**Dual Autonomous Cordless Profiles (`Mode 3B` + `Mode 3A`):**</span> Pairs an autonomous on-Kindle `Lua 5.1.4` HTTP + `evtest --grab` client (`Mode 3B: Touch-Ready · 5m · Portrait`, where `[SYNC]` and page/carousel taps work instantly anytime with zero host SSH) with a `MAX77696` `rtc1/wakealarm` `mem` sleep loop (`Mode 3A: RTC Deep-Sleep · 5m · Portrait`, opening a `20 s` `[SYNC]`/`RDR` touch window on power-button wake).

### <span style="color: #81A1C1;">**1.2 ELI5 (Explain Like I'm 5)**</span>

> <span style="color: #B48EAD;">**ELI5:**</span> In Stage 2, `host` drove your Kindle over a USB cable like an external monitor. To cut the cord without relying on a fragile wireless SSH pipe, we turn `host` into a tiny local picture server (`:8766`) and run a small native `Lua` script directly on the Kindle itself.
>
> <br>
>
> Every `5` minutes, the Kindle quietly fetches a fresh `PORTRAIT` dashboard image over Wi-Fi while keeping its screen LEDs completely powered off (`bl_power=4`). Even better, in **Touch-Ready Cordless Mode (`Mode 3B`)**, the screen stays awake to your finger at all times—tap **`[SYNC]`** whenever you want an instant live refresh, or tap `< PREV`, `NEXT >`, `1/3`, `<> PORT`, and `RDR`—while **RTC Deep-Sleep Mode (`Mode 3A`)** lets the Kindle hibernate between `5 min` pulls for multi-week battery life and wakes into a `20 s` touch window if you click the power button.

### <span style="color: #81A1C1;">**1.3 Sources**</span>

* [overall.md](../overall.md) — Locked `v1.2.0` master architecture incorporating `5 min` `PORTRAIT` cordless defaults and `[SYNC]`.
* [diary.md](../diary.md) — Chronological engineering log covering Stage 1 bring-up and Stage 2 `300 PPI` / `bl_power=4` verification.
* [summary.md](../wired_ai_dashboard/summary.md) — Verified Stage 2 `XL-1` layout, `evtest --grab` hitboxes, and `SIGSTOP`/`SIGCONT` UI pause SOPs.
* [pw3_hardware_profile.json](../../hw/common/pw3_hardware_profile.json) — Shared `PW3` (`Muscat` on `Wario`) display, `cyttsp4_mt`, and `MAX77696` specification.

---

## <span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>

```text
+----------------------------------------------------------------------------------+
|        LAYER 1: HOST LAN HTTP FRAME & HITBOX SERVER (http_frame_server.py)       |
|  - Background thread refreshes cached DashboardSnapshot every 45 s               |
|  - GET /frame.png?orient=portrait&page=0&carousel=0&force=0|1&batt_pct=..&v=..   |
|    * force=1 ([SYNC] tap) triggers immediate collect_snapshot() before render    |
|  - GET /layout.json?orient=portrait -> returns exact framebuffer HitboxRects     |
+--------------------+-------------------------------------+-----------------------+
    2.4 GHz Wi-Fi    |  Mode 3B: Always Touch-Live         |  Mode 3A: < 1 mA mem Sleep
    (LAN HTTP :8766) v  (300 s auto-pull + instant taps)   v  (300 s rtc1/wakealarm)
+-----------------------------------------+ +--------------------------------------+
|   LAYER 2B: WIRELESS TOUCH-READY (PW3)  | |   LAYER 2A: RTC DEEP-SLEEP (PW3)     |
|  [bin/wireless_client.lua] (Lua 5.1.4)  | |  [bin/rtc_pull_loop.sh]              |
|  - Default: PORTRAIT (1072x1448), 300 s | |  - Default: PORTRAIT, 300 s alarm    |
|  - Holds evtest --grab /dev/input/event1| |  - Pulls /frame.png + fbink + bl=4   |
|  - 1-Tap [SYNC] -> ?force=1 GC16 pull   | |  - Early wake (t < target-5s) opens  |
|  - 1-Tap PREV/NEXT/1-3/PORT/RDR         | |    20 s Lua touch window ([SYNC]/RDR)|
+-----------------------------------------+ +--------------------------------------+
```

---

## <span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>

### <span style="color: #81A1C1;">**3.1 Environment & Dependencies Table**</span>

| <span style="color: #EBCB8B;">**Component**</span> | <span style="color: #EBCB8B;">**Version / Identifier**</span> | <span style="color: #EBCB8B;">**Source / Path**</span> | <span style="color: #EBCB8B;">**Role in Stage 3**</span> |
| :--- | :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**On-Kindle `Lua` Runtime**</span> | `Lua 5.1.4` | `/usr/bin/lua` (stock `5.13.7`) | Autonomous cordless `evtest --grab` loop, `300 s` timer, and HTTP client |
| <span style="color: #EBCB8B;">**On-Kindle HTTP & Display**</span> | `curl` + `FBInk v1.25.0` + `jq` | `/usr/bin/curl`, `/mnt/us/usbnet/bin/{fbink,jq}` | Fetches `1072 x 1448` PNGs + `/layout.json` hitboxes and blits `/dev/fb0` |
| <span style="color: #EBCB8B;">**Hardware RTC & Fuel Gauge**</span> | `MAX77696` `rtc1` + `max77696-battery` | `/sys/class/rtc/rtc1/{since_epoch,wakealarm}` | Exact `300 s` (`5 min`) wake alarms and unplugged mV / mA telemetry |
| <span style="color: #EBCB8B;">**Host HTTP Endpoint**</span> | `Python 3.14.4` `ThreadingHTTPServer` | `0.0.0.0:8766` (LAN-only) | Serves pre-rendered `XL-1` PNGs (`< 50 ms` cached, `< 1.2 s` `?force=1`) |

### <span style="color: #81A1C1;">**3.2 Architectural Assumptions**</span>

* <span style="color: #EBCB8B;">**Kernel Touch Wake Boundary:**</span> Live `/sys/devices/.../wakeup` inspection confirmed `cyttsp4_mt` powers down during `echo mem > /sys/power/state` (only `max77696-rtc`, `snvs_rtc`, and `max77696-onkey` wake from `mem`). Providing `Mode 3B` (`Wireless Touch-Ready`, CPU idle in ARM WFI) guarantees `1`-tap `[SYNC]` responsiveness anytime without touching the power button, while `Mode 3A` (`RTC Deep-Sleep`) maximizes multi-week standby and opens a `20 s` touch window when woken by the power button.
* <span style="color: #EBCB8B;">**Zero Hardcoded LAN IPs in Git:**</span> `host`'s LAN IPv4 address and port (`8766`) are written at deploy time into `/mnt/us/extensions/ai_dashboard/wireless_endpoint.conf` on the Kindle (never hardcoded in Git-tracked source files).
* <span style="color: #EBCB8B;">**Non-Blocking `300 s` Idle Select in Lua:**</span> Because stock `Lua 5.1.4` has no external POSIX C module, `wireless_client.lua` spawns a lightweight shell ticker emitting a `TICK` line every `10 s` merged into the same stdout pipe as `evtest --grab /dev/input/event1`, giving deterministic `300 s` auto-refresh timing plus `< 20 ms` tap reaction using pure standard `io.popen`!
* <span style="color: #EBCB8B;">**Zero-Glow Hardware Cut Retained:**</span> Both `Mode 3B` and `Mode 3A` enforce `brightness=0` and `bl_power=4` (`FB_BLANK_POWERDOWN`) on `/sys/class/backlight/max77696-bl/` on startup and after every wake or draw.

---

## <span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>

### <span style="color: #81A1C1;">**4.1 Core Stage 3 Modules & Target Scripts**</span>

* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/render_dashboard.py` & `push_daemon.py` (Updated):**</span> Adds the top-bar **`[SYNC]`** button (`128 x 54 px` beside `[RDR]`, hitbox `force_refresh`) across `PORTRAIT`, `LAND-R`, and `LAND-L`, wiring `force_refresh` in `push_daemon.py` so wired users also get `1`-tap live sync + `GC16` de-ghosting.
* <span style="color: #EBCB8B;">**`sw/subprojects/wireless_rtc_dashboard/wireless_config.json`:**</span> Configures `http_port: 8766`, `default_wireless_orientation: "portrait"`, `refresh_interval_sec: 300` (`5 min`), `gc16_every_n_pulls: 12`, and `onkey_touch_window_sec: 20`.
* <span style="color: #EBCB8B;">**`sw/subprojects/wireless_rtc_dashboard/http_frame_server.py`:**</span> Multi-threaded HTTP server exposing `GET /healthz`, `GET /layout.json?orient=<o>` (returning pre-mapped framebuffer `(x0, y0, x1, y1)` hitboxes so the Kindle needs zero rotation math!), and `GET /frame.png?orient=<o>&page=<p>&carousel=<c>&force=<0|1>&batt_pct=..&batt_v=..&curr_ma=..`. Logs battery discharge samples to gitignored `downloads/wireless_battery_log.jsonl`.
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/kual_extension/bin/wireless_client.lua`:**</span> Self-contained `Lua 5.1.4` cordless daemon starting in **`PORTRAIT` (`1072 x 1448`)**, reading merged `evtest --grab` + `10 s` heartbeat lines, triggering automatic `300 s` (`5 min`) `curl` + `fbink` updates, and executing `force_refresh` (`[SYNC]`, `?force=1` + `GC16`), `repo_prev`, `repo_next`, `carousel_prev`, `carousel_next`, `side_flip`, and `reader_exit` (`RDR`) locally on the Kindle! Also supports `--window-sec 20` for `Mode 3A`'s power-button wake window.
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/kual_extension/bin/rtc_pull_loop.sh`:**</span> `MAX77696` `rtc1/wakealarm` `300 s` (`5 min`) `PORTRAIT` deep-sleep loop (`Mode 3A`) with `EXIT HUP INT TERM` cleanup trap and early power-button wake handoff to `wireless_client.lua --window-sec 20`.
* <span style="color: #EBCB8B;">**`sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py`:**</span> Deploys `wireless_endpoint.conf` + updated `KUAL` extension (`menu.json` adding `Start Wireless [Touch · 5m · Portrait]` and `Start Wireless [RTC Sleep · 5m · Portrait]`) and verifies HTTP, Lua cordless touch, and `rtc1/wakealarm` behavior.

### <span style="color: #81A1C1;">**4.2 Cordless Execution Modes & Power-Button Wake Detection**</span>

<span style="color: #EBCB8B;">**Merged Event + Heartbeat Pipe in `wireless_client.lua` (`Mode 3B`)**</span>

* A single shell child runs `( while sleep 10; do echo "__HEARTBEAT__ $(date +%s)"; done ) & T_PID=$!; trap "kill $T_PID 2>/dev/null" EXIT; /mnt/us/usbnet/bin/evtest --grab /dev/input/event1`.
* Whenever `now_epoch - last_pull_epoch >= 300`, `wireless_client.lua` reads `max77696-battery` (`capacity`, `voltage_now`, `current_now`), fetches `/frame.png?...&force=0`, and draws via `fbink -q -f` (`GC16` every `12` pulls).
* Whenever a finger touches **`[SYNC]`** (`force_refresh`), `wireless_client.lua` immediately fetches `/frame.png?...&force=1`, resets the `300 s` timer, and draws with `fbink -q -c -f` (`GC16`).

<span style="color: #EBCB8B;">**Deterministic Early-Wake Detection in `rtc_pull_loop.sh` (`Mode 3A`)**</span>

Before entering `echo mem > /sys/power/state`, `rtc_pull_loop.sh` reads $t_{\text{sleep}}$ from `/sys/class/rtc/rtc1/since_epoch` and writes $t_{\text{target}} = t_{\text{sleep}} + 300$ to `/sys/class/rtc/rtc1/wakealarm`. Immediately upon resume at $t_{\text{wake}}$, the script evaluates:

$$
\text{Wake Branch} = \begin{cases} \text{Scheduled 5-Min Pull \& Re-Sleep} & \text{if } t_{\text{wake}} \ge t_{\text{target}} - 5\text{ s} \\[4pt] \text{Run } \texttt{wireless\_client.lua --window-sec 20} & \text{if } t_{\text{wake}} < t_{\text{target}} - 5\text{ s} \end{cases}
$$

If the user taps `RDR` inside that `20 s` window, `rtc_pull_loop.sh` exits cleanly to Kindle Reader; if the user taps `[SYNC]` or flips pages, the `20 s` inactivity timer extends so reading stays effortless before returning to `5 min` deep sleep.

---

## <span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>

### <span style="color: #81A1C1;">**Step 3.1: Top-Bar [SYNC] Hitbox & host LAN HTTP Frame/Layout Server**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Update `sw/subprojects/wired_ai_dashboard/render_dashboard.py` and `push_daemon.py` to add the top-bar **`[SYNC]`** button (`force_refresh`, `128 x 54 px`) beside `[RDR]` across `PORTRAIT`, `LAND-R`, and `LAND-L` (`>= 24 px` font floor preserved).
   * Author `sw/subprojects/wireless_rtc_dashboard/wireless_config.json` and `sw/subprojects/wireless_rtc_dashboard/http_frame_server.py` serving `/healthz`, `/layout.json` (framebuffer-space hitboxes!), and `/frame.png` (`?orient=portrait&page=..&carousel=..&force=0|1&batt_pct=..&batt_v=..&curr_ma=..`).

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `render_dashboard.py` + `sw/subprojects/wireless_rtc_dashboard/http_frame_server.py`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wired_ai_dashboard/render_dashboard.py --self-test && python3 sw/subprojects/wireless_rtc_dashboard/http_frame_server.py --self-test`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Local HTTP requests across `portrait`, `land_r`, and `land_l` with `force=0` (cached) and `force=1` (`[SYNC]` live refresh) plus battery query parameters.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: HTTP `200`, `1072 x 1448` grayscale PNG signature, `< 60 ms` cached latency, `force_refresh` hitbox present in `/layout.json` across all `3` orientations, and visual `read_file` PNG inspection of updated `PORTRAIT` & `LAND-R` headers.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `force_refresh` hitbox never overlaps `reader_exit` or title text in `1072 px` `PORTRAIT`, assert `force=1` updates snapshot timestamp, and assert battery query overrides appear in rendered vitals.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**VERIFIED PASS (2026-11-30 20:40 PST)**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `72/72` non-overlapping hitbox round-trips; cached HTTP pull `0.86 ms` (warm) / `34.32 ms` (new page, `< 60 ms`); `?force=1` (`[SYNC]`) full live collect+render `133.72 ms`; live PW3 `GC16` draw `0.299 s`.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Added `HitboxRegistry.to_fb_boxes()` in `eink_canvas.py`, resolved a `4 px` divider overlap between `carousel_prev` and `carousel_next` caught by the new pairwise hitbox overlap test, and added `/layout.tsv` alongside `/layout.json` for zero-dependency `Lua` parsing.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server](backup_evidences.md#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server)

### <span style="color: #81A1C1;">**Step 3.2: Autonomous On-Kindle Lua Cordless Touch & 5-Min Auto-Refresh Client (Mode 3B)**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/subprojects/wired_ai_dashboard/kual_extension/bin/wireless_client.lua` (`Lua 5.1.4`) defaulting to `PORTRAIT` and `300 s` (`5 min`) auto-refresh, decoding `evtest --grab` MT Type-B taps against `/layout.json` framebuffer hitboxes (`reader_exit`, `force_refresh` `[SYNC]`, `side_flip`, `repo_prev`, `repo_next`, `carousel_prev`, `carousel_next`), pulling PNGs via `curl`, and enforcing `bl_power=4`.
   * Extend `dashboard_ctl.sh`, `menu.json`, and `deploy_kual.py` to write gitignored `wireless_endpoint.conf` on the Kindle and expose `Start Wireless [Touch · 5m · Portrait]`.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `/mnt/us/extensions/ai_dashboard/bin/wireless_client.lua` executing on `PW3` (`Lua 5.1.4`) against live `host:8766` over `wlan0`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py --check-lua`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Synthetic `evtest` tap replay (`force_refresh` `[SYNC]`, `repo_next`, `side_flip`, `reader_exit`) + live `wlan0` HTTP pull from `PW3` to `host:8766`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: `PW3 -> host:8766` `curl` round-trip time over `2.4 GHz` Wi-Fi, `fbink` draw completion in `PORTRAIT`, `bl_power=4` verification, and clean `RDR` process recovery.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `PW3` reaches `host:8766` over `wlan0`, assert `[SYNC]` tap triggers `force=1` request on `host` HTTP server, and assert `RDR` exits cleanly to Kindle Reader.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**VERIFIED PASS (2026-12-01 18:21 PST)**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `PW3 -> host:8766/healthz` cold Wi-Fi RTT `413.95 ms`; full `5`-action sequence (`wireless_start` in `PORTRAIT`, `force_refresh` `[SYNC]`, `repo_next` `2/7`, `side_flip` `land_r`, `reader_exit`) completed in `1.544 s` (`~0.38 s`/frame); `bl_power=4` (`actual=0`); `0.16 s` Reader resume.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Added `bin/ev_pty_stream.sh` wrapping `evtest --grab` inside `SHELL=... /usr/bin/script -q -f /dev/null` so `glibc` flushes every event line immediately into `Lua 5.1.4` without `4 KB` block buffering, and optimized `dashboard_ctl.sh` process signaling via POSIX parameter expansion + `/usr/bin/pkill`.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b](backup_evidences.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b)

### <span style="color: #81A1C1;">**Step 3.3: MAX77696 5-Min RTC Deep-Sleep Pull Loop & Power-Button Touch Window (Mode 3A)**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/subprojects/wired_ai_dashboard/kual_extension/bin/rtc_pull_loop.sh` defaulting to `PORTRAIT` and `300 s` (`5 min`) `/sys/class/rtc/rtc1/wakealarm` scheduling, `bl_power=4` enforcement, Wi-Fi readiness check, `GC16` flash every `12` wakes, and early power-button wake handoff (`t_wake < t_target - 5`) to `wireless_client.lua --window-sec 20`.
   * Wire `Start Wireless [RTC Sleep · 5m · Portrait]` into `KUAL` `menu.json` and `dashboard_ctl.sh`.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `/mnt/us/extensions/ai_dashboard/bin/rtc_pull_loop.sh` and `/sys/class/rtc/rtc1/wakealarm` on `PW3`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py --check-rtc`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: `rtc1/wakealarm` write/readback (`+15 s` test alarm) and dry-run/single-iteration pull + early-wake branch test.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Non-empty `/sys/class/rtc/rtc1/wakealarm` value matching `since_epoch + delta`, verified `0` residual alarm after `stop`, HTTP pull log entry on `host`, and early-wake branch selection accuracy.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `rtc1/wakealarm` arms and clears cleanly without kernel error, assert scheduled wake executes `PORTRAIT` HTTP pull + `bl_power=4`, and assert `stop` restores `preventScreenSaver 0` and Reader processes.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**VERIFIED PASS (2026-12-01 18:21 PST)**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `rtc1/wakealarm` (`max77696-rtc.1`) armed (`since_epoch + 300`), verified, and cleared to empty (`""`); `PORTRAIT` Wi-Fi pull + `bl_power=4` + early-wake `[SYNC]` (`seq 1729 -> 1730`) & `RDR` exit verified in `1.24 s`.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Added persistent UI state handoff (`/var/tmp/ai_dashboard_rtc_ui.state`) across early-wake touch windows and immediate post-resume `bl_power=4` enforcement.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a](backup_evidences.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a)

### <span style="color: #81A1C1;">**Step 3.4: Unplugged 2.4 GHz Wi-Fi Hardware Verification & Live Tap Sign-Off**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Enable optional `USBNetwork` Wi-Fi SSH (`USE_WIFI="true"`, `USE_WIFI_SSHD_ONLY="true"`, LAN `wlan0` TCP `22` rule) for cordless diagnostics, start `http_frame_server.py` on `host`, safely unplug the Micro-USB cable, and verify cordless `PORTRAIT` operation (`5 min` auto-pull + `1`-tap `[SYNC]` + paging + `RDR`) on battery power.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: Unplugged `PW3` (`Mode 3B` Touch-Ready & `Mode 3A` RTC Sleep) communicating over `2.4 GHz` Wi-Fi with `http_frame_server.py` on `host`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: Live `http_frame_server.py` access/battery logs + DVS physical unplugged sign-off.
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Physical USB disconnect, launching `KUAL -> AI Workstation Dashboard -> Start Wireless`, tapping `[SYNC]`, `< PREV`/`NEXT >`, `1/3`, `<> PORT`, and observing `5 min` auto-refresh.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: `host` HTTP server request logs showing `PW3` Wi-Fi IP (`?force=1` on `[SYNC]` tap, `?force=0` on `300 s` timer), unplugged `max77696-battery` voltage/current telemetry, and DVS visual confirmation.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert dashboard starts in `PORTRAIT` untethered, assert `[SYNC]` updates screen on demand in `< 1.5 s` over Wi-Fi with `bl_power=4`, and assert `5 min` timer fires without USB connected.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**VERIFIED PASS (2026-12-01 19:26 PST)**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: Unplugged `PORTRAIT` startup (`98%`, `4.14–4.15 V`, `-39` to `-97 mA` steady Wi-Fi Touch-Ready draw), sub-second `[SYNC]` (`?force=1`), `side_flip`, `repo_next`/`repo_prev`, `carousel_prev`, and `[RDR]` exit verified live on battery with `bl_power=4`.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Diagnosed and patched `PEKI`'s `/mnt/us/documents/KUAL.sh` over `wlan0` Wi-Fi SSH (adding missing trailing `</dev/null >/dev/null 2>&1 &` + clearing `/var/tmp/KUAL.cache` inside `deploy_kual.py`) to eliminate `appmgrd`'s `savecontext` unload rollback when opening `KUAL` untethered.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off](backup_evidences.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off)

---

## <span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>

| <span style="color: #EBCB8B;">**Step #**</span> | <span style="color: #EBCB8B;">**Subsystem / Task**</span> | <span style="color: #EBCB8B;">**Implementation Scope**</span> | <span style="color: #EBCB8B;">**Primary Verification SUT & Runner**</span> | <span style="color: #EBCB8B;">**Key Pass Criteria**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`Step 3.1`** | `[SYNC]` Button & HTTP Server | `render_dashboard.py`, `http_frame_server.py` | `http_frame_server.py --self-test` | `[SYNC]` hitbox verified across `3` orientations; `/frame.png` (`?force=1`) & `/layout.json` `< 60 ms` cached | <span style="color: #A3BE8C;">**2026-11-30 20:40:00**</span> · [Evidence](backup_evidences.md#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server) |
| **`Step 3.2`** | On-Kindle `Lua` Touch + `5m` Client | `wireless_client.lua`, `dashboard_ctl.sh` | `verify_wireless_modes.py --check-lua` | Starts in `PORTRAIT`, `300 s` auto-pull; local `evtest --grab` `[SYNC]` & page turns verified over `wlan0` | <span style="color: #A3BE8C;">**2026-12-01 18:21:06**</span> · [Evidence](backup_evidences.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b) |
| **`Step 3.3`** | `MAX77696` `5m` RTC Sleep Loop | `rtc_pull_loop.sh`, `menu.json`, `deploy_kual.py` | `verify_wireless_modes.py --check-rtc` | `rtc1/wakealarm` arms/clears cleanly; `bl_power=4` held; early power-button wake opens `20 s` touch window | <span style="color: #A3BE8C;">**2026-12-01 18:21:06**</span> · [Evidence](backup_evidences.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a) |
| **`Step 3.4`** | Unplugged Wi-Fi Hardware Sign-Off | Cordless `PW3` <-> `host:8766` | Live HTTP logs + unplugged user tap test | Unplugged `PORTRAIT` render, `< 1.5 s` `[SYNC]` tap refresh, `5 min` auto-pull, & battery mA logged | <span style="color: #A3BE8C;">**2026-12-01 19:26:20**</span> · [Evidence](backup_evidences.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off) |

---

## <span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>

| <span style="color: #EBCB8B;">**Risk**</span> | <span style="color: #EBCB8B;">**Severity**</span> | <span style="color: #EBCB8B;">**Mitigation Plan**</span> |
| :--- | :---: | :--- |
| <span style="color: #EBCB8B;">**Host Firewall Blocks Incoming `PW3 -> host:8766` HTTP**</span> | Medium | Verify `PW3 -> host:8766/healthz` via `curl` over `wlan0` in `Step 3.2` before unplugging USB (`ufw` / host socket bind check). |
| <span style="color: #EBCB8B;">**`powerd` Auto-Suspends Kindle During `Mode 3B` Touch-Ready Idle**</span> | High | `dashboard_ctl.sh` sets `preventScreenSaver 1` for `Mode 3B` so `cyttsp4_mt` stays responsive, while `Mode 3A` explicitly releases `preventScreenSaver` only around controlled `rtc1/wakealarm` `mem` sleep. |
| <span style="color: #EBCB8B;">**Wi-Fi Drop or `host` Reboot Leaves Stale Screen**</span> | Low | `wireless_client.lua` uses `curl --connect-timeout 4 --max-time 10`; failed pulls preserve the current e-ink frame without crashing and retry cleanly on the next `300 s` tick or `[SYNC]` tap. |
| <span style="color: #EBCB8B;">**Getting Stuck in `Mode 3A` `mem` Sleep Loop**</span> | High | Early wake (`t_wake < t_target - 5 s` from pressing the power button) immediately launches the `20 s` interactive touch window with `[RDR]` exit, plus a `/mnt/us/STOP_DASHBOARD` sentinel file check on every wake. |

---

## <span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>

### <span style="color: #81A1C1;">**8.1 What Was Missing in Original Plan**</span>

* **Port `:8765` Sibling Service Collision:** `learn_AI_CAD_design`'s `sw/common/serve_3d.py` already occupied `0.0.0.0:8765` on `host`; moving `wireless_config.json` to `0.0.0.0:8766` (with `SO_REUSEADDR`) allowed both workstation servers to run concurrently.
* **Non-TTY `evtest` `4 KB` `glibc` Block Buffering:** Piping `evtest --grab` directly into `Lua 5.1.4` `io.popen` without a pseudo-TTY triggers `4 KB` full buffering in `glibc`. Wrapping `evtest` inside `SHELL=/mnt/us/extensions/ai_dashboard/bin/ev_pty_stream.sh /usr/bin/script -q -f /dev/null` restored line-flushed sub-`20 ms` tap delivery.
* **`PEKI` `KUAL.sh` Missing Background Ampersand (`&`):** `PEKI`'s stock `/mnt/us/documents/KUAL.sh` ran `nohup sh -c 'sleep 1; lipc-set-prop ... kindlelauncher'` synchronously without `&`, causing `appmgrd` to time out waiting for `savecontext` and unload `KualBooklet` on launch; patching `KUAL.sh` (`sleep 2; ... </dev/null >/dev/null 2>&1 &`) and clearing `/var/tmp/KUAL.cache` resolved it permanently.

### <span style="color: #81A1C1;">**8.2 Extra Additions & Enhancements**</span>

* **Zero-Dependency `/layout.tsv` Endpoint + Offline `[RDR]` Hitbox Fallback:** Added `/layout.tsv` alongside `/layout.json` so stock `Lua 5.1.4` parses hitboxes with zero external libraries, plus cached `/var/tmp/ai_dashboard_layout_<orient>.tsv` and hardcoded emergency `[RDR]` exit hitboxes if Wi-Fi goes offline.
* **Zero-Fork `/proc` Signaling (`0.16 s` Resume):** Replaced `/proc` shell `cat`/`cut`/`tr` subshells in `dashboard_ctl.sh` with POSIX parameter expansion and `/usr/bin/pkill`, cutting Reader UI `SIGCONT` resume latency from `0.65 s` down to `0.16 s`.

### <span style="color: #81A1C1;">**8.3 Project Scope Closure**</span>

* With wired USB `Stage 2` and cordless Wi-Fi + `MAX77696` `RTC` `Stage 3` verified across all `3` orientations (`PORTRAIT`, `LAND-R`, `LAND-L`), DVS closed the `hack_kindle` project scope cleanly at `Stage 3` (`4/4` Stages: `Stage 0`–`Stage 3`), concluding the repository with [conclusion.md](../conclusion.md) (ASD-STE100) and [reproduction_guide.md](../reproduction_guide.md).
