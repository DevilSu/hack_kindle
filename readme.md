# hack_kindle

Repurposing a 7th-generation **Amazon Kindle Paperwhite (`PW3` / `DP75SDI` / codename `Musashi`, 2015, serial `G090G1**********`)** paired with **`gs65`** (`Ubuntu 26.04 LTS`) into an **adaptive `XL-1` (`1448 x 1072` `LAND-R`/`LAND-L` & `1072 x 1448` `PORTRAIT`, `24–78 px` @ `300 PPI`) `projects_with_AI` e-ink workstation dashboard** — displaying live Antigravity token usage (`.gemini-account2` primary), rolling `5 h` + `24 h` quota counters, paginated project stage tracking (`PG 1/4`), a tap-only `3`-card live carousel, and `/dev/input/event1` touchscreen controls rendered via `FBInk`. Built **wired-first over USB `g_ether`**, then expanded to **cordless Wi-Fi + `MAX77696` RTC deep sleep**.

---

## 1. Repository Structure

The repository follows the standardized tripartite **Subproject-Driven Architecture** (`RULE-REPO-001`), separating architectural blueprints, hardware/enclosure specs, and host/target software into mirrored subprojects (plus a gitignored full UTF-8 stock backup):

```text
hack_kindle/
├── readme.md                                                   # Master guide, Mermaid roadmap & status dashboard
├── .gitignore                                                  # Ignores .venv/, backups/, downloads/, *.bin & logs
├── backups/                                                    # [Gitignored] Full UTF-8 stock PW3 snapshot (668.05 MiB)
│   └── pw3_stock_5.13.7_2026-11-29/
│       ├── BACKUP_MANIFEST.json                                # File/byte counts & SHA-256 verification manifest
│       └── kindle_root/                                        # Exact 1:1 mirror of /media/$USER/Kindle (5.13.7)
├── blueprints/                                                 # Architectural blueprints, research & immutable diary
│   ├── diary.md                                                # Append-only daily engineering journal (RULE-DIARY-001)
│   ├── overall.md                                              # Locked v1.2.0 adaptive XL-1 wired + wireless plan
│   ├── research/                                               # Stage 0 baseline audit & capability survey
│   │   ├── device_audit_and_jailbreak_process.md
│   │   └── post_jailbreak_capabilities_and_examples.md
│   ├── jailbreak_and_toolchain/                                # Stage 1 (Done): phase_1.md, summary.md & evidences
│   ├── wired_ai_dashboard/                                     # Stage 2 (Done): phase_1.md, summary.md & evidences
│   ├── wireless_rtc_dashboard/                                 # Stage 3 (Approved): 5m PORTRAIT Lua + RTC specs
│   └── touch_and_desk_dock/                                    # Stage 4 (Planned): build123d multi-posture desk dock
├── hw/                                                         # Hardware specs, USB/power profiles & 3D-printed dock CAD
│   ├── common/                                                 # Shared PW3 envelope, cyttsp4_mt range & USB/PMIC profile
│   └── subprojects/
│       ├── jailbreak_and_toolchain/                            # Stage 1 hardware baseline & 1072x1448 smoke card
│       ├── wired_ai_dashboard/                                 # Stage 2 verified portrait/landscape e-ink captures
│       └── touch_and_desk_dock/                                # Planned .step/.3mf angled desk dock for PW3
└── sw/                                                         # Host Python dashboard engine & Kindle target scripts
    ├── common/                                                 # Shared 300 PPI XL-1 Pillow kit & SSH/FBInk push helpers
    └── subprojects/
        ├── jailbreak_and_toolchain/                            # Staging & SSH/FBInk smoke-test verification scripts
        ├── wired_ai_dashboard/                                 # Collectors, XL-1 renderer, KUAL app & evdev touch daemon
        ├── wireless_rtc_dashboard/                             # gs65 HTTP PNG/hitbox server + PW3 Lua/RTC cordless clients
        └── touch_and_desk_dock/                                # Multi-posture build123d dock & detail view helpers
```

---

## 2. Multi-Stage Project Roadmap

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

### Stage Breakdown & Status

| Stage | Subproject | Description | Status | Primary Reference |
| :---: | :--- | :--- | :---: | :--- |
| **Stage 0** | **`research` & `backups`** | Host USB audit (`G090G1**********`), `,utf8` remount restoring all `108/140` CJK filenames, full `1:1` stock clone (`202` dirs, `908` files, `700,502,068 B` / `668.05 MiB`, `0` mismatches), live `145 MB` OTA catch, capability study, and locked `overall.md`. | <span style="color: #A3BE8C;">**Completed**</span> | [Plan](blueprints/overall.md) / [Audit](blueprints/research/device_audit_and_jailbreak_process.md) / [Capabilities](blueprints/research/post_jailbreak_capabilities_and_examples.md) |
| **Stage 1** | **`jailbreak_and_toolchain`** | Purged `update.bin.tmp.partial`, executed `WinterBreak v2.1.0` (`KMC v2.6.0`), installed `PEKI` + `MRPI` + `USBNetwork 0.22.N`, locked `otaupd.bck`/`otav3.bck`, and verified wired `g_ether` (`192.168.15.244`) root SSH + `FBInk` `1072 x 1448` render. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/jailbreak_and_toolchain/phase_1.md) / [Summary](blueprints/jailbreak_and_toolchain/summary.md) / [Evidence](blueprints/jailbreak_and_toolchain/backup_evidences.md) |
| **Stage 2** | **`wired_ai_dashboard`** | Hardware-verified **`XL-1` `300 PPI` Swiss Cockpit** (`1448 x 1072` `LAND-R`/`LAND-L` & `1072 x 1448` `PORTRAIT`, `24–78 px` type, `bl_power=4` true-zero LED cut) over USB `g_ether`: `.gemini-account2` inode-dedup collectors, `45 s` live refresh, `2`-card/page `PG 1/4` tracker, tap-only `3`-card carousel, `0.17–0.23 s` `evtest --grab` touch controls, and crash-safe `KUAL` launcher. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/wired_ai_dashboard/phase_1.md) / [Summary](blueprints/wired_ai_dashboard/summary.md) / [Evidence](blueprints/wired_ai_dashboard/backup_evidences.md) |
| **Stage 3** | **`wireless_rtc_dashboard`** | Cordless **`PORTRAIT`-default** (`1072 x 1448`) operation with **`5 min` (`300 s`)** auto-refresh and a top-bar **`[SYNC]`** on-demand refresh button: `gs65` LAN HTTP PNG/hitbox server (`:8765`, `?force=1`), autonomous on-Kindle `Lua 5.1.4` Touch-Ready client (`Mode 3B`), and `MAX77696` `rtc1/wakealarm` deep-sleep loop (`Mode 3A` with `20 s` power-button wake touch window). | <span style="color: #88C0D0;">**Approved**</span> | [Phase 1](blueprints/wireless_rtc_dashboard/phase_1.md) / [Evidence](blueprints/wireless_rtc_dashboard/backup_evidences.md) |
| **Stage 4** | **`touch_and_desk_dock`** | Parametric `build123d` multi-posture angled desk dock built via `learn_AI_CAD_design` supporting both `PORTRAIT` (bottom power/USB clearance) and `LAND-R`/`LAND-L` modes, plus optional drill-down repo views. | <span style="color: #4C566A;">**Planned**</span> | — |

---

## 3. Core Workflow Highlights

1. **Verified Full UTF-8 Stock Backup:** Every directory (`202`) and file (`908`, totaling `700,502,068 B`) from `/media/$USER/Kindle` is mirrored cleanly inside gitignored `backups/pw3_stock_5.13.7_2026-11-29/` with `0` missing files and `0` SHA-256 mismatches across system and CJK book samples.
2. **Pre-Jailbreak OTA Protection & Wired-First Validation:** Removing `update.bin.tmp.partial` and installing `renameotabin` locks `Kindle 5.13.7`. Validating the collector/renderer over wired USB `g_ether` (`Stage 2`) isolates rendering and quota telemetry bugs from Wi-Fi/RTC sleep tuning (`Stage 3`).
3. **Chronological Narrative:** Hardware discoveries, environment hurdles, UTF-8 backup verification, and pivots are recorded immutably in [diary.md](blueprints/diary.md).
