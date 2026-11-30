# <span style="color: #88C0D0;">**Stage 1: Software Jailbreak, OTA Lock & Wired USB Toolchain Setup**</span>

### <span style="color: #81A1C1;">**Filename:** `phase_1.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-29 17:12 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-29 17:12 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.0.0 |
| <span style="color: #EBCB8B;">**Parent Blueprint**</span> | [overall.md](../overall.md) |
| <span style="color: #EBCB8B;">**Evidence Repository**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | Approved 2026-11-29 17:12:00 |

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
  - [<span style="color: #81A1C1;">4.1 Core Stage 1 Scripts & Target Packages</span>](#41-core-stage-1-scripts--target-packages)
  - [<span style="color: #81A1C1;">4.2 End-to-End Execution Lifecycle</span>](#42-end-to-end-execution-lifecycle)
- [<span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>](#5-step-by-step-implementation-roadmap--verification-specifications)
  - [<span style="color: #81A1C1;">Step 1.1: Pre-Jailbreak OTA Purge & WinterBreak Payload Staging</span>](#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging)
  - [<span style="color: #81A1C1;">Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence & KUAL/MRPI Bootstrap</span>](#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap)
  - [<span style="color: #81A1C1;">Step 1.3: Permanent OTA Firmware Lock via renameotabin</span>](#step-13-permanent-ota-firmware-lock-via-renameotabin)
  - [<span style="color: #81A1C1;">Step 1.4: USBNetwork (g_ether) Root SSH & FBInk 1072x1448 Framebuffer Smoke Test</span>](#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test)
- [<span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>](#6-verification--sign-off-checklist)
- [<span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>](#7-risks-trade-offs--mitigation)
- [<span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>](#8-post-execution-retrospective--delta-analysis)

---

## <span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>

### <span style="color: #81A1C1;">**1.1 TL;DR**</span>

* <span style="color: #EBCB8B;">**OTA Purge & Safe Staging:**</span> Removes the live `145,331,546 B` `update.bin.tmp.partial` download from the `PW3` root (safely archived inside gitignored `backups/`) and stages `WinterBreak` (`Mesquito`) plus post-jailbreak binaries (`Hotfix`, `MRPI`, `KUAL`, `renameotabin`, `USBNetwork`, `FBInk`).
* <span style="color: #EBCB8B;">**Zero-Hardware Jailbreak & Firmware Lock:**</span> Executes `WinterBreak` on verified firmware `Kindle 5.13.7 (376300 075)`, persists developer keys across reboots via `Hotfix`, and locks out Amazon automatic updates using `renameotabin`.
* <span style="color: #EBCB8B;">**Wired-First SSH & Display Gate:**</span> Activates `USBNetwork` (`g_ether` RNDIS at `192.168.15.244` <-> host `192.168.15.201`) and proves automated host-to-Kindle root SSH + `FBInk` `1072 x 1448` rendering before Stage 2 dashboard development begins.

### <span style="color: #81A1C1;">**1.2 ELI5 (Explain Like I'm 5)**</span>

> <span style="color: #B48EAD;">**ELI5:**</span> Right now your Kindle Paperwhite is like a locked appliance waiting to install a software update (`update.bin.tmp.partial`) that could shut the door on customization. Since we already made a complete, verified safety clone of every book and system file onto `gs65`, our first job is to throw away that pending update file and slide a tiny local menu (`WinterBreak`) onto the Kindle over USB.
>
> <br>
>
> Once you tap the Store icon and unlock the device, we lock the firmware permanently against unwanted updates (`renameotabin`), turn the USB cable into a private Ethernet network (`USBNetwork` at `192.168.15.244`), and draw a sharp test picture directly onto the `300 PPI` e-ink screen (`FBInk`) from `gs65`—proving the hardware pipeline works cleanly before building the Stage 2 `projects_with_AI` dashboard.

### <span style="color: #81A1C1;">**1.3 Sources**</span>

* [overall.md](../overall.md) — Locked `v1.0.0` wired-first -> wireless-RTC master architecture plan.
* [diary.md](../diary.md) — Chronological engineering log including Day 1 USB/UTF-8 audit and `update.bin.tmp.partial` discovery.
* [device_audit_and_jailbreak_process.md](../research/device_audit_and_jailbreak_process.md) — Verified `PW3` (`5.13.7`) baseline inventory, host `,utf8` mount SOP, and `WinterBreak` / `WatchThis` workflow.
* [post_jailbreak_capabilities_and_examples.md](../research/post_jailbreak_capabilities_and_examples.md) — Unlocked `USBNetwork`, `FBInk`, `lipc-set-prop`, and power/waveform specifications.

---

## <span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>

```text
+------------------------------------------------------------------------------+
|              LAYER 1: HOST STAGING & SAFETY CHECKS (gs65)                    |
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
|        LAYER 3: WIRED USB-ETHERNET & FBINK VERIFICATION GATE (gs65)          |
|  Host gs65 (192.168.15.201/24)  <=== RNDIS/CDC ===>  PW3 (192.168.15.244)    |
|  [sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py]            |
|    - Check root SSH reachability + firmware version (5.13.7)                 |
|    - Probe fbink JSON geometry (1072 x 1448) + render full-flash test card   |
+------------------------------------------------------------------------------+
```

---

## <span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>

### <span style="color: #81A1C1;">**3.1 Environment & Dependencies Table**</span>

| <span style="color: #EBCB8B;">**Component**</span> | <span style="color: #EBCB8B;">**Version / Identifier**</span> | <span style="color: #EBCB8B;">**Source**</span> | <span style="color: #EBCB8B;">**Role in Stage 1**</span> |
| :--- | :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Target Device & FW**</span> | `PW3` (`DP75SDI`, `G090G1**********`) / `Kindle 5.13.7` | Verified local unit | Execution target (`1072 x 1448` Carta, `512 MB` RAM) |
| <span style="color: #EBCB8B;">**Host Workstation**</span> | `gs65` (`Ubuntu 26.04 LTS`, `Python 3.14.4`) | Host environment | USB `,utf8` mount, checksum staging, `g_ether` host IP, SSH/SCP driver |
| <span style="color: #EBCB8B;">**Stock UTF-8 Backup**</span> | `backups/pw3_stock_5.13.7_2026-11-29/` | Completed Stage 0 | Pre-flight safety archive (`202` dirs, `908` files, `700,502,068 B`) |
| <span style="color: #EBCB8B;">**`WinterBreak` (`Mesquito`)**</span> | Latest release compatible with `< 5.18.1` | User download -> `downloads/` | Primary store-cache jailbreak exploit (`WatchThis` kept as fallback) |
| <span style="color: #EBCB8B;">**`Hotfix` + `MRPI` + `KUAL`**</span> | Universal `Update_jailbreak_hotfix` + `KUAL-v2.7` + `MRPI` | Community mod packages | Persistent MKK keys, package installer (`;log mrpi`), and launcher |
| <span style="color: #EBCB8B;">**`renameotabin` + `USBNetwork` + `FBInk`**</span> | Latest `PW3` (`5.13.7` armhf/k5) packages | Community mod packages | OTA binary lock, `g_ether` SSH (`192.168.15.244`), and EPDC framebuffer tool |

### <span style="color: #81A1C1;">**3.2 Architectural Assumptions**</span>

* <span style="color: #EBCB8B;">**Amazon Account Registration State:**</span> `.active_content_sandbox/store` and `zh_CN` release notes indicate previous Amazon registration; if the Store fails to launch `Mesquito` due to deregistration, Stage 1 switches cleanly to the `WatchThis` retail-demo fallback (`5.13.4 – 5.14.2`).
* <span style="color: #EBCB8B;">**Sandbox Mount Boundary:**</span> Automated scripts run without `sudo` (`no new privileges`); host mounts/unmounts of `/dev/sda1` (with `,utf8`) and configuring the host USB `g_ether` static interface (`192.168.15.201/24`) are triggered by DVS in the host shell.
* <span style="color: #EBCB8B;">**Preservation of Hidden Directories:**</span> Copying `WinterBreak` onto the `FAT32` Kindle root MUST copy dotfiles/directories such as `.active_content_sandbox` (`stage_payloads.py` explicitly verifies hidden directories via `os.walk`).
* <span style="color: #EBCB8B;">**`renameotabin` Restore Discipline:**</span> Once `renameotabin` renames the system OTA binaries, never run a Kindle factory reset or manual `.bin` firmware update without first tapping `Restore` inside `KUAL` -> `renameotabin`.

---

## <span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>

### <span style="color: #81A1C1;">**4.1 Core Stage 1 Scripts & Target Packages**</span>

* <span style="color: #EBCB8B;">**`hw/common/pw3_hardware_profile.json`:**</span> Shared JSON machine spec defining `PW3` geometry (`1072 x 1448`, `300 PPI`), default `USBNetwork` endpoints (`192.168.15.244` target, `192.168.15.201` host), `FBInk` binary path (`/mnt/us/extensions/fbink/bin/fbink`), and physical enclosure dimensions (reused later in Stage 2–4).
* <span style="color: #EBCB8B;">**`sw/subprojects/jailbreak_and_toolchain/stage_payloads.py`:**</span> Verifies `BACKUP_MANIFEST.json` parity, deletes `update.bin.tmp.partial` only after confirming its SHA-256 matches the backup copy, copies extracted `WinterBreak` (including hidden dotfiles), `Hotfix`, `MRPI`, `KUAL`, `renameotabin`, `USBNetwork`, and `FBInk` onto the mounted Kindle root, and runs post-copy size/existence assertions.
* <span style="color: #EBCB8B;">**`sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`:**</span> Probes TCP port `22` at `192.168.15.244`, executes read-only SSH identity/firmware/OTA checks, verifies `fbink -V` and `fbink -e` JSON geometry (`1072 x 1448`), and renders a crisp Stage 1 verification card via `fbink -c -f` with zero residual errors.

### <span style="color: #81A1C1;">**4.2 End-to-End Execution Lifecycle**</span>

<span style="color: #EBCB8B;">**Phase A - Host Pre-Flight & Staging (Step 1.1)**</span>

* Confirm `backups/pw3_stock_5.13.7_2026-11-29/BACKUP_MANIFEST.json` reports `0` mismatches, delete `update.bin.tmp.partial` from the mounted Kindle, ensure battery is `>= 80%`, confirm device name has no apostrophes/special characters, and copy extracted `WinterBreak` + `Hotfix` + `MRPI` + `KUAL` + `renameotabin` + `USBNetwork` + `FBInk` payloads to the Kindle root.

<span style="color: #EBCB8B;">**Phase B - On-Device Jailbreak, Hotfix & Package Install (Step 1.2)**</span>

* Turn **Airplane Mode ON**, safely unmount (`sync && sudo umount`), reboot the `PW3`, tap the **Kindle Store** cart icon (tap `Yes` when prompted to exit Airplane Mode, or connect briefly to load the cached local `Mesquito` view), tap **WinterBreak**, wait ~30 seconds for GUI restart, install `Hotfix` via *Settings -> Device Options -> Update Your Kindle*, and trigger `;log mrpi` from the search bar to install `KUAL`, `renameotabin`, `USBNetwork`, and `FBInk`.

<span style="color: #EBCB8B;">**Phase C - Firmware OTA Lock (Step 1.3)**</span>

* Immediately open `KUAL` -> `renameotabin` -> `Rename` to neutralize Amazon's OTA update binaries while keeping firmware locked at `5.13.7`.

<span style="color: #EBCB8B;">**Phase D - USBNetwork SSH & FBInk Smoke Test (Step 1.4)**</span>

* Enable `USBNetwork` (via `KUAL` toggle and `usbnet` SSH key/config), plug into `gs65`, assign `192.168.15.201/24` on the host `usb0` / `enx*` gadget interface, and execute `verify_usb_ssh_fbink.py` to confirm root shell access and crisp `1072 x 1448` `FBInk` output.

---

## <span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>

### <span style="color: #81A1C1;">**Step 1.1: Pre-Jailbreak OTA Purge & WinterBreak Payload Staging**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Author `hw/common/pw3_hardware_profile.json` and `sw/subprojects/jailbreak_and_toolchain/stage_payloads.py`.
   * Download official `WinterBreak`, `Hotfix`, `MRPI`, `KUAL` (coplate/booklet variant), `renameotabin`, `USBNetwork`, and `FBInk` archives into gitignored `downloads/` and extract on `gs65`.
   * Verify `update.bin.tmp.partial` SHA-256 matches `backups/pw3_stock_5.13.7_2026-11-29/BACKUP_MANIFEST.json`, delete `update.bin.tmp.partial` from the mounted Kindle, and stage all extracted payloads (preserving `.active_content_sandbox` hidden files) onto the Kindle root.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/subprojects/jailbreak_and_toolchain/stage_payloads.py` against the mounted `,utf8` Kindle filesystem.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --verify-only`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Mounted Kindle root + extracted payload directories inside `downloads/`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Exit status, absence of `update.bin.tmp.partial` on Kindle root, presence of `.active_content_sandbox` WinterBreak files, `mrpackages/*.bin`, and `extensions/MRInstaller`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert `update.bin.tmp.partial` is absent on the Kindle while still preserved in `backups/`, assert zero missing payload files, and assert `sync` completes before unmount.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging](backup_evidences.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging)

### <span style="color: #81A1C1;">**Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence & KUAL/MRPI Bootstrap**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Unmount Kindle cleanly (`sync && sudo umount`), keep Airplane Mode ON during reboot, open Kindle Store to trigger `Mesquito`, and run `WinterBreak`.
   * Install `Hotfix` via Kindle update settings so jailbreak keys survive reboots, then execute `;log mrpi` in the Kindle search bar to install `KUAL` and staged extensions (`renameotabin`, `USBNetwork`, `FBInk`).

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `PW3` (`5.13.7`) `Mesquito` exploit chain, `Hotfix` installer, and `MRPI` package installer.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: On-device UI interaction + post-install inspection of `KUAL` booklet and `extensions/` logs upon USB reconnection.
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Tapping Kindle Store -> `WinterBreak` -> `Update Your Kindle` (`Hotfix`) -> `;log mrpi`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: GUI restart completion without error banner, `KUAL` visible and launchable in library, and `mrpackages/` drained cleanly into `extensions/`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Verify `KUAL` opens after a cold reboot (confirming `Hotfix` persistence) and lists `USBNetwork`, `renameotabin`, and `FBInk` menus.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap](backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap)

### <span style="color: #81A1C1;">**Step 1.3: Permanent OTA Firmware Lock via renameotabin**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Open `KUAL` -> `renameotabin` and execute the `Rename` action to disable Amazon's automatic OTA update binaries.
   * Document the exact renamed binary state so future factory resets or updates always run `Restore` first.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `KUAL` `renameotabin` extension on `Kindle 5.13.7`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `KUAL` status output + SSH root binary check once `USBNetwork` is up (`ssh root@192.168.15.244`).
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Selecting `Rename` inside `KUAL` -> `renameotabin`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Renamed OTA binary filenames on rootfs and `cat /etc/prettyversion.txt` remaining at `Kindle 5.13.7`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Confirm stock `otabin` binaries are renamed/disabled and `Update Your Kindle` does not inadvertently run OTA upgrades on reconnect.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin](backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin)

### <span style="color: #81A1C1;">**Step 1.4: USBNetwork (g_ether) Root SSH & FBInk 1072x1448 Framebuffer Smoke Test**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Install `gs65` SSH public key into `/mnt/us/usbnet/etc/authorized_keys`, toggle `USBNetwork` ON via `KUAL`, configure `gs65` host RNDIS interface to `192.168.15.201/24`, and author `sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`.
   * Execute non-destructive SSH telemetry probe (`uname -a`, `free -m`, `/etc/prettyversion.txt`, `fbink -e`) and render a full-flash (`-c -f`) Stage 1 smoke-test banner to the `PW3` display.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `USBNetwork` (`g_ether` + `dropbear`) and `FBInk` on `PW3` driven by `verify_usb_ssh_fbink.py` on `gs65`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Target IP `192.168.15.244`, SSH probe commands, and a `1072 x 1448` test banner command.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: RTT ping latency, SSH exit code `0`, `fbink -e` reported width `1072` x height `1448`, `Kindle 5.13.7` string, and `fbink -c -f` return code `0`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert host-to-Kindle passwordless root SSH succeeds over single USB cable, `fbink -e` confirms `1072 x 1448` screen dimensions, and test banner renders cleanly without ghosting.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Pending execution.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test](backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test)

---

## <span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>

| <span style="color: #EBCB8B;">**Step #**</span> | <span style="color: #EBCB8B;">**Subsystem / Task**</span> | <span style="color: #EBCB8B;">**Implementation Scope**</span> | <span style="color: #EBCB8B;">**Primary Verification SUT & Runner**</span> | <span style="color: #EBCB8B;">**Key Pass Criteria**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`Step 1.1`** | OTA Purge & Payload Staging | `pw3_hardware_profile.json`, `stage_payloads.py` | `stage_payloads.py --verify-only` | `update.bin.tmp.partial` gone on Kindle (kept in `backups/`); all payloads + dotfiles staged | Pending · [Evidence](backup_evidences.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging) |
| **`Step 1.2`** | `WinterBreak` + `Hotfix` + `KUAL` | On-device `Mesquito`, `Hotfix`, `;log mrpi` | On-device `KUAL` launch post-reboot | GUI restarts cleanly; `KUAL` persists across reboot and opens extensions | Pending · [Evidence](backup_evidences.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap) |
| **`Step 1.3`** | OTA Firmware Lock | `KUAL` -> `renameotabin` -> `Rename` | Rootfs binary check via SSH | OTA binaries renamed; `/etc/prettyversion.txt` locked at `5.13.7` | Pending · [Evidence](backup_evidences.md#step-13-permanent-ota-firmware-lock-via-renameotabin) |
| **`Step 1.4`** | Wired `g_ether` SSH & `FBInk` | `authorized_keys`, `verify_usb_ssh_fbink.py` | `verify_usb_ssh_fbink.py` | Root SSH over `192.168.15.244`; `fbink -e` reports `1072 x 1448`; clean screen render | Pending · [Evidence](backup_evidences.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test) |

---

## <span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>

| <span style="color: #EBCB8B;">**Risk**</span> | <span style="color: #EBCB8B;">**Severity**</span> | <span style="color: #EBCB8B;">**Mitigation Plan**</span> |
| :--- | :---: | :--- |
| <span style="color: #EBCB8B;">**Kindle Store Loads Normal Page Instead of `Mesquito`**</span> | Medium | Verify device name contains no apostrophes or special characters and verify hidden `.active_content_sandbox` files copied completely (`stage_payloads.py` checks dot-files). |
| <span style="color: #EBCB8B;">**Amazon Account Deregistered / Store Unavailable**</span> | Medium | Keep `WatchThis` (`5.13.4 – 5.14.2` demo-mode exploit) documented in [device_audit_and_jailbreak_process.md](../research/device_audit_and_jailbreak_process.md) as the verified unregistered fallback. |
| <span style="color: #EBCB8B;">**Host NetworkManager Reassigns `g_ether` Interface**</span> | Low | Pin a dedicated `nmcli` connection profile (or `ip addr add 192.168.15.201/24` helper) matched by Kindle RNDIS USB MAC/vendor so `192.168.15.201` never drops on reconnect. |
| <span style="color: #EBCB8B;">**Bricking Update Structure via `renameotabin`**</span> | High | Never perform a factory reset or manual `.bin` update before running `Restore` inside `KUAL` -> `renameotabin`; documented in both Stage 0 and Stage 1 checklists. |

---

## <span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>

### <span style="color: #81A1C1;">**8.1 What Was Missing in Original Plan**</span>

* Pending Phase 1 execution.

### <span style="color: #81A1C1;">**8.2 Extra Additions & Enhancements**</span>

* Pending Phase 1 execution.

### <span style="color: #81A1C1;">**8.3 Impact on Next Steps (`wired_ai_dashboard`)**</span>

* Pending Phase 1 execution.
