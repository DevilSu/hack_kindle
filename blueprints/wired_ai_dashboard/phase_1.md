# <span style="color: #88C0D0;">**Stage 2: Wired USB AI Workstation Dashboard & Touch Cockpit**</span>

### <span style="color: #81A1C1;">**Filename:** `phase_1.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-29 20:30 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-30 19:00 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.0.0 |
| <span style="color: #EBCB8B;">**Parent Blueprint**</span> | [overall.md](../overall.md) |
| <span style="color: #EBCB8B;">**Evidence Repository**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Completed 2026-11-30 19:00:22**</span> |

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
  - [<span style="color: #81A1C1;">4.1 Core Stage 2 Modules & Target Files</span>](#41-core-stage-2-modules--target-files)
  - [<span style="color: #81A1C1;">4.2 End-to-End Execution Lifecycle & Coordinate Mapping</span>](#42-end-to-end-execution-lifecycle--coordinate-mapping)
- [<span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>](#5-step-by-step-implementation-roadmap--verification-specifications)
  - [<span style="color: #81A1C1;">Step 2.1: Shared Kindle SSH/FBInk Transport & Hardware Profile Extension</span>](#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension)
  - [<span style="color: #81A1C1;">Step 2.2: Host Telemetry, Quota Window & projects_with_AI Stage Collectors</span>](#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors)
  - [<span style="color: #81A1C1;">Step 2.3: Adaptive 300 PPI XL-1 Swiss Cockpit Renderer & Hitbox Registry</span>](#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry)
  - [<span style="color: #81A1C1;">Step 2.4: Dual-Use KUAL Extension & Crash-Safe UI Pause / Touch Streamer</span>](#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer)
  - [<span style="color: #81A1C1;">Step 2.5: Interactive Wired Push & Touch Loop Daemon & Live Hardware Sign-Off</span>](#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off)
- [<span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>](#6-verification--sign-off-checklist)
- [<span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>](#7-risks-trade-offs--mitigation)
- [<span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>](#8-post-execution-retrospective--delta-analysis)

---

## <span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>

### <span style="color: #81A1C1;">**1.1 TL;DR**</span>

* <span style="color: #EBCB8B;">**Physical-Verified `XL-1` `300 PPI` Cockpit:**</span> Renders the hardware-approved `Option A` Swiss Cockpit at `24–78 px` (`5.8–18.7 pt`, zero text `< 24 px`) across `LAND-R` (`1448 x 1072`, `ROTATE_270` default), `LAND-L` (`ROTATE_90`), and `PORTRAIT` (`1072 x 1448`) with `flIntensity=0` pure reflective e-paper.
* <span style="color: #EBCB8B;">**Live Telemetry & Interactive Paging:**</span> Collects inode-deduplicated `.gemini-account2` tokens (`5 h` + `24 h` `8`-segment model gauges), scans `7` structured `projects_with_AI` repos into `2`-card pages (`PG 1/4..4/4`), and drives a tap-only `3`-card bottom-left carousel (`1 Threads` / `2 Daemons & Net` / `3 gs65 & PW3 Vitals`).
* <span style="color: #EBCB8B;">**Crash-Safe `KUAL` App & `evdev` Touch:**</span> Streams `/dev/input/event1` (`cyttsp4_mt`) taps over `0.3 ms` USB SSH to trigger `< PREV`, `NEXT >`, `< 1/3 ●○○ >`, `<> LAND-R`, and `[RDR]` Reader resume while `SIGSTOP`/`SIGCONT` + an `EXIT`/`HUP`/`INT`/`TERM` trap protects Kindle UI responsiveness.

### <span style="color: #81A1C1;">**1.2 ELI5 (Explain Like I'm 5)**</span>

> <span style="color: #B48EAD;">**ELI5:**</span> Because a `6.0"` Kindle screen packs `300` dots per inch—more than triple a normal laptop monitor—desktop-sized text looks tiny in person. We already tested multiple mockups straight on your Kindle screen and locked **`XL-1`**: crisp bold headlines, big `5 h` + `24 h` AI model gauges, two large repo cards per page, a tap-switched mini status carousel, and thick finger-friendly touch buttons.
>
> <br>
>
> Since the PW3 has no built-in tilt sensor and connects to `gs65` over a `0.3 ms` USB cable, your desktop computer handles all heavy log scanning, page drawing, and rotation math (`LAND-R` / `LAND-L` / `PORTRAIT`), then streams screenshots to `FBInk`. Whenever you tap `< PREV`, `NEXT >`, `<> LAND-R`, or `1/3`, the Kindle forwards that tap coordinate over USB so the screen flips instantly—and tapping `[RDR]` or unplugging USB wakes the normal Kindle book reader back up cleanly.

### <span style="color: #81A1C1;">**1.3 Sources**</span>

* [overall.md](../overall.md) — Locked `v1.1.0` adaptive `XL-1` wired-first -> wireless-RTC architecture plan.
* [diary.md](../diary.md) — Chronological engineering log documenting Stage 0 backup and Stage 1 jailbreak/FBInk bring-up.
* [summary.md](../jailbreak_and_toolchain/summary.md) — Verified Stage 1 endpoints (`192.168.15.244`), `Kindle-Direct` profile, and `FBInk` geometry (`1072 x 1448`, `canRotate=0`).
* [pw3_hardware_profile.json](../../hw/common/pw3_hardware_profile.json) — Shared machine-readable hardware specification (`PW3` / `Muscat` on `Wario`).

---

## <span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>

```text
+----------------------------------------------------------------------------------+
|          LAYER 1: HOST TELEMETRY & STATE ENGINE (gs65 / Python 3.14.4)           |
|  [collectors.py]                                                                 |
|   - Tokens: ~/.gemini-account2 + ~/.gemini (st_dev, st_ino dedup) + agy models   |
|   - Repos : ../*/readme.md Stage tables + diary.md + git log/status (7 repos)    |
|   - Strip : conversation_summaries.db (?mode=ro) + Telegram/Tailscale + PW3 batt |
+----------------------------------------+-----------------------------------------+
                                         | DashboardSnapshot + UIState (page, card, orient)
                                         v
+----------------------------------------------------------------------------------+
|         LAYER 2: ADAPTIVE 300 PPI XL-1 RENDERER & HITBOX ENGINE (gs65)           |
|  [eink_canvas.py] + [render_dashboard.py]                                        |
|   - Layout: Option A Swiss Cockpit (24-78 px type, 2 repo cards/pg, 3-card box)  |
|   - Controls: <> SIDE, < PREV / NEXT >, < 1/3 ●○○ >, [RDR] + exact HitboxRects   |
|   - Transform: LAND-R (ROTATE_270) | LAND-L (ROTATE_90) | PORTRAIT (1072x1448)   |
+---------------------+-----------------------------------+------------------------+
   fbink -f PNG push  |  (0.3 ms USB RNDIS SSH)           ^  16-byte struct input_event
   (GL16 + GC16 / 15) v                                   |  (/dev/input/event1)
+----------------------------------------------------------------------------------+
|        LAYER 3: PW3 KUAL APP, UI PAUSE & TOUCH STREAMER (192.168.15.244)         |
|  [/mnt/us/extensions/ai_dashboard/]                                              |
|   - dashboard_ctl.sh: preventScreenSaver=1, flIntensity=0, SIGSTOP cvm/awesome   |
|   - touch_stream.sh : EXIT/HUP/INT/TERM SIGCONT trap + stream /dev/input/event1  |
+----------------------------------------------------------------------------------+
```

---

## <span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>

### <span style="color: #81A1C1;">**3.1 Environment & Dependencies Table**</span>

| <span style="color: #EBCB8B;">**Component**</span> | <span style="color: #EBCB8B;">**Version / Identifier**</span> | <span style="color: #EBCB8B;">**Source / Path**</span> | <span style="color: #EBCB8B;">**Role in Stage 2**</span> |
| :--- | :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Kindle `PW3` + `FBInk`**</span> | `5.13.7` / `FBInk v1.25.0-179-gacf31a3` | `192.168.15.244` (`USBNetwork 0.22.N`) | Target `1072 x 1448` (`300 PPI`, `8 BPP`) EPDC display (`GL16`/`GC16`) |
| <span style="color: #EBCB8B;">**Touchscreen Hardware**</span> | `cyttsp4_mt` (`/dev/input/event1`) | `MT_X: 0..1071`, `MT_Y: 0..1447` | Raw capacitive multi-touch events streamed in `16 B` `input_event` structs |
| <span style="color: #EBCB8B;">**Host Python & Pillow**</span> | `Python 3.14.4` + `Pillow 12.1.1` | `gs65` system runtime | Telemetry aggregation, `8-bit` `"L"` rendering, and `ROTATE_270`/`90` |
| <span style="color: #EBCB8B;">**System TTF Fonts**</span> | `LiberationSans` & `DejaVuSansMono` | `/usr/share/fonts/truetype/{liberation,dejavu}/` | Crisp high-DPI typography (`24–78 px`, zero `< 24 px` labels) |
| <span style="color: #EBCB8B;">**Host SSH & Network**</span> | `OpenSSH` (`-F /dev/null`) + `Kindle-Direct` | `downloads/ssh/id_ed25519_kindle` | Passwordless `0.3 ms` `BatchMode=yes` command, PNG push, and event stream |

### <span style="color: #81A1C1;">**3.2 Architectural Assumptions**</span>

* <span style="color: #EBCB8B;">**Hardware-Verified Typography & Margin Budget:**</span> Because `1 pt = 4.17 px` on the `6.0"` `300 PPI` panel, all Stage 2 components enforce a strict `>= 24 px` (`5.8 pt`) font floor, `>= 46 px` touch button height, and `>= 10 px` button padding to match the physical `XL-1` sign-off.
* <span style="color: #EBCB8B;">**Strict Telemetry Privacy & Inode Deduplication:**</span> Token scanning reads strictly `transcript.jsonl` step metadata across `(st_dev, st_ino)` deduplicated profile directories (never opening `antigravity-oauth-token`) and opens `conversation_summaries.db` in `?mode=ro` read-only URI mode.
* <span style="color: #EBCB8B;">**Pause/Resume Kindle Reader Instead of Rebooting Framework:**</span> Using `SIGSTOP` on `cvm`, `awesome`, and `pillowd` (paired with `preventScreenSaver 1` and `flIntensity 0`) freezes competing X11/Reader touch handling immediately without tearing down Upstart jobs, restoring Reader UI in `< 0.5 s` via `SIGCONT`.
* <span style="color: #EBCB8B;">**Disconnect Safety Trap:**</span> If USB SSH disconnects or `push_daemon.py` exits, the remote wrapper script's `trap` (`EXIT HUP INT TERM`) unconditionally executes `SIGCONT` on paused UI processes and restores `preventScreenSaver 0` so the Kindle is never left frozen.
* <span style="color: #EBCB8B;">**Manual Frontlight Control Preserved:**</span> Stage 2 sets `flIntensity=0` on dashboard startup (matching DVS's pure reflective e-paper preference) via `dashboard_config.json` and restores prior `flIntensity` on exit cleanly.

---

## <span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>

### <span style="color: #81A1C1;">**4.1 Core Stage 2 Modules & Target Files**</span>

* <span style="color: #EBCB8B;">**`hw/common/pw3_hardware_profile.json`:**</span> Extended with `touch` (`device_node: /dev/input/event1`, `driver: cyttsp4_mt`, `x_max: 1071`, `y_max: 1447`), `display.orientations` (`land_r`, `land_l`, `portrait`), and `powerd` frontlight/screensaver LIPC keys.
* <span style="color: #EBCB8B;">**`sw/common/kindle_ssh.py`:**</span> Reusable sandbox-safe OpenSSH helper (`-F /dev/null` + `downloads/ssh/id_ed25519_kindle`), streaming PNG upload (`fbink -f` / `-c -f`), `max77696-battery` mV/uV parser, `lipc-set-prop` helpers, and background `/dev/input/event1` stream launcher.
* <span style="color: #EBCB8B;">**`sw/common/eink_canvas.py`:**</span> `300 PPI` Pillow toolkit (`fit_text`, `wrap_lines`, `draw_button`, `draw_segmented_bar`, `draw_stage_pills`), `HitboxRegistry` recording logical clickable boxes `(id, x0, y0, x1, y1)`, and final PNG orientation rotation helper.
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/dashboard_config.json`:**</span> User-tunable defaults (`default_orientation: "land_r"`, `fl_intensity: 0`, `refresh_interval_sec: 45`, `gc16_every_n_frames: 15`, rolling `5h` and `24h` reference token caps per model tier, and repo filter list).
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/collectors.py`:**</span> Collects inode-deduplicated `transcript.jsonl` token metrics, `agy models` tiers, `projects_with_AI` Stage tables + `diary.md` `Day X` + `git` recency across `7` repos, `conversation_summaries.db` threads, `antigravity-telegram.service`, `tailscale0`, `gs65` load/CPU temp, and `PW3` battery vitals into a `DashboardSnapshot` dataclass.
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/render_dashboard.py`:**</span> Renders `XL-1` (`LAND-R` / `LAND-L` `1448 x 1072` 2-column cockpit and responsive `PORTRAIT` `1072 x 1448` variant) with zero `< 24 px` labels, populating `PG 1/4..4/4` (`2` cards/page), Carousel `1/3..3/3`, and explicit hitboxes (`side_flip`, `repo_prev`, `repo_next`, `carousel_prev`, `carousel_next`, `reader_exit`).
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/kual_extension/` + `deploy_kual.py`:**</span> `KUAL` menu extension (`config.xml`, `menu.json`, `bin/dashboard_ctl.sh`, `bin/touch_stream.sh`) deployed over SSH to `/mnt/us/extensions/ai_dashboard/` providing 1-tap `Start LAND-R`, `Start LAND-L`, `Start PORTRAIT`, `Restore Reader UI`, and `state.json` persistence.
* <span style="color: #EBCB8B;">**`sw/subprojects/wired_ai_dashboard/push_daemon.py`:**</span> Main interactive wired runtime loop combining a `30–60 s` refresh ticker, `GL16` partial updates (`fbink -f`), `GC16` full-flash de-ghosting (`fbink -c -f`) every `15` frames or on page/orientation change, and instant `< 100 ms` `cyttsp4_mt` tap decoding on `gs65`.

### <span style="color: #81A1C1;">**4.2 End-to-End Execution Lifecycle & Coordinate Mapping**</span>

<span style="color: #EBCB8B;">**Inverse Framebuffer-to-Logical Touch Coordinate Mapping (`cyttsp4_mt`)**</span>

Linux `evdev` reports physical `cyttsp4_mt` touch coordinates $(x_{\text{fb}}, y_{\text{fb}}) \in [0, 1071] \times [0, 1447]$ on `BTN_TOUCH` lift (`value == 0` or `ABS_MT_TRACKING_ID == -1`). Before testing against `HitboxRegistry` boxes on the logical canvas (`(W_L, H_L)` = `(1448, 1072)` in Landscape or `(1072, 1448)` in Portrait), `push_daemon.py` applies the exact inverse of our canvas rotation transform with $(W, H) = (1072, 1448)$:

$$
(x_L,\, y_L) = \begin{cases} (x_{\text{fb}},\, y_{\text{fb}}) & \text{Portrait } (0^\circ) \\[4pt] (y_{\text{fb}},\, W - 1 - x_{\text{fb}}) & \text{Landscape USB-Right } (\text{ROTATE\_270}) \\[4pt] (H - 1 - y_{\text{fb}},\, x_{\text{fb}}) & \text{Landscape USB-Left } (\text{ROTATE\_90}) \end{cases}
$$

<span style="color: #EBCB8B;">**Interactive Control Loop Lifecycle**</span>

* <span style="color: #EBCB8B;">**Step A — Enter Dashboard Mode:**</span> DVS taps `KUAL` -> `AI Dashboard` -> `Start Wired (LAND-R)` (or `push_daemon.py` attaches directly over SSH), calling `dashboard_ctl.sh start <orient>`: saves previous `flIntensity`, sets `flIntensity=0` & `preventScreenSaver=1`, sends `SIGSTOP` to `cvm`/`awesome`/`pillowd`, and immediately paints Frame `1` with a clean `GC16` flash.
* <span style="color: #EBCB8B;">**Step B — Event-Driven Touch + Periodic Telemetry Loop:**</span> A background SSH channel streams `cat /dev/input/event1` (`16-byte` `<IIHHi` ARM packets) to `gs65` (`debounce = 220 ms`). Tapping `<> SIDE` cycles `LAND-R` -> `LAND-L` -> `PORTRAIT` with a `GC16` flash; `< PREV`/`NEXT >` flips repo pages `1/4..4/4`; `< 1/3 ●○○ >` switches the bottom-left carousel card (`1 Threads` -> `2 Daemons/Net` -> `3 gs65/PW3 Vitals`); `[RDR]` triggers clean Reader resume.
* <span style="color: #EBCB8B;">**Step C — Safe Exit to Reader:**</span> Tapping `[RDR]`, running `dashboard_ctl.sh stop`, hitting `Ctrl+C` on `push_daemon.py`, or unplugging the USB cable fires the remote cleanup `trap`, sending `SIGCONT` to `cvm`/`awesome`/`pillowd` and restoring `preventScreenSaver 0` + `flIntensity`.

---

## <span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>

### <span style="color: #81A1C1;">**Step 2.1: Shared Kindle SSH/FBInk Transport & Hardware Profile Extension**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Update `hw/common/pw3_hardware_profile.json` with verified `cyttsp4_mt` `evdev` bounds (`0..1071`, `0..1447`), `LAND-R` / `LAND-L` / `PORTRAIT` rotation specs, and `powerd` LIPC keys (`flIntensity`, `preventScreenSaver`).
   * Create `sw/common/kindle_ssh.py` unifying sandbox-safe OpenSSH execution (`-F /dev/null`), streaming PNG uploads (`fbink -f` vs `fbink -c -f`), `max77696-battery` mV/SoC reader, `flIntensity` getter/setter, and non-blocking `evdev` stream subprocess management.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/common/kindle_ssh.py` communicating with `root@192.168.15.244` and validating `hw/common/pw3_hardware_profile.json`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/common/kindle_ssh.py --self-test`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Live USB `g_ether` connection (`192.168.15.244`) and profile JSON assertions.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: SSH probe exit code `0`, parsed `fbink -e` dict (`1072 x 1448`), parsed battery `%` and voltage (`~4.0–4.2V`), `flIntensity` read/write round-trip, and valid JSON schema check.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `-F /dev/null` SSH succeeds in `BatchMode=yes`, assert `/dev/input/event1` exists with driver `cyttsp4_mt`, and restore initial `flIntensity` at end of probe.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-29 21:05:07**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `0.314 ms` avg USB RTT; `FBInk v1.25.0-179-gacf31a3` (`1072 x 1448`, `Muscat`); `cyttsp4_mt` (`0..1071` x `0..1447`) + `/mnt/us/usbnet/bin/evtest --grab` verified; battery `100%` (`4.20 V`, `Full`); true-zero LED cut verified (`bl=0`, `actual=0`, `bl_power=4`).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Added OpenSSH `ControlMaster=auto` (`ControlPersist=300`), automatic `/usr/bin/powerd_test -p` wake from `screenSaver`, and explicit sysfs writes (`brightness=0` + `bl_power=4` `FB_BLANK_POWERDOWN` on `/sys/class/backlight/max77696-bl/`) because Amazon `powerd` clamps `flIntensity=0` to `flRawIntensity=1` (`actual_brightness=1`).
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension](backup_evidences.md#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension)

### <span style="color: #81A1C1;">**Step 2.2: Host Telemetry, Quota Window & projects_with_AI Stage Collectors**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/subprojects/wired_ai_dashboard/dashboard_config.json` and `sw/subprojects/wired_ai_dashboard/collectors.py`.
   * Parse `transcript.jsonl` files across `.gemini-account2` (Primary) and `.gemini` / `snap` roots with strict `(st_dev, st_ino)` deduplication into rolling `5 h`, `24 h`, and total token counters per model tier (`Orchestrator`, `Gemini 4 Pro`, `Flash Worker`, `Claude 5.5`).
   * Parse `readme.md` Stage tables, `blueprints/diary.md` latest `Day X` + summary sentences, and `git log -1` / `git status -s` across the `7` structured blueprint repos; query `conversation_summaries.db` (`?mode=ro`), `antigravity-telegram.service`, `tailscale0`, and `gs65` CPU/temp/RAM.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/subprojects/wired_ai_dashboard/collectors.py` against live `gs65` logs, SQLite DB, systemd, and `projects_with_AI` tree.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wired_ai_dashboard/collectors.py --self-test`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Live `.gemini` / `.gemini-account2` brain directories, synthetic duplicate bind-mount test fixture in temp dir, and live workspace repo tree.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: JSON `DashboardSnapshot` payload (`5h` / `24h` / cumulative tokens, deduplicated profile count, `7` repo cards sorted by recency, `3` live threads, daemon/vital metrics) and exit code `0`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `(st_dev, st_ino)` deduplication prevents double-counting when two paths share an inode, assert zero exceptions if one repo lacks `diary.md`, and assert all `7` blueprint repos report non-empty stage counts.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-29 21:09:12**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `2` deduplicated profile roots (`8.32M` `5 h` / `9.33M` `24 h` / `22.32M` total tokens across `993` steps); all `7` structured repos parsed with real `Stage`/`Phase` pills + `Day X` + git SHA/recency; `3` live threads from `conversation_summaries.db` (`?mode=ro`).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Supported both lowercase `readme.md` and uppercase `README.md` (`mic_arr_spatial`, `realtime_anc`), parsed both `Stage 0..5` and `Phase 1..3` table schemas, and added `/proc/[0-9]*/cmdline` daemon detection fallback when `bwrap` hides user systemd D-Bus.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors](backup_evidences.md#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors)

### <span style="color: #81A1C1;">**Step 2.3: Adaptive 300 PPI XL-1 Swiss Cockpit Renderer & Hitbox Registry**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/common/eink_canvas.py` and `sw/subprojects/wired_ai_dashboard/render_dashboard.py`.
   * Implement `XL-1` Swiss Cockpit rendering for all `3` orientations (`land_r` `1448 x 1072` -> `ROTATE_270`, `land_l` `1448 x 1072` -> `ROTATE_90`, `portrait` `1072 x 1448`), all `4` project pages (`2` cards/page across `7` repos), and all `3` carousel cards (`1 Threads`, `2 Daemons/Net`, `3 gs65/PW3 Vitals`), enforcing `font >= 24 px` and emitting exact `HitboxRegistry` boxes for `side_flip`, `repo_prev`, `repo_next`, `carousel_prev`, `carousel_next`, and `reader_exit`.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/common/eink_canvas.py` + `sw/subprojects/wired_ai_dashboard/render_dashboard.py`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wired_ai_dashboard/render_dashboard.py --self-test`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Live `DashboardSnapshot` across `(land_r, land_l, portrait)` x `(page 0..3)` x `(carousel 0..2)`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Rotated `1072 x 1448` grayscale (`"L"`) output PNGs saved in `hw/subprojects/wired_ai_dashboard/`, round-trip coordinate test assertions (mapping center of each touchscreen button `(x_fb, y_fb)` back to the expected hitbox ID), and visual `read_file` PNG audit.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert minimum rendered font `>= 24 px`, zero overlapping bounding boxes in `HitboxRegistry`, exact `1072 x 1448` rotated PNG dimensions, and 100% forward/inverse touch hitbox round-trip match across all `3` orientations.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-29 21:11:59**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `63` forward/inverse touch hitbox round-trip assertions passed across `land_r`, `land_l`, and `portrait` x `3` carousel slides; strict `>= 24 px` font floor enforced; `3` verified sample PNGs exported to `hw/subprojects/wired_ai_dashboard/`.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Adapted `portrait` (`1072 x 1448`) to `1` giant repo card/page (`PG 1/7`) so Portrait preserves `>= 24 px` fonts identically to `2`-card/page (`PG 1/4`) Landscape.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry](backup_evidences.md#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry)

### <span style="color: #81A1C1;">**Step 2.4: Dual-Use KUAL Extension & Crash-Safe UI Pause / Touch Streamer**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/subprojects/wired_ai_dashboard/kual_extension/` (`config.xml`, `menu.json`, `bin/dashboard_ctl.sh`, `bin/touch_stream.sh`) and `sw/subprojects/wired_ai_dashboard/deploy_kual.py`.
   * Deploy to `/mnt/us/extensions/ai_dashboard/` over USB SSH with `chmod +x`; implement `SIGSTOP`/`SIGCONT` UI pause (`cvm`, `awesome`, `pillowd`), `preventScreenSaver 1`/`0`, `flIntensity=0` save/restore, `state.json` persistence, and `trap` recovery on disconnect.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `/mnt/us/extensions/ai_dashboard/bin/{dashboard_ctl.sh,touch_stream.sh}` deployed by `deploy_kual.py` on `PW3`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wired_ai_dashboard/deploy_kual.py --verify`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Remote calls `dashboard_ctl.sh start land_r`, `status`, `stop`, and simulated unexpected SSH kill on `touch_stream.sh`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: `KUAL` JSON schema check (`config.xml`/`menu.json`), process states (`T` stopped vs `S`/`R` running) for `cvm`/`awesome`/`pillowd`, `preventScreenSaver` property, and recovery time `< 1.0 s`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `start` pauses Reader processes (`ps` state `T`) and activates `preventScreenSaver=1`; assert BOTH `stop` AND abrupt SSH stream termination trigger `SIGCONT` (`ps` state `!= T`) cleanly.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-29 21:17:07**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `4` files deployed to `/mnt/us/extensions/ai_dashboard/`; `awesome`, `pillowd`, `cvm` verified stopped (`stat=T`) on `start` and resumed (`0.65 s` stop latency) both on explicit `stop` and on simulated SSH kill via `EXIT HUP INT TERM` trap.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Matched `cvm`/`awesome`/`pillowd` via `/proc/[0-9]*/comm` (covering UID `9000` Java `cvm`) and paired with `/mnt/us/usbnet/bin/evtest --grab /dev/input/event1` (`EVIOCGRAB`) so `Xorg` queues zero touch clicks while dashboard mode is active.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer](backup_evidences.md#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer)

### <span style="color: #81A1C1;">**Step 2.5: Interactive Wired Push & Touch Loop Daemon & Live Hardware Sign-Off**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `sw/subprojects/wired_ai_dashboard/push_daemon.py` combining non-blocking `30–60 s` telemetry collection + `fbink -f` pushes, automatic `GC16` full-flash de-ghosting every `15` frames or on layout/page transitions, and live `/dev/input/event1` (`cyttsp4_mt`) `16 B` `input_event` decoding (`220 ms` debounce).
   * Wire all `5` touch actions (`< PREV`, `NEXT >`, `< 1/3 ●○○ >`, `<> SIDE`, `[RDR]`) plus systemd user unit / CLI `--once` / `--daemon` modes for clean day-to-day desk operation.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/subprojects/wired_ai_dashboard/push_daemon.py` end-to-end against physical `PW3` (`192.168.15.244`).
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/wired_ai_dashboard/push_daemon.py --verify-loop` + physical hardware tap test (`DVS` taps `NEXT >`, `< 1/3 ●○○ >`, `<> SIDE`, and `[RDR]` on PW3 screen).
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Live USB SSH loop + synthetic `input_event` unit packet replay + real finger taps on PW3 capacitive touchscreen.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Render+upload+`fbink` frame latency (`< 1.5 s`), tap-to-refresh response (`< 1.0 s`), zero X11 phantom clicks behind paused UI, clean `GC16` flash on page/orientation change, and clean `[RDR]` Reader return.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert synthetic packet parser decodes `ABS_MT_POSITION_X`/`Y` + `BTN_TOUCH` release across `LAND-R`/`LAND-L`/`PORTRAIT`, verify live periodic `GL16` + periodic `GC16` refresh on PW3, and obtain DVS live physical touch & readability sign-off.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-30 19:00:22**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `0.170–0.230 s` physical finger-tap response verified live across all `5` actions (`side_flip` `land_l -> portrait -> land_r -> land_l`, `repo_prev` `4/4..1/4`, `repo_next`, `carousel_next` `1/3..3/3`, and `reader_exit` `RDR` back to Kindle Reader); `0.258 s` live periodic `GL16` refresh tick (`refresh_interval_sec: 45` default).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Implemented `EvtestTapDecoder` retaining per-slot `ABS_MT_POSITION_X`/`Y` across consecutive taps (handling kernel `input_mt` unchanged-axis suppression) over line-buffered `ssh -tt` PTY, cached `DashboardSnapshot` in memory for `< 0.23 s` tap turns, and enabled `45 s` background periodic refresh.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off](backup_evidences.md#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off)

---

## <span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>

| <span style="color: #EBCB8B;">**Step #**</span> | <span style="color: #EBCB8B;">**Subsystem / Task**</span> | <span style="color: #EBCB8B;">**Implementation Scope**</span> | <span style="color: #EBCB8B;">**Primary Verification SUT & Runner**</span> | <span style="color: #EBCB8B;">**Key Pass Criteria**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`Step 2.1`** | Shared SSH/FBInk & Profile | `pw3_hardware_profile.json`, `kindle_ssh.py` | `python3 sw/common/kindle_ssh.py --self-test` | `BatchMode=yes` `-F /dev/null` SSH OK; `event1` `cyttsp4_mt` probed; battery mV & `flIntensity` verified | <span style="color: #A3BE8C;">**2026-11-29 21:05:07**</span> · [Evidence](backup_evidences.md#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension) |
| **`Step 2.2`** | Telemetry & Repo Collectors | `dashboard_config.json`, `collectors.py` | `python3 sw/subprojects/wired_ai_dashboard/collectors.py --self-test` | Inode-dedup `transcript.jsonl` counts (`0` double-count); `7` repo stages & `diary.md` parsed; `conversation_summaries.db` RO query OK | <span style="color: #A3BE8C;">**2026-11-29 21:09:12**</span> · [Evidence](backup_evidences.md#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors) |
| **`Step 2.3`** | `XL-1` Renderer & Hitboxes | `eink_canvas.py`, `render_dashboard.py` | `python3 sw/subprojects/wired_ai_dashboard/render_dashboard.py --self-test` | `>= 24 px` floor enforced across `LAND-R`/`LAND-L`/`PORTRAIT`; `PG 1/4` + `1/3..3/3` PNGs visually verified; `100%` touch round-trip match | <span style="color: #A3BE8C;">**2026-11-29 21:11:59**</span> · [Evidence](backup_evidences.md#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry) |
| **`Step 2.4`** | `KUAL` App & UI Pause Trap | `kual_extension/*`, `deploy_kual.py` | `python3 sw/subprojects/wired_ai_dashboard/deploy_kual.py --verify` | `/mnt/us/extensions/ai_dashboard/` deployed; `SIGSTOP` pauses `cvm`/`awesome`; disconnect `trap` restores Reader `< 1.0 s` | <span style="color: #A3BE8C;">**2026-11-29 21:17:07**</span> · [Evidence](backup_evidences.md#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer) |
| **`Step 2.5`** | Wired Push + Touch Loop | `push_daemon.py` | `python3 sw/subprojects/wired_ai_dashboard/push_daemon.py --verify-loop` | `< 1.5 s` USB push + `GL16`/`GC16` cycle; physical taps (`NEXT >`, `<> SIDE`, `1/3`, `[RDR]`) verified live on PW3 | <span style="color: #A3BE8C;">**2026-11-30 19:00:22**</span> · [Evidence](backup_evidences.md#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off) |

---

## <span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>

| <span style="color: #EBCB8B;">**Risk**</span> | <span style="color: #EBCB8B;">**Severity**</span> | <span style="color: #EBCB8B;">**Mitigation Plan**</span> |
| :--- | :---: | :--- |
| <span style="color: #EBCB8B;">**E-Ink Ghosting After Repeated Partial Updates**</span> | Medium | Use `fbink -f` (`GL16`) for fast `30–60 s` telemetry ticks and trigger full-flash `fbink -c -f` (`GC16`) every `15` frames as well as on page/carousel/orientation switches. |
| <span style="color: #EBCB8B;">**Taps Bleed Through to Background Kindle Reader (`cvm` / `Xorg`)**</span> | High | `dashboard_ctl.sh start` sends `SIGSTOP` to `cvm`, `awesome`, and `pillowd` while `evtest --grab` (`EVIOCGRAB`) blocks `Xorg` from receiving `/dev/input/event1` events. |
| <span style="color: #EBCB8B;">**USB Unplug Leaves Kindle Stuck With Stopped GUI**</span> | High | `touch_stream.sh` binds `trap cleanup EXIT HUP INT TERM` directly on the Kindle SSH session so cable disconnect immediately triggers `SIGCONT` and resets `preventScreenSaver 0`. |
| <span style="color: #EBCB8B;">**`bwrap` Bind-Mount Double-Counts `.gemini-account2` Tokens**</span> | Medium | `collectors.py` keys every scanned profile directory by `(st_dev, st_ino)` before reading `transcript.jsonl`, preventing double-counting between `~/.gemini` and `~/.gemini-account2`. |

---

## <span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>

### <span style="color: #81A1C1;">**8.1 What Was Missing in Original Plan**</span>

* <span style="color: #EBCB8B;">**`powerd` Residual Frontlight Floor (`flIntensity=0 -> flRawIntensity=1`):**</span> Setting `lipc-set-prop com.lab126.powerd flIntensity 0` left `/sys/class/backlight/max77696-bl/brightness=1` (`bl_power=0`) glowing dimly; true `0 mA` cut required writing `brightness=0` and `bl_power=4` (`FB_BLANK_POWERDOWN`) directly via `sysfs`.
* <span style="color: #EBCB8B;">**`Xorg` `evdev` Ring Buffer & `powerd` `screenSaver` Wake:**</span> `SIGSTOP` alone without `EVIOCGRAB` allowed `Xorg` (`pid 2638`) to buffer clicks while stopped, and `powerd` entering `screenSaver` powered down `cyttsp4_mt` scanning until woken by `/usr/bin/powerd_test -p`.
* <span style="color: #EBCB8B;">**Linux MT Type-B Unchanged-Axis Suppression:**</span> Consecutive taps at identical `X` or `Y` omit unchanged `ABS_MT_POSITION_X`/`Y` events, requiring `EvtestTapDecoder` to persist per-slot coordinates across touch cycles.

### <span style="color: #81A1C1;">**8.2 Extra Additions & Enhancements**</span>

* <span style="color: #EBCB8B;">**OpenSSH `ControlMaster` Multiplexing (`0.17–0.23 s` Tap Turnaround):**</span> Added `ControlMaster=auto` for frame pushes alongside cached in-memory `DashboardSnapshot` updates, achieving `< 230 ms` physical button response.
* <span style="color: #EBCB8B;">**Seamless Reader <-> Dashboard Round-Trip:**</span> Added an on-screen `RDR` exit button plus `state.json` polling so exiting to Kindle Reader and re-launching via `KUAL` works without restarting the host daemon.
* <span style="color: #EBCB8B;">**Generalized Workspace Stage/Phase Parser:**</span> Extended `collectors.py` to support both `readme.md`/`README.md` and both `Stage 0..5` and `Phase 1..3` table schemas across all `7` sibling repos.

### <span style="color: #81A1C1;">**8.3 Impact on Next Steps (`wireless_rtc_dashboard`)**</span>

* Stage 3 (`wireless_rtc_dashboard`) can reuse `collectors.py`, `eink_canvas.py`, `render_dashboard.py`, and the verified `max77696-bl` `bl_power=4` true-off SOP verbatim—serving pre-rendered `1072 x 1448` PNGs over a lightweight `gs65` HTTP endpoint to `PW3`'s `/usr/bin/curl` + `MAX77696` `/sys/class/rtc/rtc1/wakealarm` loop (plus optional cordless Wi-Fi SSH interactive mode).
* Added [summary.md](summary.md) archiving verified Stage 2 latencies, touch controls, and operational SOPs.
