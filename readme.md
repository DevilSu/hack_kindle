# hack_kindle

Turn an old **Kindle Paperwhite 3 (`PW3`)** into a clean, wireless e-ink dashboard for your Linux computer.

The screen shows your AI token usage, quota reset timer, Git project progress, and system health. The LED frontlight stays completely off (`0 mA`), and one tap on **`RDR`** returns the Kindle to normal e-book reading.

---

## Start Here

| Document | Purpose |
| :--- | :--- |
| **[Setup Guide](./blueprints/reproduction_guide.md)** | Follow the step-by-step instructions to jailbreak the Kindle and run the dashboard. |
| **[Project Conclusion](./blueprints/conclusion.md)** | Read the short ASD-STE100 summary and measured hardware results. |
| **[System Architecture](./blueprints/overall.md)** | See how the Linux computer renders pages and sends them to the Kindle. |
| **[Engineering Diary](./blueprints/diary.md)** | Read the daily build log, hardware bugs, and fixes. |

---

## Preview

| Cordless Portrait Mode (`1072 x 1448`) | Landscape Mode (`1448 x 1072`) |
| :---: | :---: |
| ![Portrait Dashboard](./hw/subprojects/wireless_rtc_dashboard/portrait_sync_verified.png) | ![Landscape Dashboard](./hw/subprojects/wired_ai_dashboard/xl1_land_r_verified.png) |

---

## How It Works

- **Computer Renders the Screen:** Your Linux host collects local data and draws sharp `300 PPI` PNG images with Python and `Pillow`.
- **Large, Readable Text:** Every label uses a `24 px` to `78 px` font so you can read the `6-inch` screen across your desk.
- **Cordless Wi-Fi Mode:** The Kindle pulls a fresh `PORTRAIT` image over `2.4 GHz` Wi-Fi every `5 min`.
- **Working Touch Buttons:** Tap **`SYNC`** for a live refresh or **`<> PORT`** to rotate. Tap **`< PREV`**, **`NEXT >`**, or **`RDR`** to turn pages or read books.
- **Deep-Sleep Battery Mode:** An optional `RTC` alarm mode puts the Kindle to sleep between `5 min` updates. Press the power button to open a `20 s` touch window.
- **Wired USB Mode:** You can also connect one Micro-USB cable for `45 s` automatic updates.

---

## Project Roadmap

```mermaid
graph LR
    classDef done fill:#4C566A,stroke:#A3BE8C,stroke-width:2px,color:#ECEFF4;

    S0["Stage 0: Backup and Audit"]:::done -->
    S1["Stage 1: Jailbreak and SSH"]:::done -->
    S2["Stage 2: Wired Dashboard"]:::done -->
    S3["Stage 3: Wireless and Sleep"]:::done
```

### Completed Stages

| Stage | Subproject | Description | Status | Docs |
| :---: | :--- | :--- | :---: | :--- |
| **Stage 0** | `research` | Audited the Kindle hardware, backed up `908` stock files, and removed a queued update. | Completed | [Audit](./blueprints/research/device_audit_and_jailbreak_process.md) · [Capabilities](./blueprints/research/post_jailbreak_capabilities_and_examples.md) |
| **Stage 1** | `jailbreak_and_toolchain` | Installed `WinterBreak`, `Hotfix`, `KUAL`, `USBNetwork`, and `FBInk`, and locked firmware `5.13.7`. | Completed | [Plan](./blueprints/jailbreak_and_toolchain/phase_1.md) · [Summary](./blueprints/jailbreak_and_toolchain/summary.md) · [Evidence](./blueprints/jailbreak_and_toolchain/backup_evidences.md) |
| **Stage 2** | `wired_ai_dashboard` | Built the host data collectors, `300 PPI` renderer, touch hitboxes, and USB daemon. | Completed | [Plan](./blueprints/wired_ai_dashboard/phase_1.md) · [Summary](./blueprints/wired_ai_dashboard/summary.md) · [Evidence](./blueprints/wired_ai_dashboard/backup_evidences.md) |
| **Stage 3** | `wireless_rtc_dashboard` | Built the `:8766` HTTP server, the `SYNC` button, the `Lua` Wi-Fi client, and `RTC` sleep. | Completed | [Plan](./blueprints/wireless_rtc_dashboard/phase_1.md) · [Summary](./blueprints/wireless_rtc_dashboard/summary.md) · [Evidence](./blueprints/wireless_rtc_dashboard/backup_evidences.md) |

---

## Repository Structure

```text
hack_kindle/
├── readme.md                          # Project overview and quick links
├── blueprints/                        # Setup guide, architecture plans, and build logs
│   ├── reproduction_guide.md          # Step-by-step setup and usage instructions
│   ├── conclusion.md                  # Final project summary (ASD-STE100)
│   ├── overall.md                     # System architecture plan
│   ├── diary.md                       # Chronological engineering journal
│   ├── research/                      # Stage 0 hardware audit and capability notes
│   ├── jailbreak_and_toolchain/       # Stage 1 plan, summary, and test logs
│   ├── wired_ai_dashboard/            # Stage 2 plan, summary, and test logs
│   └── wireless_rtc_dashboard/        # Stage 3 plan, summary, and test logs
├── hw/                                # Hardware profile and verified screen renders
│   ├── common/pw3_hardware_profile.json
│   └── subprojects/                   # Sample PNG renders for Stages 1 to 3
└── sw/                                # Python host software and Kindle scripts
    ├── common/                        # Shared Pillow drawing kit and SSH helper
    └── subprojects/
        ├── jailbreak_and_toolchain/   # Payload staging and SSH smoke test
        ├── wired_ai_dashboard/        # Collectors, renderer, KUAL app, and USB daemon
        └── wireless_rtc_dashboard/    # LAN HTTP server and wireless test runner
```
