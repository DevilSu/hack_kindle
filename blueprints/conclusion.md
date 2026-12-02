# Project Conclusion (ASD-STE100)

| Field | Details |
| :--- | :--- |
| **Project** | `hack_kindle` |
| **Standard** | ASD-STE100 (Simplified Technical English) |
| **Date** | `2026-12-01` |
| **Status** | **Completed (`4/4` Stages Verified)** |

---

## 1. Project Result

This project converts an Amazon Kindle Paperwhite 3 (`PW3`, firmware `5.13.7`) into an e-ink dashboard for `host`. The Kindle still opens standard e-books whenever the user exits the dashboard.

---

## 2. Completed Stages

| Stage | Subproject | Result | Reference |
| :---: | :--- | :--- | :--- |
| **Stage 0** | `research` | Copied all `908` stock files (`668.05 MiB`) with UTF-8 names and `0` checksum errors. | [Audit](research/device_audit_and_jailbreak_process.md) |
| **Stage 1** | `jailbreak_and_toolchain` | Installed `WinterBreak`, `Hotfix`, `KUAL`, `USBNetwork`, `FBInk`, and the OTA update lock. | [Summary](jailbreak_and_toolchain/summary.md) |
| **Stage 2** | `wired_ai_dashboard` | Built the `300 PPI` `XL-1` renderer, host collectors, and USB touch daemon. | [Summary](wired_ai_dashboard/summary.md) |
| **Stage 3** | `wireless_rtc_dashboard` | Built the `:8766` HTTP server, the `Lua` Wi-Fi touch client, and the `RTC` sleep loop. | [Summary](wireless_rtc_dashboard/summary.md) |

---

## 3. System Operation

- **Host Rendering:** The Linux host collects AI token usage, quota timers, Git states, and system vitals. `host` renders `1072 x 1448` or `1448 x 1072` PNG images with `Pillow`.
- **Screen Legibility:** All text uses font sizes from `24 px` to `78 px` on the `300 PPI` panel. Every touch button has a height of `46 px` to `54 px`.
- **Zero Frontlight Glow:** Dashboard scripts write `0` to `brightness` and `4` to `bl_power` on `max77696-bl`. This action cuts all current to the screen LEDs.
- **Wired Mode:** Over USB `g_ether`, `push_daemon.py` updates the screen every `45 s` and reads touch events through SSH.
- **Cordless Touch Mode (`Mode 3B`):** On `2.4 GHz` Wi-Fi, `wireless_client.lua` starts in `PORTRAIT` and pulls updates every `5 min`. The user can tap `SYNC`, turn pages, rotate the layout, or tap `RDR` at any time.
- **Cordless Sleep Mode (`Mode 3A`):** `rtc_pull_loop.sh` sets `rtc1/wakealarm` for `5 min` deep sleep between Wi-Fi pulls. A press of the power button opens a `20 s` touch window for `SYNC` or `RDR`.

---

## 4. Verified Hardware Measurements

| Parameter | Measured Value |
| :--- | :--- |
| **Display Resolution** | `1072 x 1448` (`PORTRAIT`) / `1448 x 1072` (`LAND-R`, `LAND-L`) at `300 PPI` |
| **Minimum Font Size** | `24 px` (`5.8 pt` physical height) |
| **Host HTTP Latency (`:8766`)** | `0.86 ms` (warm cache), `34.32 ms` (new page), `133.72 ms` (`SYNC` live collect) |
| **Wired Frame Draw Time** | `0.17 s` to `0.30 s` (`FBInk` over USB `g_ether`) |
| **Wireless Frame Draw Time** | `~0.38 s` per frame (`curl` over `2.4 GHz` Wi-Fi + `FBInk`) |
| **Reader UI Resume Time** | `0.16 s` (`SIGCONT` on `cvm`, `awesome`, and `pillowd`) |
| **Unplugged Current (`Mode 3B`)** | `-39 mA` to `-97 mA` at `4.14 V` to `4.15 V` (`98%` charge) |
| **Backlight Power State** | `actual_brightness = 0`, `bl_power = 4` (`0 mA` LED current) |

---

## 5. Related Documents

- **Step-by-Step Setup Guide:** [reproduction_guide.md](reproduction_guide.md)
- **System Architecture Plan:** [overall.md](overall.md)
- **Engineering Diary:** [diary.md](diary.md)
