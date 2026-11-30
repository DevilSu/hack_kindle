# hack_kindle

Repurposing a 7th-generation **Amazon Kindle Paperwhite (`PW3` / `DP75SDI` / codename `Musashi`, 2015, serial `G090G1**********`)** paired with **`gs65`** (`Ubuntu 26.04 LTS`) into a dedicated **`projects_with_AI` e-ink workstation dashboard** — displaying live Antigravity token usage (`.gemini-account2` primary), quota reset countdown timers, and active project/stage progress across your workspace, rendered via `FBInk` on the `1072 x 1448` (`300 PPI`) Carta touchscreen. Built **wired-first over USB `g_ether`**, then expanded to **cordless Wi-Fi + `MAX77696` RTC deep sleep**.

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
│   ├── overall.md                                              # Locked v1.0.0 wired-first -> wireless-RTC plan
│   ├── research/                                               # Stage 0 baseline audit & capability survey
│   │   ├── device_audit_and_jailbreak_process.md
│   │   └── post_jailbreak_capabilities_and_examples.md
│   ├── jailbreak_and_toolchain/                                # Stage 1 (Next): phase_1.md + backup_evidences.md
│   ├── wired_ai_dashboard/                                     # Stage 2 (Wired First): g_ether USB push + token/stage renderer
│   ├── wireless_rtc_dashboard/                                 # Stage 3 (Wireless Next): Wi-Fi + MAX77696 rtcwake deep sleep
│   └── touch_and_desk_dock/                                    # Stage 4 (Planned): Touch page/refresh controls + build123d dock
├── hw/                                                         # Hardware specs, USB/power profiles & 3D-printed dock CAD
│   ├── common/                                                 # Shared PW3 envelope & screen/bezel dimensions
│   └── subprojects/
│       ├── jailbreak_and_toolchain/                            # Stage 1 hardware baseline directory
│       └── touch_and_desk_dock/                                # Planned .step/.3mf angled desk dock for PW3
└── sw/                                                         # Host Python dashboard engine & Kindle target scripts
    ├── common/                                                 # Shared 1072x1448 Pillow layout kit & SSH/FBInk push helpers
    └── subprojects/
        ├── jailbreak_and_toolchain/                            # Staging & SSH/FBInk smoke-test verification scripts
        ├── wired_ai_dashboard/                                 # Collectors (.gemini-account2, quota timer, repo stages) + USB push
        ├── wireless_rtc_dashboard/                             # gs65 HTTP PNG endpoint + Kindle rtcwake Wi-Fi pull daemon
        └── touch_and_desk_dock/                                # Kindle /dev/input touch daemon & page switcher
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
    S2["Stage 2: Wired USB Dashboard<br/>g_ether + FBInk Token & Stage Tracker"]:::next -->
    S3["Stage 3: Wireless RTC Dashboard<br/>Wi-Fi + MAX77696 Deep-Sleep Pull Loop"]:::future -->
    S4["Stage 4: Touch Controls & Desk Dock<br/>Raw /dev/input Pager + build123d Stand"]:::future
```

### Stage Breakdown & Status

| Stage | Subproject | Description | Status | Primary Reference |
| :---: | :--- | :--- | :---: | :--- |
| **Stage 0** | **`research` & `backups`** | Host USB audit (`G090G1**********`), `,utf8` remount restoring all `108/140` CJK filenames, full `1:1` stock clone (`202` dirs, `908` files, `700,502,068 B` / `668.05 MiB`, `0` mismatches), live `145 MB` OTA catch, capability study, and locked `overall.md`. | <span style="color: #A3BE8C;">**Completed**</span> | [Plan](blueprints/overall.md) / [Audit](blueprints/research/device_audit_and_jailbreak_process.md) / [Capabilities](blueprints/research/post_jailbreak_capabilities_and_examples.md) |
| **Stage 1** | **`jailbreak_and_toolchain`** | Purged `update.bin.tmp.partial`, executed `WinterBreak v2.1.0` (`KMC v2.6.0`), installed `PEKI` + `MRPI` + `USBNetwork 0.22.N`, locked `otaupd.bck`/`otav3.bck`, and verified wired `g_ether` (`192.168.15.244`) root SSH + `FBInk` `1072 x 1448` render. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/jailbreak_and_toolchain/phase_1.md) / [Summary](blueprints/jailbreak_and_toolchain/summary.md) / [Evidence](blueprints/jailbreak_and_toolchain/backup_evidences.md) |
| **Stage 2** | **`wired_ai_dashboard`** | Wired-first single-cable USB `g_ether` (`192.168.15.244`) dashboard: collect `.gemini-account2` (inode-deduplicated) + optional `.gemini` token metrics, quota reset countdown, and `projects_with_AI/*/readme.md` stages; render `1072 x 1448` grayscale PNGs, push to `fbink` every `30–60 s`, and package as a switchable `KUAL` app (`/mnt/us/extensions/ai_dashboard/`). | <span style="color: #88C0D0;">**Next Up**</span> | — |
| **Stage 3** | **`wireless_rtc_dashboard`** | Detach USB for cordless wall/desk placement: serve dashboard PNGs over LAN HTTP on `gs65`, wake `PW3` via `MAX77696` `rtcwake` every `5–15 min`, pull + draw via `fbink`, and return to deep sleep. | <span style="color: #4C566A;">**Planned**</span> | — |
| **Stage 4** | **`touch_and_desk_dock`** | Stop `lab126_gui`, decode `/dev/input/event*` taps to switch dashboard views (Overview / Per-Project / Quota Detail / Force `GC16` Refresh), and design a `build123d` angled desk dock in `learn_AI_CAD_design`. | <span style="color: #4C566A;">**Planned**</span> | — |

---

## 3. Core Workflow Highlights

1. **Verified Full UTF-8 Stock Backup:** Every directory (`202`) and file (`908`, totaling `700,502,068 B`) from `/media/$USER/Kindle` is mirrored cleanly inside gitignored `backups/pw3_stock_5.13.7_2026-11-29/` with `0` missing files and `0` SHA-256 mismatches across system and CJK book samples.
2. **Pre-Jailbreak OTA Protection & Wired-First Validation:** Removing `update.bin.tmp.partial` and installing `renameotabin` locks `Kindle 5.13.7`. Validating the collector/renderer over wired USB `g_ether` (`Stage 2`) isolates rendering and quota telemetry bugs from Wi-Fi/RTC sleep tuning (`Stage 3`).
3. **Chronological Narrative:** Hardware discoveries, environment hurdles, UTF-8 backup verification, and pivots are recorded immutably in [diary.md](blueprints/diary.md).
