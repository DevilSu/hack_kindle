# <span style="color: #88C0D0;">**Kindle PW3 AI Workstation Dashboard Plan**</span>

### <span style="color: #81A1C1;">**Filename:** `overall.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-29 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-29 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.0.0 |
| <span style="color: #EBCB8B;">**Host / Target**</span> | `gs65` (`Ubuntu 26.04 LTS`) -> Kindle Paperwhite 3 (`PW3` / `DP75SDI` / `Musashi` / `Kindle 5.13.7`) |
| <span style="color: #EBCB8B;">**Desired UX**</span> | Dedicated `1072 x 1448` (`300 PPI`) E-Ink Workstation Hub: AI Token Usage + Quota Reset Countdown + `projects_with_AI` Stage Tracker |
| <span style="color: #EBCB8B;">**Reference Template**</span> | [`learn_AI_CAD_design`](https://github.com/DevilSu/learn_AI_CAD_design) |
| <span style="color: #EBCB8B;">**Supporting Research**</span> | [Audit & Jailbreak SOP](research/device_audit_and_jailbreak_process.md) / [Capabilities & Examples](research/post_jailbreak_capabilities_and_examples.md) / [Project Diary](diary.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Stage 1 (`jailbreak_and_toolchain`) Completed — Ready for Stage 2 (`wired_ai_dashboard`)**</span> |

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

* <span style="color: #EBCB8B;">**Host Collection & Rendering on `gs65` (`Python` + `Pillow`):**</span> All Antigravity log parsing, quota reset calculations, Git/stage scanning, typography, progress bars, and `1072 x 1448` (`300 PPI`) 8-bit grayscale dithering run on `gs65` in milliseconds, producing a deterministic monochrome PNG.
* <span style="color: #EBCB8B;">**Target Display Engine (`FBInk` on `/dev/fb0`):**</span> The jailbroken Kindle receives the pre-rendered PNG (via `USBNetwork` `g_ether` push in Stage 2 or LAN HTTP pull in Stage 3) and paints it straight to the `i.MX6` EPDC with explicit `DU`/`GL16` partial waveforms and periodic `GC16` full-flash de-ghosting.
* <span style="color: #EBCB8B;">**Zero Browser & Lockscreen Interference (Dual-Use KUAL App):**</span> Normal Kindle e-book reading stays intact; launching our dedicated `KUAL` launcher extension (`/mnt/us/extensions/ai_dashboard/`) provides 1-tap `Start Wired Dashboard`, `Start Wireless Dashboard`, and `Stop & Return to Reader` actions—suppressing Amazon's `lab126_gui` sleep screensaver and reclaiming `> 200 MB` RAM only while dashboard mode is active.

### <span style="color: #81A1C1;">**1.2 Telemetry Collectors & Subsystem Breakdown**</span>

| <span style="color: #EBCB8B;">**Subsystem / Collector**</span> | <span style="color: #EBCB8B;">**Data Source on `gs65` / `PW3`**</span> | <span style="color: #EBCB8B;">**Role in Workstation Hub**</span> |
| :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**AI Token Collector**</span> | `~/.gemini-account2/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl` (Primary) + `~/.gemini/...` (Secondary) | Aggregates per-model `input_tokens`, `cache_read_tokens`, `output_tokens`, and `created_at` timestamps, deduplicated by `(st_dev, st_ino)` so `antigravity-cli-daemon-2.service` `bwrap` bind mounts never double-count |
| <span style="color: #EBCB8B;">**Quota & Reset Engine**</span> | `agy models` tiers + configurable rolling/fixed reset schedule + `antigravity_state.pbtxt` metadata | Displays remaining window budget bars (`Orchestrator`, `Gemini 4`, `Claude 5.5`) and live `Reset In: HHh MMm` countdown |
| <span style="color: #EBCB8B;">**`projects_with_AI` Tracker**</span> | `../*/readme.md` Stage tables, `../**/blueprints/diary.md` `Day X` entries, and `git log -1` / `git status` | Computes completed vs. total stages, `[#####-----]` progress bars, current milestone name, and last activity age across all active workspace repos |
| <span style="color: #EBCB8B;">**Host & Thread Strip**</span> | `conversation_summaries.db`, `systemctl --user is-active antigravity-telegram.service`, `tailscale0`, host sensors | Shows most recent active chat thread, Telegram bridge health, Tailscale link state, and `gs65` CPU/NVMe status |
| <span style="color: #EBCB8B;">**Kindle Display, KUAL & Touch**</span> | `/mnt/us/extensions/ai_dashboard/` (`KUAL` app), `FBInk` (`gc16`/`gl16`/`du`), `/dev/input/event*` (Stage 4), `sysfs` frontlight, `MAX77696` `rtcwake` (Stage 3) | Provides 1-tap `Start Wired` / `Start Wireless` / `Stop & Return to Reader` launcher controls, draws `1072 x 1448` PNGs with anti-ghosting flashes, handles RTC deep sleep, and decodes tap zones |

---

## <span style="color: #88C0D0;">**2. Wired-First to Wireless-RTC Dataflow**</span>

### <span style="color: #81A1C1;">**2.1 Dual-Transport Architecture Diagram**</span>

```mermaid
flowchart LR
    subgraph HOST ["gs65 Host Collectors & Renderer (Python)"]
        AGY["Antigravity Logs<br/>(.gemini-account2 Primary + inode dedup)"]
        QUOTA["Quota & Reset Engine<br/>(agy models + Window/Reset Clock)"]
        REPOS["projects_with_AI Scanner<br/>(readme.md Stages, diary.md & git status)"]
        AGY --> RENDER["1072 x 1448 Pillow Renderer<br/>(Grayscale E-Ink PNG)"]
        QUOTA --> RENDER
        REPOS --> RENDER
    end

    RENDER -->|"Stage 2 (Wired First): USB g_ether 192.168.15.244"| FB["Kindle PW3 FBInk<br/>(DU/GL16 + Periodic GC16 Flash)"]
    RENDER -.->|"Stage 3 (Wireless Next): LAN HTTP + rtcwake"| FB
    TOUCH["Stage 4 Touch Input<br/>(/dev/input/event* Page Switcher)"] -.->|"SSH / HTTP Trigger"| RENDER
```

### <span style="color: #81A1C1;">**2.2 Stage 2 Wired vs. Stage 3 Wireless-RTC Comparison & Power Physics**</span>

Building <span style="color: #EBCB8B;">**wired USB (`g_ether`) first**</span> in Stage 2 isolates collector parsing, typography, and `FBInk` de-ghosting from Wi-Fi sleep timing; <span style="color: #EBCB8B;">**wireless RTC (`rtcwake`)**</span> in Stage 3 then converts the exact same renderer output into an untethered multi-week desk/wall display:

| <span style="color: #EBCB8B;">**Dimension**</span> | <span style="color: #EBCB8B;">**Stage 2: Wired USB (`wired_ai_dashboard`)**</span> | <span style="color: #EBCB8B;">**Stage 3: Wireless RTC (`wireless_rtc_dashboard`)**</span> |
| :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Transport Link**</span> | Single Micro-USB `g_ether` RNDIS (`PW3` `192.168.15.244` <-> `gs65` `192.168.15.201`) | `2.4 GHz` `802.11n` Wi-Fi burst pulling PNG over `gs65` LAN HTTP server |
| <span style="color: #EBCB8B;">**Refresh Cadence**</span> | `30–60 s` live updates (host-driven `scp` / `ssh fbink`) | `5–15 min` scheduled pulls via `MAX77696` `rtcwake` |
| <span style="color: #EBCB8B;">**Power Budget**</span> | Continuous `5 V` USB host power (unlimited runtime, `0` Wi-Fi draw) | `1350–1420 mAh` internal Li-ion battery (`0 mW` static e-ink hold) |
| <span style="color: #EBCB8B;">**Ghosting Mitigation**</span> | Full `GC16` flash every `15` frames (`~10 min`) | Full `GC16` flash every `6–12` wake cycles |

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
    S2["Stage 2: Wired USB Dashboard<br/>g_ether + FBInk Token & Stage Tracker"]:::next -->
    S3["Stage 3: Wireless RTC Dashboard<br/>Wi-Fi + MAX77696 Deep-Sleep Pull Loop"]:::future -->
    S4["Stage 4: Touch Controls & Desk Dock<br/>Raw /dev/input Pager + build123d Stand"]:::future
```

### <span style="color: #81A1C1;">**3.2 Subproject Scope Breakdown**</span>

| <span style="color: #EBCB8B;">**Stage**</span> | <span style="color: #EBCB8B;">**Subproject**</span> | <span style="color: #EBCB8B;">**Goal & Engineering Focus**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :---: |
| <span style="color: #EBCB8B;">**Stage 0**</span> | **`research` & `backups`** | Baseline `PW3` (`5.13.7`) audit, `,utf8` remount restoring `108/140` CJK filenames, verified `1:1` stock mirror (`202` dirs, `908` files, `668.05 MiB`, `0` SHA-256 mismatches), live `145 MB` OTA catch, and capability study ([Audit](research/device_audit_and_jailbreak_process.md) / [Capabilities](research/post_jailbreak_capabilities_and_examples.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 1**</span> | **`jailbreak_and_toolchain`** | Purged `update.bin.tmp.partial`, ran `WinterBreak v2.1.0` (`KMC v2.6.0`), installed `PEKI` + `MRPI` + `USBNetwork 0.22.N`, locked `otaupd.bck`/`otav3.bck`, and verified `Kindle-Direct` `g_ether` (`192.168.15.244`) root SSH + `FBInk` `1072 x 1448` smoke render ([Phase 1](jailbreak_and_toolchain/phase_1.md) / [Summary](jailbreak_and_toolchain/summary.md) / [Evidence](jailbreak_and_toolchain/backup_evidences.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 2**</span> | **`wired_ai_dashboard`** | Wired-first dashboard over single-cable USB `g_ether`: `.gemini-account2` (inode-deduplicated) token collector, configurable quota reset countdown, `projects_with_AI/*/readme.md` stage parser, `Pillow` `1072 x 1448` grayscale renderer, `30–60 s` `fbink` push loop, and `KUAL` launcher app (`/mnt/us/extensions/ai_dashboard/`) with `Start Wired Dashboard` / `Stop & Return to Reader`. | <span style="color: #88C0D0;">**Next Up**</span> |
| <span style="color: #EBCB8B;">**Stage 3**</span> | **`wireless_rtc_dashboard`** | Unplug USB for cordless wall/desk operation: lightweight `gs65` LAN HTTP PNG server + `PW3` `MAX77696` `rtcwake` burst script (`5–15 min` cadence, Wi-Fi auto-off, battery SoC telemetry & empirical discharge log) wired into the `Start Wireless Dashboard` `KUAL` entry. | <span style="color: #4C566A;">**Planned**</span> |
| <span style="color: #EBCB8B;">**Stage 4**</span> | **`touch_and_desk_dock`** | Stop `lab126_gui`, read `/dev/input/event*` taps for multi-page views (Overview / Per-Project / Quota Detail / Force `GC16` Refresh), and pair with a parametric `build123d` angled desk dock built via `learn_AI_CAD_design`. | <span style="color: #4C566A;">**Planned**</span> |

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
│   ├── overall.md                                  # Locked v1.0.0 wired-first -> wireless-RTC architecture plan
│   ├── diary.md                                    # Append-only daily engineering journal (RULE-DIARY-001)
│   ├── research/                                   # Stage 0 PW3 audit, mount SOP & capability survey
│   ├── jailbreak_and_toolchain/                    # Stage 1: phase_1.md + backup_evidences.md
│   ├── wired_ai_dashboard/                         # Stage 2 (Planned): USB g_ether dashboard specs
│   ├── wireless_rtc_dashboard/                     # Stage 3 (Planned): Wi-Fi + rtcwake deep-sleep specs
│   └── touch_and_desk_dock/                        # Stage 4 (Planned): Touch evdev UI + build123d dock specs
├── hw/
│   ├── common/                                     # PW3 dimensions, bezel cutouts & USB/PMIC profiles
│   └── subprojects/                                # Per-stage hardware & enclosure deliverables
└── sw/
    ├── common/                                     # Shared 1072x1448 Pillow UI kit & SSH/FBInk helpers
    └── subprojects/                                # Per-stage host collectors, renderers & Kindle scripts
```
