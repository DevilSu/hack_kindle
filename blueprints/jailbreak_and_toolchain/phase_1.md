# Stage 1: Software Jailbreak, OTA Lock and Wired USB Toolchain Setup

### **Filename:** `phase_1.md`

| **Field** | **Details** |
| :--- | :--- |
| **Author** | hack_kindle |
| **Created** | 2026-11-29 17:12 PST |
| **Modified** | 2026-11-29 19:24 PST |
| **Version** | v1.0.0 |
| **Parent Blueprint** | [overall.md](../overall.md) |
| **Evidence Repository** | [backup_evidences.md](backup_evidences.md) |
| **Status** | **Completed 2026-11-29 19:24:09** |

---

## Table of Contents
- [**1. Overview, ELI5 and Sources**](#1-overview-eli5-and-sources)
  - [1.1 TL;DR](#11-tldr)
  - [1.2 ELI5 (Explain Like I'm 5)](#12-eli5-explain-like-im-5)
  - [1.3 Sources](#13-sources)
- [**2. High-Level Architecture and Flowchart**](#2-high-level-architecture-and-flowchart)
- [**3. Assumptions and Prerequisites**](#3-assumptions-and-prerequisites)
  - [3.1 Environment and Dependencies Table](#31-environment-and-dependencies-table)
  - [3.2 Architectural Assumptions](#32-architectural-assumptions)
- [**4. Detailed Flow and Component Breakdown**](#4-detailed-flow-and-component-breakdown)
  - [4.1 Core Stage 1 Scripts and Target Packages](#41-core-stage-1-scripts-and-target-packages)
  - [4.2 End-to-End Execution Lifecycle](#42-end-to-end-execution-lifecycle)
- [**5. Step-by-Step Implementation Roadmap and Verification Specifications**](#5-step-by-step-implementation-roadmap-and-verification-specifications)
  - [Step 1.1: Pre-Jailbreak OTA Purge and WinterBreak Payload Staging](#step-11-pre-jailbreak-ota-purge-and-winterbreak-payload-staging)
  - [Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence and KUAL/MRPI Bootstrap](#step-12-on-device-winterbreak-execution-hotfix-persistence-and-kualmrpi-bootstrap)
  - [Step 1.3: Permanent OTA Firmware Lock via renameotabin](#step-13-permanent-ota-firmware-lock-via-renameotabin)
  - [Step 1.4: USBNetwork (g_ether) Root SSH and FBInk 1072x1448 Framebuffer Smoke Test](#step-14-usbnetwork-g_ether-root-ssh-and-fbink-1072x1448-framebuffer-smoke-test)
- [**6. Verification and Sign-Off Checklist**](#6-verification-and-sign-off-checklist)
- [**7. Risks, Trade-offs and Mitigation**](#7-risks-trade-offs-and-mitigation)
- [**8. Post-Execution Retrospective and Delta Analysis**](#8-post-execution-retrospective-and-delta-analysis)

---

## 1. Overview, ELI5 and Sources

### 1.1 TL;DR

* **OTA Purge & Safe Staging:** Removes the live `145,331,546 B` `update.bin.tmp.partial` download from the `PW3` root (safely archived inside gitignored `backups/`) and stages `WinterBreak` (`Mesquito`) plus post-jailbreak binaries (`Hotfix`, `MRPI`, `KUAL`, `renameotabin`, `USBNetwork`, `FBInk`).
* **Zero-Hardware Jailbreak & Firmware Lock:** Executes `WinterBreak` on verified firmware `Kindle 5.13.7 (376300 075)`, persists developer keys across reboots via `Hotfix`, and locks out Amazon automatic updates using `renameotabin`.
* **Wired-First SSH & Display Gate:** Activates `USBNetwork` (`g_ether` RNDIS at `192.168.15.244` <-> host `192.168.15.201`) and proves automated host-to-Kindle root SSH + `FBInk` `1072 x 1448` rendering before Stage 2 dashboard development begins.

### 1.2 ELI5 (Explain Like I'm 5)

> **ELI5:** Right now your Kindle Paperwhite is like a locked appliance waiting to install a software update (`update.bin.tmp.partial`) that could shut the door on customization. Since we already made a complete, verified safety clone of every book and system file onto `host`, our first job is to throw away that pending update file and slide a tiny local menu (`WinterBreak`) onto the Kindle over USB.
>
> <br>
>
> Once you tap the Store icon and unlock the device, we lock the firmware permanently against unwanted updates (`renameotabin`), turn the USB cable into a private Ethernet network (`USBNetwork` at `192.168.15.244`), and draw a sharp test picture directly onto the `300 PPI` e-ink screen (`FBInk`) from `host`—proving the hardware pipeline works cleanly before building the Stage 2 `projects_with_AI` dashboard.

### 1.3 Sources

* [overall.md](../overall.md) — Locked `v1.0.0` wired-first -> wireless-RTC master architecture plan.
* [diary.md](../diary.md) — Chronological engineering log including Day 1 USB/UTF-8 audit and `update.bin.tmp.partial` discovery.
* [device_audit_and_jailbreak_process.md](../research/device_audit_and_jailbreak_process.md) — Verified `PW3` (`5.13.7`) baseline inventory, host `,utf8` mount SOP, and `WinterBreak` / `WatchThis` workflow.
* [post_jailbreak_capabilities_and_examples.md](../research/post_jailbreak_capabilities_and_examples.md) — Unlocked `USBNetwork`, `FBInk`, `lipc-set-prop`, and power/waveform specifications.

---

## 2. High-Level Architecture and Flowchart

```text
+------------------------------------------------------------------------------+
|              LAYER 1: HOST STAGING & SAFETY CHECKS (host)                    |
|  [hw/common/pw3_hardware_profile.json]   (1072x1448, 300 PPI, 192.168.15.244)|
|  [sw/subprojects/jailbreak_and_toolchain/stage_payloads.py]                  |
|    - Assert backup manifest intact (202 dirs / 908 files / 0 mismatches)     |
|    - Purge update.bin.tmp.partial (145.3 MB) from mounted Kindle root        |
|    - Copy WinterBreak + Hotfix + mrpackages/ + extensions/ (preserve .dirs)  |
+--------------------------------------+---------------------------------------+
                                       |  sync && sudo umount (Safe Eject)
                                       v
+------------------------------------------------------------------------------+
|           LAYER 2: ON-DEVICE JAILBREAK & OTA LOCK (PW3 5.13.7)               |
|  [Airplane Mode ON -> Reboot] -> [Kindle Store -> Mesquito -> WinterBreak]   |
|       |                                                                      |
|       +--> [Update Your Kindle -> Hotfix]  (Persist MKK developer keys)      |
|       +--> [Search ";log mrpi"]            (Install KUAL, USBNetwork, FBInk) |
|       +--> [KUAL -> renameotabin -> Rename] (Lock 5.13.7 against Amazon OTA) |
+--------------------------------------+---------------------------------------+
                                       |  USB Mode -> USBNetwork (g_ether)
                                       v
+------------------------------------------------------------------------------+
|        LAYER 3: WIRED USB-ETHERNET & FBINK VERIFICATION GATE (host)          |
|  Host host (192.168.15.201/24)  <=== RNDIS/CDC ===>  PW3 (192.168.15.244)    |
|  [sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py]            |
|    - Check root SSH reachability + firmware version (5.13.7)                 |
|    - Probe fbink JSON geometry (1072 x 1448) + render full-flash test card   |
+------------------------------------------------------------------------------+
```

---

## 3. Assumptions and Prerequisites

### 3.1 Environment and Dependencies Table

| **Component** | **Version / Identifier** | **Source** | **Role in Stage 1** |
| :--- | :--- | :--- | :--- |
| **Target Device & FW** | `PW3` (`DP75SDI`, `<REDACTED_SERIAL>`) / `Kindle 5.13.7` | Verified local unit | Execution target (`1072 x 1448` Carta, `512 MB` RAM) |
| **Host Workstation** | `host` (`Ubuntu 26.04 LTS`, `Python 3.14.4`) | Host environment | USB `,utf8` mount, checksum staging, `g_ether` host IP, SSH/SCP driver |
| **Stock UTF-8 Backup** | `backups/pw3_stock_5.13.7_2026-11-29/` | Completed Stage 0 | Pre-flight safety archive (`202` dirs, `908` files, `700,502,068 B`) |
| **`WinterBreak` (`Mesquito`)** | Latest release compatible with `< 5.18.1` | User download -> `downloads/` | Primary store-cache jailbreak exploit (`WatchThis` kept as fallback) |
| **`Hotfix` + `MRPI` + `KUAL`** | Universal `Update_jailbreak_hotfix` + `KUAL-v2.7` + `MRPI` | Community mod packages | Persistent MKK keys, package installer (`;log mrpi`), and launcher |
| **`renameotabin` + `USBNetwork` + `FBInk`** | Latest `PW3` (`5.13.7` armhf/k5) packages | Community mod packages | OTA binary lock, `g_ether` SSH (`192.168.15.244`), and EPDC framebuffer tool |

### 3.2 Architectural Assumptions

* **Amazon Account Registration State:** `.active_content_sandbox/store` and `zh_CN` release notes indicate previous Amazon registration; if the Store fails to launch `Mesquito` due to deregistration, Stage 1 switches cleanly to the `WatchThis` retail-demo fallback (`5.13.4 – 5.14.2`).
* **Sandbox Mount Boundary:** Automated scripts run without `sudo` (`no new privileges`); host mounts/unmounts of `/dev/sda1` (with `,utf8`) and configuring the host USB `g_ether` static interface (`192.168.15.201/24`) are triggered by DVS in the host shell.
* **Preservation of Hidden Directories:** Copying `WinterBreak` onto the `FAT32` Kindle root MUST copy dotfiles/directories such as `.active_content_sandbox` (`stage_payloads.py` explicitly verifies hidden directories via `os.walk`).
* **`renameotabin` Restore Discipline:** Once `renameotabin` renames the system OTA binaries, never run a Kindle factory reset or manual `.bin` firmware update without first tapping `Restore` inside `KUAL` -> `renameotabin`.

---

## 4. Detailed Flow and Component Breakdown

### 4.1 Core Stage 1 Scripts and Target Packages

* **`hw/common/pw3_hardware_profile.json`:** Shared JSON machine spec defining `PW3` geometry (`1072 x 1448`, `300 PPI`), default `USBNetwork` endpoints (`192.168.15.244` target, `192.168.15.201` host), `FBInk` binary path (`/mnt/us/extensions/fbink/bin/fbink`), and physical enclosure dimensions (reused later in Stage 2–4).
* **`sw/subprojects/jailbreak_and_toolchain/stage_payloads.py`:** Verifies `BACKUP_MANIFEST.json` parity, deletes `update.bin.tmp.partial` only after confirming its SHA-256 matches the backup copy, copies extracted `WinterBreak` (including hidden dotfiles), `Hotfix`, `MRPI`, `KUAL`, `renameotabin`, `USBNetwork`, and `FBInk` onto the mounted Kindle root, and runs post-copy size/existence assertions.
* **`sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`:** Probes TCP port `22` at `192.168.15.244`, executes read-only SSH identity/firmware/OTA checks, verifies `fbink -V` and `fbink -e` JSON geometry (`1072 x 1448`), and renders a crisp Stage 1 verification card via `fbink -c -f` with zero residual errors.

### 4.2 End-to-End Execution Lifecycle

**Phase A - Host Pre-Flight & Staging (Step 1.1)**

* Confirm `backups/pw3_stock_5.13.7_2026-11-29/BACKUP_MANIFEST.json` reports `0` mismatches, delete `update.bin.tmp.partial` from the mounted Kindle, ensure battery is `>= 80%`, confirm device name has no apostrophes/special characters, and copy extracted `WinterBreak` + `Hotfix` + `MRPI` + `KUAL` + `renameotabin` + `USBNetwork` + `FBInk` payloads to the Kindle root.

**Phase B - On-Device Jailbreak, Hotfix & Package Install (Step 1.2)**

* Turn **Airplane Mode ON**, safely unmount (`sync && sudo umount`), reboot the `PW3`, tap the **Kindle Store** cart icon (tap `Yes` when prompted to exit Airplane Mode, or connect briefly to load the cached local `Mesquito` view), tap **WinterBreak**, wait ~30 seconds for GUI restart, install `Hotfix` via *Settings -> Device Options -> Update Your Kindle*, and trigger `;log mrpi` from the search bar to install `KUAL`, `renameotabin`, `USBNetwork`, and `FBInk`.

**Phase C - Firmware OTA Lock (Step 1.3)**

* Immediately open `KUAL` -> `renameotabin` -> `Rename` to neutralize Amazon's OTA update binaries while keeping firmware locked at `5.13.7`.

**Phase D - USBNetwork SSH & FBInk Smoke Test (Step 1.4)**

* Enable `USBNetwork` (via `KUAL` toggle and `usbnet` SSH key/config), plug into `host`, assign `192.168.15.201/24` on the host `usb0` / `enx*` gadget interface, and execute `verify_usb_ssh_fbink.py` to confirm root shell access and crisp `1072 x 1448` `FBInk` output.

---

## 5. Step-by-Step Implementation Roadmap and Verification Specifications

### Step 1.1: Pre-Jailbreak OTA Purge and WinterBreak Payload Staging

1. **Implementation Scope**:
   * Author `hw/common/pw3_hardware_profile.json` and `sw/subprojects/jailbreak_and_toolchain/stage_payloads.py`.
   * Download official `WinterBreak`, `Hotfix`, `MRPI`, `KUAL` (coplate/booklet variant), `renameotabin`, `USBNetwork`, and `FBInk` archives into gitignored `downloads/` and extract on `host`.
   * Verify `update.bin.tmp.partial` SHA-256 matches `backups/pw3_stock_5.13.7_2026-11-29/BACKUP_MANIFEST.json`, delete `update.bin.tmp.partial` from the mounted Kindle, and stage all extracted payloads (preserving `.active_content_sandbox` hidden files) onto the Kindle root.

2. **Verification Specification**:
   * **SUT (System Under Test)**: `sw/subprojects/jailbreak_and_toolchain/stage_payloads.py` against the mounted `,utf8` Kindle filesystem.
   * **Testbench & Runner**: `python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --verify-only`
   * **Input Stimulus**: Mounted Kindle root + extracted payload directories inside `downloads/`.
   * **Monitored Outputs**: Exit status, absence of `update.bin.tmp.partial` on Kindle root, presence of `.active_content_sandbox` WinterBreak files, `mrpackages/*.bin`, and `extensions/MRInstaller`.
   * **Test Scenarios**: Assert `update.bin.tmp.partial` is absent on the Kindle while still preserved in `backups/`, assert zero missing payload files, and assert `sync` completes before unmount.

3. **Execution Results & Evolution**:
   * **Verdict**: **PASSED 2026-11-29 18:12:17**
   * **Key Metrics**: Purged `update.bin.tmp.partial` (`145,331,546 B`, verified against `backups/`); cleared stale `amazon.cn`/`amazon.com` `LocalStorage`; staged `WinterBreak v2.1.0` (`17` files incl. `.active_content_sandbox`), `PEKI v1.0` (`KUAL.sh` + `KUAL.jar`), `MRPI 1.7.N-r19303`, `Update_usbnet_0.22.N_install_pw2_and_up.bin` (`15,207,559 B`, SHA-256 verified archive), `renameotabin`, and `armel` `fbink` (`1,111,728 B`); `2.517 GiB` (`2,703,056,896 B`) free on device.
   * **Changes Made to Pass**: Upstream audit showed `WinterBreak v2.1.0` (`hdnext` `jb.sh`) automatically installs Hotfix, renames OTA binaries, installs `libkh/bin/fbink`, and executes `destroy_otas()` (`rm -rf /mnt/us/*.bin`), while `FBInk-v1.25.0.tar.xz` is source-only; therefore staged `PEKI` (`KUAL.sh`/`KUAL.jar` in `documents/`) + `Update_usbnet_0.22.N_install_pw2_and_up.bin` strictly inside `mrpackages/`, extracted precompiled `armel` `fbink` (`1,111,728 B`) from `kindle-usbnet-0.22.N-r19297.tar.xz`, and cleared stale `2021` Store `LocalStorage` entries before copying `WinterBreak`.
   * **Evidence Anchor**: [backup_evidences.md#step-11-pre-jailbreak-ota-purge-and-winterbreak-payload-staging](backup_evidences.md#step-11-pre-jailbreak-ota-purge-and-winterbreak-payload-staging)

### Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence and KUAL/MRPI Bootstrap

1. **Implementation Scope**:
   * Unmount Kindle cleanly (`sync && sudo umount`), keep Airplane Mode ON during reboot, open Kindle Store to trigger `Mesquito`, and run `WinterBreak`.
   * Install `Hotfix` via Kindle update settings so jailbreak keys survive reboots, then execute `;log mrpi` in the Kindle search bar to install `KUAL` and staged extensions (`renameotabin`, `USBNetwork`, `FBInk`).

2. **Verification Specification**:
   * **SUT (System Under Test)**: `PW3` (`5.13.7`) `Mesquito` exploit chain, `Hotfix` installer, and `MRPI` package installer.
   * **Testbench & Runner**: On-device UI interaction + post-install inspection of `KUAL` booklet and `extensions/` logs upon USB reconnection.
   * **Input Stimulus**: Tapping Kindle Store -> `WinterBreak` -> `Update Your Kindle` (`Hotfix`) -> `;log mrpi`.
   * **Monitored Outputs**: GUI restart completion without error banner, `KUAL` visible and launchable in library, and `mrpackages/` drained cleanly into `extensions/`.
   * **Test Scenarios**: Verify `KUAL` opens after a cold reboot (confirming `Hotfix` persistence) and lists `USBNetwork`, `renameotabin`, and `FBInk` menus.

3. **Execution Results & Evolution**:
   * **Verdict**: **PASSED 2026-11-29 19:24:09**
   * **Key Metrics**: `WinterBreak v2.1.0` (`jb.sh` / `KMC v2.6.0`) wrote `/mnt/us/documents/JAILBROKEN.txt`; `;log mrpi` installed `USBNetwork 0.22.N` (`mrpackages_leftover_bins: []`, `mrinstaller.log` ended `Success! :)`); `KUAL` (`PEKI`) operational.
   * **Changes Made to Pass**: Added `sudo eject /dev/sda` after `umount` so `volumd` exits USB Drive Mode cleanly before tapping `WinterBreak`; tapped top-right `X` to exit `Mesquito` after `WinterBreak` rebooted and confirmed `JAILBROKEN` in library before running `;log mrpi`.
   * **Evidence Anchor**: [backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence-and-kualmrpi-bootstrap](backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence-and-kualmrpi-bootstrap)

### Step 1.3: Permanent OTA Firmware Lock via renameotabin

1. **Implementation Scope**:
   * Open `KUAL` -> `renameotabin` and execute the `Rename` action to disable Amazon's automatic OTA update binaries.
   * Document the exact renamed binary state so future factory resets or updates always run `Restore` first.

2. **Verification Specification**:
   * **SUT (System Under Test)**: `KUAL` `renameotabin` extension on `Kindle 5.13.7`.
   * **Testbench & Runner**: `KUAL` status output + SSH root binary check once `USBNetwork` is up (`ssh root@192.168.15.244`).
   * **Input Stimulus**: Selecting `Rename` inside `KUAL` -> `renameotabin`.
   * **Monitored Outputs**: Renamed OTA binary filenames on rootfs and `cat /etc/prettyversion.txt` remaining at `Kindle 5.13.7`.
   * **Test Scenarios**: Confirm stock `otabin` binaries are renamed/disabled and `Update Your Kindle` does not inadvertently run OTA upgrades on reconnect.

3. **Execution Results & Evolution**:
   * **Verdict**: **PASSED 2026-11-29 19:24:09**
   * **Key Metrics**: `otaupd=NO otaupd.bck=YES otav3=NO otav3.bck=YES` (`5,340 B` + `84,564 B` locked `.bck` binaries); `/etc/prettyversion.txt` = `Kindle 5.13.7 (~~otaVersion~~)`.
   * **Changes Made to Pass**: `WinterBreak`'s `10_ota_rename.sh` performed the exact `.bck` binary rename automatically during jailbreak; `extensions/renameotabin/` remains installed in `KUAL` for safe `Restore` before any future reset.
   * **Evidence Anchor**: [backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin](backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin)

### Step 1.4: USBNetwork (g_ether) Root SSH and FBInk 1072x1448 Framebuffer Smoke Test

1. **Implementation Scope**:
   * Install `host` SSH public key into `/mnt/us/usbnet/etc/authorized_keys`, toggle `USBNetwork` ON via `KUAL`, configure Linux host RNDIS interface to `192.168.15.201/24`, and author `sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`.
   * Execute non-destructive SSH telemetry probe (`uname -a`, `free -m`, `/etc/prettyversion.txt`, `fbink -e`) and render a full-flash (`-c -f`) Stage 1 smoke-test banner to the `PW3` display.

2. **Verification Specification**:
   * **SUT (System Under Test)**: `USBNetwork` (`g_ether` + `dropbear`) and `FBInk` on `PW3` driven by `verify_usb_ssh_fbink.py` on `host`.
   * **Testbench & Runner**: `python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`
   * **Input Stimulus**: Target IP `192.168.15.244`, SSH probe commands, and a `1072 x 1448` test banner command.
   * **Monitored Outputs**: RTT ping latency, SSH exit code `0`, `fbink -e` reported width `1072` x height `1448`, `Kindle 5.13.7` string, and `fbink -c -f` return code `0`.
   * **Test Scenarios**: Assert host-to-Kindle passwordless root SSH succeeds over single USB cable, `fbink -e` confirms `1072 x 1448` screen dimensions, and test banner renders cleanly without ghosting.

3. **Execution Results & Evolution**:
   * **Verdict**: **PASSED 2026-11-29 19:24:09**
   * **Key Metrics**: `Kindle-Direct` (`192.168.15.201/24` <-> `192.168.15.244`) `0%` loss, `0.272–0.434 ms` avg RTT; `BatchMode=yes` Ed25519 SSH (`ssh_key_newly_installed: false` on re-run); `fbink -e` `1072 x 1448` @ `300 DPI` (`Muscat` on `Wario`, `mxc_epdc_fb`); `59,997 B` PNG card rendered via `/mnt/us/usbnet/bin/fbink -c -f`.
   * **Changes Made to Pass**: Added `-F /dev/null` to OpenSSH args (bypassing sandbox namespace ownership warnings on `/etc/ssh/ssh_config.d/*`), switched `probe_fbink` to parse `fbink -e` semicolon `KEY=VALUE;` pairs cleanly, fixed BusyBox `power_supply` loop exit code (`; true`), and handled `max77696-battery/voltage_now` millivolt (`4200 mV` = `4.20V`) scaling after visual PNG inspection.
   * **Evidence Anchor**: [backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh-and-fbink-1072x1448-framebuffer-smoke-test](backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh-and-fbink-1072x1448-framebuffer-smoke-test)

---

## 6. Verification and Sign-Off Checklist

| **Step #** | **Subsystem / Task** | **Implementation Scope** | **Primary Verification SUT & Runner** | **Key Pass Criteria** | **Status** |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`Step 1.1`** | OTA Purge & Payload Staging | `pw3_hardware_profile.json`, `stage_payloads.py` | `stage_payloads.py --verify-only` | `update.bin.tmp.partial` gone on Kindle (kept in `backups/`); all payloads + dotfiles staged | **2026-11-29 18:12:17** · [Evidence](backup_evidences.md#step-11-pre-jailbreak-ota-purge-and-winterbreak-payload-staging) |
| **`Step 1.2`** | `WinterBreak` + `Hotfix` + `KUAL` | On-device `Mesquito`, `Hotfix`, `;log mrpi` | `verify_usb_ssh_fbink.py --no-render` (`JAILBROKEN.txt`, `mrinstaller.log`) | GUI restarts cleanly; `KUAL` & `KMC v2.6.0` persist; `mrpackages/` drained | **2026-11-29 19:24:09** · [Evidence](backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence-and-kualmrpi-bootstrap) |
| **`Step 1.3`** | OTA Firmware Lock | `jb.sh` OTA rename + `renameotabin` staged | Rootfs binary check via SSH | `otaupd.bck` & `otav3.bck` present; `/etc/prettyversion.txt` locked at `5.13.7` | **2026-11-29 19:24:09** · [Evidence](backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin) |
| **`Step 1.4`** | Wired `g_ether` SSH & `FBInk` | `Kindle-Direct`, `authorized_keys`, `verify_usb_ssh_fbink.py` | `verify_usb_ssh_fbink.py` | Root SSH over `192.168.15.244`; `fbink -e` reports `1072 x 1448`; clean PNG render | **2026-11-29 19:24:09** · [Evidence](backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh-and-fbink-1072x1448-framebuffer-smoke-test) |

---

## 7. Risks, Trade-offs and Mitigation

| **Risk** | **Severity** | **Mitigation Plan** |
| :--- | :---: | :--- |
| **Kindle Store Loads Normal Page Instead of `Mesquito`** | Medium | Verify device name contains no apostrophes or special characters and verify hidden `.active_content_sandbox` files copied completely (`stage_payloads.py` checks dot-files). |
| **Amazon Account Deregistered / Store Unavailable** | Medium | Keep `WatchThis` (`5.13.4 – 5.14.2` demo-mode exploit) documented in [device_audit_and_jailbreak_process.md](../research/device_audit_and_jailbreak_process.md) as the verified unregistered fallback. |
| **Host NetworkManager Reassigns `g_ether` Interface** | Low | Pin a dedicated `nmcli` connection profile (or `ip addr add 192.168.15.201/24` helper) matched by Kindle RNDIS USB MAC/vendor so `192.168.15.201` never drops on reconnect. |
| **Bricking Update Structure via `renameotabin`** | High | Never perform a factory reset or manual `.bin` update before running `Restore` inside `KUAL` -> `renameotabin`; documented in both Stage 0 and Stage 1 checklists. |

---

## 8. Post-Execution Retrospective and Delta Analysis

### 8.1 What Was Missing in Original Plan

* **SCSI Eject Signal on USBMS Exit:** `sync && sudo umount` alone left the Kindle `volumd` daemon displaying USB Drive Mode; adding `sudo eject /dev/sda` triggered an immediate switch back to the Home Screen.
* **`WinterBreak v2.1.0` (`jb.sh`) Auto-Bundle & `fbink -e` Syntax:** `WinterBreak v2.1.0` automatically installs Hotfix/OTA-rename/`libkh/bin/fbink` while removing root `*.bin` files via `destroy_otas()`, and `fbink -e` emits semicolon-separated shell `KEY=VALUE;` pairs (not JSON).
* **Sandbox OpenSSH & Millivolt Battery Scaling:** OpenSSH inside a user-namespace sandbox rejects `/etc/ssh/ssh_config.d/*` without `-F /dev/null`, and legacy kernel `3.0.35` reports `max77696-battery/voltage_now` in millivolts (`4200 mV` = `4.20V`).

### 8.2 Extra Additions and Enhancements

* **Persistent `Kindle-Direct` Host Profile:** Configured NetworkManager profile `Kindle-Direct` on `enp0s20f0u4i1` (`192.168.15.201/24`, `ipv4.never-default yes`) so Wi-Fi routing on `host` stays untouched.
* **Zero-Prompt SSH Key Bootstrap & 16-Level Ramp Card:** Added automated `SSH_ASKPASS_REQUIRE=force` pubkey installation into `/mnt/us/usbnet/etc/authorized_keys` and rendered a 16-level grayscale ramp calibration card visually verified at `1072 x 1448`.

### 8.3 Impact on Next Steps (`wired_ai_dashboard`)

* Stage 2 (`wired_ai_dashboard`) can immediately stream `1072 x 1448` `Pillow` `DejaVuSansMono` dashboard PNGs over passwordless `BatchMode=yes` SSH (`-F /dev/null`) into `/mnt/us/usbnet/bin/fbink -c -f` at `~0.4 ms` USB RTT with zero further Kindle setup.
* Added [summary.md](summary.md) capturing exact Stage 1 endpoints, binary paths (`Muscat` on `Wario`), and operational rules.
