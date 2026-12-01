# <span style="color: #88C0D0;">**Kindle PW3 AI Workstation Dashboard Plan**</span>

### <span style="color: #81A1C1;">**Filename:** `overall.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-29 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-30 20:10 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.2.0 |
| <span style="color: #EBCB8B;">**Host / Target**</span> | `gs65` (`Ubuntu 26.04 LTS`) -> Kindle Paperwhite 3 (`PW3` / `DP75SDI` / `Musashi` / `Kindle 5.13.7`) |
| <span style="color: #EBCB8B;">**Desired UX**</span> | Adaptive `1448 x 1072` (`LAND-R` / `LAND-L`) & `1072 x 1448` (`PORTRAIT` cordless default) `300 PPI` `XL-1` Swiss Cockpit (`24–78 px` type, `[SYNC]` On-Demand Refresh, `PG 1/4..1/7` Pager, `3`-Card Tap Carousel & `evdev` Touch) |
| <span style="color: #EBCB8B;">**Reference Template**</span> | [`learn_AI_CAD_design`](https://github.com/DevilSu/learn_AI_CAD_design) |
| <span style="color: #EBCB8B;">**Supporting Research**</span> | [Audit & Jailbreak SOP](research/device_audit_and_jailbreak_process.md) / [Capabilities & Examples](research/post_jailbreak_capabilities_and_examples.md) / [Project Diary](diary.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #88C0D0;">**Stage 1 & Stage 2 Completed — Stage 3 (`wireless_rtc_dashboard`) Blueprint Approved**</span> |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Host-Rendered E-Ink Dashboard Architecture**</span>](#1-host-rendered-e-ink-dashboard-architecture)
  - [<span style="color: #81A1C1;">1.1 Why Host Pillow Rendering Plus FBInk Beats the 2015 Browser</span>](#11-why-host-pillow-rendering-plus-fbink-beats-the-2015-browser)
  - [<span style="color: #81A1C1;">1.2 Telemetry Collectors & Subsystem Breakdown</span>](#12-telemetry-collectors--subsystem-breakdown)
- [<span style="color: #88C0D0;">**2. Wired-First to Wireless-RTC Dataflow**</span>](#2-wired-first-to-wireless-rtc-dataflow)
  - [<span style="color: #81A1C1;">2.1 Dual-Transport Architecture Diagram</span>](#21-dual-transport-architecture-diagram)
  - [<span style="color: #81A1C1;">2.2 Stage 2 Wired vs. Stage 3 Wireless-RTC Comparison & Power Physics</span>](#22-stage-2-wired-vs-stage-3-wireless-rtc-comparison--power-physics)
- [<span style="color: #88C0D0;">**3. Progressive Subproject Roadmap**</span>](#3-progressive-subproject-roadmap)
  - [<span style="color: #81A1C1;">3.1 Multi-Stage Progression</span>](#31-multi-stage-progression)
  - [<span style="color: #81A1C1;">3.2 Subproject Scope Breakdown</span>](#32-subproject-scope-breakdown)
- [<span style="color: #88C0D0;">**4. Tripartite Repository Layout**</span>](#4-tripartite-repository-layout)

---

## <span style="color: #88C0D0;">**1. Host-Rendered E-Ink Dashboard Architecture**</span>

### <span style="color: #81A1C1;">**1.1 Why Host Pillow Rendering Plus FBInk Beats the 2015 Browser**</span>

Because the `2015` `PW3` ships with an aging WebKit browser lacking modern ES6+/CSS Grid support and runs on `512 MB` LPDDR2 RAM over an older `glibc` userland, running live dashboards directly in the browser causes layout failures, sluggish refreshes, and heavy battery draw. Instead, `hack_kindle` splits responsibilities cleanly across host and device:

* <span style="color: #EBCB8B;">**Host Collection & Adaptive `XL-1` Rendering on `gs65` (`Python` + `Pillow`):**</span> All Antigravity log parsing, quota reset calculations, Git/stage scanning, typography, segmented gauges, and `300 PPI` `8-bit` grayscale dithering run on `gs65` in milliseconds. Live hardware probing confirmed `PW3` (`Muscat` on `Wario`) has **no onboard IMU** (`event0` = `max77696-onkey`, `event1` = `cyttsp4_mt` `0..1071` x `0..1447`, `fbink -e` `canRotate=0`), so `gs65` renders the hardware-verified **`XL-1` Swiss Cockpit** (`24–78 px` / `5.8–18.7 pt` type, zero text `< 24 px`, `46–54 px` tall touch targets, `flIntensity=0` pure reflective default) and applies lossless `ROTATE_270` (`LAND-R`, default USB cable on right), `ROTATE_90` (`LAND-L`), or `0°` (`PORTRAIT`).
* <span style="color: #EBCB8B;">**Target Display Engine (`FBInk` on `/dev/fb0`):**</span> The jailbroken Kindle receives the pre-rendered `1072 x 1448` PNG (via `USBNetwork` `g_ether` push in Stage 2 or LAN HTTP pull in Stage 3) and paints it straight to the `i.MX6` EPDC with explicit `GL16` / `DU` partial waveforms and periodic `GC16` full-flash de-ghosting.
* <span style="color: #EBCB8B;">**Zero Browser & Lockscreen Interference (Dual-Use `KUAL` App + Safety Trap):**</span> Normal Kindle e-book reading stays intact; launching `/mnt/us/extensions/ai_dashboard/` provides `Start Wired [LAND-R / LAND-L / PORTRAIT]`, `Start Wireless`, and `Stop & Return to Reader` actions—suppressing Amazon's screensaver (`preventScreenSaver 1`) and pausing `cvm` / `awesome` / `pillowd` via `SIGSTOP`/`SIGCONT` (with an `EXIT`/`HUP`/`INT`/`TERM` trap for `< 0.5 s` Reader resume).

For both host canvas rotation and Stage 2 `/dev/input/event1` (`cyttsp4_mt`) touch coordinate inversion across $(W, H) = (1072, 1448)$, logical UI pixels $(x_L, y_L)$ map deterministically to physical framebuffer coordinates $(x_{\text{fb}}, y_{\text{fb}})$ via:

$$
(x_{\text{fb}},\, y_{\text{fb}}) = \begin{cases} (x_L,\, y_L) & \text{Portrait } (1072 \times 1448) \\[4pt] (W - 1 - y_L,\, x_L) & \text{Landscape USB-Right } (1448 \times 1072,\ \text{ROTATE\_270}) \\[4pt] (y_L,\, H - 1 - x_L) & \text{Landscape USB-Left } (1448 \times 1072,\ \text{ROTATE\_90}) \end{cases}
$$

### <span style="color: #81A1C1;">**1.2 Telemetry Collectors & Subsystem Breakdown**</span>

| <span style="color: #EBCB8B;">**Subsystem / Collector**</span> | <span style="color: #EBCB8B;">**Data Source on `gs65` / `PW3`**</span> | <span style="color: #EBCB8B;">**Role in Workstation Hub**</span> |
| :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**AI Token Collector**</span> | `~/.gemini-account2/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl` (Primary) + `~/.gemini/...` (Secondary) | Aggregates per-model `input_tokens`, `cache_read_tokens`, `output_tokens`, and `created_at` timestamps, deduplicated by `(st_dev, st_ino)` so `antigravity-cli-daemon-2.service` `bwrap` bind mounts never double-count |
| <span style="color: #EBCB8B;">**Quota & Reset Engine**</span> | `agy models` tiers + tunable `5 h` / `24 h` reference caps + `Reset In` countdown | Displays rolling `5 h` + `24 h` `8`-segment model gauges (`Orchestrator`, `Gemini 4 Pro`, `Flash Worker`, `Claude 5.5`) and live `Reset In: HHh MMm` countdown |
| <span style="color: #EBCB8B;">**`projects_with_AI` Tracker**</span> | `../*/readme.md` Stage tables, `../**/blueprints/diary.md` `Day X` entries, and `git log -1` / `git status` | Scans `7` structured blueprint repos sorted by recency and paginates **`2` large `426 px` cards/page (`PG 1/4..4/4`)** with `[S0..S4]` stage pills, `Day X`, `git` status, and wrapped diary summary |
| <span style="color: #EBCB8B;">**Live Workstation Carousel**</span> | `conversation_summaries.db` (`?mode=ro`), `antigravity-telegram.service`, `tailscale0`, `gs65` CPU/temp/RAM, `max77696-battery` | Bottom-left **tap-only `3`-card carousel** (`1/3 Active Threads` -> `2/3 Telegram / Tailscale / USB SSH` -> `3/3 gs65 Vitals + PW3 Battery`) holding selection until tapped |
| <span style="color: #EBCB8B;">**Kindle Display, `KUAL` & Touch**</span> | `/mnt/us/extensions/ai_dashboard/` (`KUAL` app), `FBInk` (`gl16`/`gc16`/`du`), `/dev/input/event1` (`cyttsp4_mt`), `bl_power=4`, `Lua 5.1.4` + `MAX77696` `rtc1/wakealarm` | Pauses `cvm`/`awesome`/`pillowd` with `< 0.65 s` `SIGCONT` recovery; handles `6` touch hitboxes (`[RDR]`, `[SYNC]` on-demand refresh, `<> SIDE`, `< PREV`, `NEXT >`, `< 1/3 ●○○ >`) over USB SSH (Stage 2) or autonomous local `Lua` HTTP client + `5 min` `PORTRAIT` RTC sleep (Stage 3) |

---

## <span style="color: #88C0D0;">**2. Wired-First to Wireless-RTC Dataflow**</span>

### <span style="color: #81A1C1;">**2.1 Dual-Transport Architecture Diagram**</span>

```mermaid
flowchart LR
    subgraph HOST ["gs65 Host Collectors & XL-1 Renderer (Python)"]
        AGY["Antigravity Logs<br/>(.gemini-account2 Primary + inode dedup)"]
        QUOTA["Quota & Reset Engine<br/>(agy models + 5h/24h Reference Caps)"]
        REPOS["projects_with_AI Paged Scanner<br/>(7 Repos, PG 1/4 Land & PG 1/7 Port)"]
        CAROUSEL["3-Card Tap Carousel<br/>(Threads / Daemons / gs65 & PW3 Vitals)"]
        AGY --> RENDER["Responsive XL-1 Pillow Renderer<br/>([SYNC] + 1448x1072 / 1072x1448)"]
        QUOTA --> RENDER
        REPOS --> RENDER
        CAROUSEL --> RENDER
    end

    RENDER -->|"Stage 2 (Wired): USB g_ether 192.168.15.244"| FB["Kindle PW3 FBInk<br/>(GL16 Updates + Periodic GC16 Flash)"]
    RENDER -->|"Stage 3 (Wireless HTTP :8765): 5m PORTRAIT + ?force=1"| FB
    TOUCH["Touch Input (/dev/input/event1)<br/>([RDR] [SYNC] [<>] [< PREV] [NEXT >] [1/3])"] -->|"Stage 2 USB SSH / Stage 3 Local Lua HTTP"| RENDER
```

### <span style="color: #81A1C1;">**2.2 Stage 2 Wired vs. Stage 3 Wireless-RTC Comparison & Power Physics**</span>

Building <span style="color: #EBCB8B;">**wired USB (`g_ether`) first**</span> in Stage 2 isolated collector parsing, `XL-1` `300 PPI` typography, and `evtest --grab` touch hitboxes; <span style="color: #EBCB8B;">**wireless HTTP + `MAX77696` (`wireless_rtc_dashboard`)**</span> in Stage 3 untethers the Kindle in `PORTRAIT` (`1072 x 1448`) with a `5 min` (`300 s`) cadence and an on-screen `[SYNC]` button across two `KUAL`-selectable cordless profiles:

| <span style="color: #EBCB8B;">**Dimension**</span> | <span style="color: #EBCB8B;">**Stage 2: Wired USB (`wired_ai_dashboard`)**</span> | <span style="color: #EBCB8B;">**Stage 3: Cordless (`Mode 3B` Touch-Ready / `Mode 3A` RTC Sleep)**</span> |
| :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Transport Link**</span> | Single Micro-USB `g_ether` RNDIS (`PW3` `192.168.15.244` <-> `gs65` `192.168.15.201`) | `2.4 GHz` Wi-Fi pulling `http://<gs65>:8765/frame.png` & `/layout.json` via `curl` |
| <span style="color: #EBCB8B;">**Default Orientation**</span> | `LAND-R` / `LAND-L` (`1448 x 1072`, `PG 1/4`) | `PORTRAIT` (`1072 x 1448`, `PG 1/7`, switchable on screen via `<> PORT`) |
| <span style="color: #EBCB8B;">**Refresh & `[SYNC]`**</span> | `45 s` live updates + instant `1`-tap `[SYNC]` (`?force=1`) | `5 min` (`300 s`) auto-pull + `1`-tap `[SYNC]` anytime (`Mode 3B`) or via `20 s` power-button wake window (`Mode 3A` `rtc1/wakealarm`) |
| <span style="color: #EBCB8B;">**Power Budget**</span> | Continuous `5 V` USB host power (`bl_power=4` LED off) | `1408 mAh` Li-ion cell (`~14–24 h+` Touch-Ready `Mode 3B`; `~1.5–3 wk` `mem` Deep-Sleep `Mode 3A`) |
| <span style="color: #EBCB8B;">**Ghosting Mitigation**</span> | Full `GC16` flash every `15` frames or on `[SYNC]` / flip | Full `GC16` flash every `12` pulls (`1 h`) or on `[SYNC]` / orientation flip |

For Stage 3 cordless autonomy on the `PW3` cell ($C_{\text{batt}} \approx 1400\text{ mAh}$, aging factor $\eta \approx 0.80$), average current $I_{\text{avg}}$ and runtime $T_{\text{batt}}$ scale with the active Wi-Fi/render wake duration $t_{\text{wake}}$ per sleep interval $T_{\text{period}}$:

$$
I_{\text{avg}} = \frac{I_{\text{active}} \cdot t_{\text{wake}} + I_{\text{sleep}} \cdot \left(T_{\text{period}} - t_{\text{wake}}\right)}{T_{\text{period}}}, \qquad T_{\text{batt}} \approx \frac{C_{\text{batt}} \cdot \eta}{I_{\text{avg}}}
$$

---

## <span style="color: #88C0D0;">**3. Progressive Subproject Roadmap**</span>

### <span style="color: #81A1C1;">**3.1 Multi-Stage Progression**</span>

```mermaid
graph LR
    classDef done fill:#4C566A,stroke:#A3BE8C,stroke-width:2px,color:#ECEFF4;
    classDef next fill:#88C0D0,stroke:#81A1C1,stroke-width:2px,color:#2E3440;
    classDef future fill:#3B4252,stroke:#4C566A,stroke-width:2px,color:#D8DEE9;

    S0["Stage 0: Audit, Backup & Research<br/>UTF-8 Clone (668 MiB) & Capability Map"]:::done -->
    S1["Stage 1: Jailbreak & Core Toolchain<br/>WinterBreak, OTA Lock, g_ether SSH & FBInk"]:::done -->
    S2["Stage 2: Wired USB Dashboard<br/>XL-1 Cockpit + evdev Touch Pager"]:::done -->
    S3["Stage 3: Wireless 5m Portrait Hub<br/>Lua Touch Client + MAX77696 RTC"]:::next -->
    S4["Stage 4: Multi-Posture Desk Dock<br/>Parametric build123d Stand & Views"]:::future
```

### <span style="color: #81A1C1;">**3.2 Subproject Scope Breakdown**</span>

| <span style="color: #EBCB8B;">**Stage**</span> | <span style="color: #EBCB8B;">**Subproject**</span> | <span style="color: #EBCB8B;">**Goal & Engineering Focus**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :---: |
| <span style="color: #EBCB8B;">**Stage 0**</span> | **`research` & `backups`** | Baseline `PW3` (`5.13.7`) audit, `,utf8` remount restoring `108/140` CJK filenames, verified `1:1` stock mirror (`202` dirs, `908` files, `668.05 MiB`, `0` SHA-256 mismatches), live `145 MB` OTA catch, and capability study ([Audit](research/device_audit_and_jailbreak_process.md) / [Capabilities](research/post_jailbreak_capabilities_and_examples.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 1**</span> | **`jailbreak_and_toolchain`** | Purged `update.bin.tmp.partial`, ran `WinterBreak v2.1.0` (`KMC v2.6.0`), installed `PEKI` + `MRPI` + `USBNetwork 0.22.N`, locked `otaupd.bck`/`otav3.bck`, and verified `Kindle-Direct` `g_ether` (`192.168.15.244`) root SSH + `FBInk` `1072 x 1448` smoke render ([Phase 1](jailbreak_and_toolchain/phase_1.md) / [Summary](jailbreak_and_toolchain/summary.md) / [Evidence](jailbreak_and_toolchain/backup_evidences.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 2**</span> | **`wired_ai_dashboard`** | Hardware-verified **`XL-1` Swiss Cockpit** (`1448 x 1072` `LAND-R`/`LAND-L` & `1072 x 1448` `PORTRAIT`, `24–78 px` type @ `300 PPI`, `bl_power=4` true-zero LED cut) over USB `g_ether`: `.gemini-account2` inode-dedup collectors, `45 s` live refresh, `2`-card/page `PG 1/4` tracker, tap-only `3`-card carousel, `0.17–0.23 s` `evtest --grab` touch controls, and crash-safe `KUAL` launcher ([Phase 1](wired_ai_dashboard/phase_1.md) / [Summary](wired_ai_dashboard/summary.md) / [Evidence](wired_ai_dashboard/backup_evidences.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 3**</span> | **`wireless_rtc_dashboard`** | Cordless `PORTRAIT`-default (`1072 x 1448`) operation with **`5 min` (`300 s`)** auto-refresh and a top-bar **`[SYNC]`** on-demand refresh button: `gs65` LAN HTTP PNG/hitbox server (`:8765`, `?force=1`), autonomous on-Kindle `Lua 5.1.4` Touch-Ready HTTP client (`Mode 3B`, 1-tap `[SYNC]`/paging anytime), and `MAX77696` `rtc1/wakealarm` `mem` deep-sleep loop (`Mode 3A` with `20 s` power-button wake touch window) ([Phase 1](wireless_rtc_dashboard/phase_1.md) / [Evidence](wireless_rtc_dashboard/backup_evidences.md)). | <span style="color: #88C0D0;">**Approved**</span> |
| <span style="color: #EBCB8B;">**Stage 4**</span> | **`touch_and_desk_dock`** | Parametric `build123d` multi-orientation angled desk dock built via `learn_AI_CAD_design` supporting both `PORTRAIT` (slotted bottom USB/button clearance) and `LAND-R`/`LAND-L` postures, plus optional drill-down repo detail views and dock tilt sensor. | <span style="color: #4C566A;">**Planned**</span> |

---

## <span style="color: #88C0D0;">**4. Tripartite Repository Layout**</span>

Adhering strictly to `RULE-REPO-001`, `RULE-EVID-001`, and `RULE-DIARY-001`:

```text
hack_kindle/
├── readme.md                                       # Master project guide, Mermaid roadmap & status dashboard
├── .gitignore                                      # Ignores .venv/, backups/, downloads/, *.bin & logs
├── backups/                                        # [Gitignored] Full UTF-8 stock PW3 snapshot (668.05 MiB)
│   └── pw3_stock_5.13.7_2026-11-29/                # BACKUP_MANIFEST.json + 1:1 kindle_root/ mirror
├── blueprints/
│   ├── overall.md                                  # Locked v1.2.0 adaptive XL-1 wired + wireless architecture
│   ├── diary.md                                    # Append-only daily engineering journal (RULE-DIARY-001)
│   ├── research/                                   # Stage 0 PW3 audit, mount SOP & capability survey
│   ├── jailbreak_and_toolchain/                    # Stage 1 (Done): phase_1.md, summary.md & evidences
│   ├── wired_ai_dashboard/                         # Stage 2 (Done): phase_1.md, summary.md & evidences
│   ├── wireless_rtc_dashboard/                     # Stage 3 (Approved): phase_1.md + backup_evidences.md
│   └── touch_and_desk_dock/                        # Stage 4 (Planned): build123d multi-posture desk dock
├── hw/
│   ├── common/                                     # PW3 dimensions, cyttsp4_mt range & USB/PMIC profile
│   └── subprojects/                                # Per-stage hardware & enclosure deliverables
└── sw/
    ├── common/                                     # Shared 300 PPI XL-1 Pillow kit & SSH/FBInk helpers
    └── subprojects/                                # Per-stage host collectors, renderers & Kindle scripts
```
