# hack_kindle

Repurposing a 7th-generation **Amazon Kindle Paperwhite (`PW3` / `DP75SDI` / codename `Musashi`, 2015, serial `<REDACTED_SERIAL>`)** paired with **`host`** (`Ubuntu 26.04 LTS`) into a zero-glow **adaptive `XL-1` (`1072 x 1448` `PORTRAIT` & `1448 x 1072` `LAND-R`/`LAND-L`, `24–78 px` @ `300 PPI`) `projects_with_AI` e-ink workstation dashboard** — displaying live Antigravity token usage (`.gemini*` primary), rolling `5 h` + `24 h` quota counters, paginated project stage tracking, a tap-only `3`-card live carousel, and `/dev/input/event1` touchscreen controls (`[RDR]`, `[SYNC]`, `<> PORT`, `< PREV`/`NEXT >`, `< 1/3 >`) rendered via `FBInk` over both **wired USB `g_ether`** and **cordless `2.4 GHz` Wi-Fi + `MAX77696` RTC deep sleep**.

> **Quick Links:** **[Step-by-Step Setup Guide](blueprints/reproduction_guide.md)** · **[Project Conclusion (ASD-STE100)](blueprints/conclusion.md)** · **[Master Architecture](blueprints/overall.md)** · **[Engineering Diary](blueprints/diary.md)**

---

## 1. Repository Structure

The repository follows the standardized tripartite **Subproject-Driven Architecture** (`RULE-REPO-001`), separating architectural blueprints, hardware profiles/renders, and host/target software into mirrored subprojects (plus a gitignored full UTF-8 stock backup):

```text
hack_kindle/
├── readme.md                                                   # Master guide, Mermaid roadmap & status dashboard
├── .gitignore                                                  # Ignores .venv/, backups/, downloads/, *.bin & logs
├── backups/                                                    # [Gitignored] Full UTF-8 stock PW3 snapshot (668.05 MiB)
│   └── pw3_stock_5.13.7_2026-11-29/
│       ├── BACKUP_MANIFEST.json                                # File/byte counts & SHA-256 verification manifest
│       └── kindle_root/                                        # Exact 1:1 mirror of /media/$USER/Kindle (5.13.7)
├── blueprints/                                                 # Architectural blueprints, guides & immutable diary
│   ├── conclusion.md                                           # Concise final project summary in ASD-STE100
│   ├── reproduction_guide.md                                   # Clean step-by-step setup & operation guide
│   ├── overall.md                                              # Locked v1.3.0 adaptive XL-1 wired + wireless plan
│   ├── diary.md                                                # Append-only daily engineering journal (RULE-DIARY-001)
│   ├── research/                                               # Stage 0 baseline audit & capability survey
│   │   ├── device_audit_and_jailbreak_process.md
│   │   └── post_jailbreak_capabilities_and_examples.md
│   ├── jailbreak_and_toolchain/                                # Stage 1 (Done): phase_1.md, summary.md & evidences
│   ├── wired_ai_dashboard/                                     # Stage 2 (Done): phase_1.md, summary.md & evidences
│   └── wireless_rtc_dashboard/                                 # Stage 3 (Done): phase_1.md, summary.md & evidences
├── hw/                                                         # Hardware specs, USB/PMIC profile & verified renders
│   ├── common/                                                 # Shared PW3 envelope, cyttsp4_mt range & MAX77696 profile
│   └── subprojects/
│       ├── jailbreak_and_toolchain/                            # Stage 1 1072x1448 smoke card
│       ├── wired_ai_dashboard/                                 # Stage 2 verified portrait/landscape e-ink captures
│       └── wireless_rtc_dashboard/                             # Stage 3 verified [SYNC] portrait/landscape renders
└── sw/                                                         # Host Python dashboard engine & Kindle target scripts
    ├── common/                                                 # Shared 300 PPI XL-1 Pillow kit & SSH/FBInk push helpers
    └── subprojects/
        ├── jailbreak_and_toolchain/                            # Staging & SSH/FBInk smoke-test verification scripts
        ├── wired_ai_dashboard/                                 # Collectors, XL-1 renderer, KUAL app & evdev touch daemon
        └── wireless_rtc_dashboard/                             # host HTTP PNG/hitbox server + PW3 Lua/RTC cordless suite
```

---

## 2. Multi-Stage Project Roadmap

```mermaid
graph LR
    classDef done fill:#4C566A,stroke:#A3BE8C,stroke-width:2px,color:#ECEFF4;

    S0["Stage 0: Audit, Backup & Research<br/>UTF-8 Clone (668 MiB) & Capability Map"]:::done -->
    S1["Stage 1: Jailbreak & Core Toolchain<br/>WinterBreak, OTA Lock, g_ether SSH & FBInk"]:::done -->
    S2["Stage 2: Wired USB Dashboard<br/>XL-1 Cockpit + evdev Touch Pager"]:::done -->
    S3["Stage 3: Wireless 5m Portrait Hub<br/>Lua Touch Client + MAX77696 RTC"]:::done
```

### Stage Breakdown & Status

| Stage | Subproject | Description | Status | Primary Reference |
| :---: | :--- | :--- | :---: | :--- |
| **Stage 0** | **`research` & `backups`** | Host USB audit (`<REDACTED_SERIAL>`), `,utf8` remount restoring all `108/140` CJK filenames, full `1:1` stock clone (`202` dirs, `908` files, `700,502,068 B` / `668.05 MiB`, `0` mismatches), live `145 MB` OTA catch, capability study, and locked `overall.md`. | <span style="color: #A3BE8C;">**Completed**</span> | [Plan](blueprints/overall.md) / [Audit](blueprints/research/device_audit_and_jailbreak_process.md) / [Capabilities](blueprints/research/post_jailbreak_capabilities_and_examples.md) |
| **Stage 1** | **`jailbreak_and_toolchain`** | Purged `update.bin.tmp.partial`, executed `WinterBreak v2.1.0` (`KMC v2.6.0`), installed `PEKI` + `MRPI` + `USBNetwork 0.22.N`, locked `otaupd.bck`/`otav3.bck`, and verified wired `g_ether` (`192.168.15.244`) root SSH + `FBInk` `1072 x 1448` render. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/jailbreak_and_toolchain/phase_1.md) / [Summary](blueprints/jailbreak_and_toolchain/summary.md) / [Evidence](blueprints/jailbreak_and_toolchain/backup_evidences.md) |
| **Stage 2** | **`wired_ai_dashboard`** | Hardware-verified **`XL-1` `300 PPI` Swiss Cockpit** (`1448 x 1072` `LAND-R`/`LAND-L` & `1072 x 1448` `PORTRAIT`, `24–78 px` type, `bl_power=4` true-zero LED cut) over USB `g_ether`: `.gemini*` inode-dedup collectors, `45 s` live refresh, `2`-card/page `PG 1/4` tracker, tap-only `3`-card carousel, `0.17–0.23 s` `evtest --grab` touch controls, and crash-safe `KUAL` launcher. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/wired_ai_dashboard/phase_1.md) / [Summary](blueprints/wired_ai_dashboard/summary.md) / [Evidence](blueprints/wired_ai_dashboard/backup_evidences.md) |
| **Stage 3** | **`wireless_rtc_dashboard`** | Cordless **`PORTRAIT`-default** (`1072 x 1448`) operation with **`5 min` (`300 s`)** auto-refresh and a top-bar **`[SYNC]`** on-demand refresh button: `host` LAN HTTP PNG/hitbox server (`:8766`, `?force=1`), autonomous on-Kindle `Lua 5.1.4` Touch-Ready client (`Mode 3B`), and `MAX77696` `rtc1/wakealarm` deep-sleep loop (`Mode 3A` with `20 s` power-button wake touch window). | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/wireless_rtc_dashboard/phase_1.md) / [Summary](blueprints/wireless_rtc_dashboard/summary.md) / [Evidence](blueprints/wireless_rtc_dashboard/backup_evidences.md) |

---

## 3. Core Workflow Highlights

1. **Direct Reproduction Guide & ASD-STE100 Conclusion:** Readers looking to build this setup from scratch should follow [reproduction_guide.md](blueprints/reproduction_guide.md); final hardware metrics and system behavior are summarized in ASD-STE100 in [conclusion.md](blueprints/conclusion.md).
2. **Verified Full UTF-8 Stock Backup & Permanent OTA Lock:** Every directory (`202`) and file (`908`, `668.05 MiB`) from `/media/$USER/Kindle` is mirrored cleanly inside gitignored `backups/pw3_stock_5.13.7_2026-11-29/` (`0` SHA-256 mismatches), while `renameotabin` locks `Kindle 5.13.7`.
3. **Chronological Narrative:** All real-world hardware discoveries, bugs, reroutes, and over-the-air fixes are preserved immutably in [diary.md](blueprints/diary.md).
