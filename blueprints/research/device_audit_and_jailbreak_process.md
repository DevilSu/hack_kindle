# <span style="color: #88C0D0;">**Kindle Paperwhite 3 Baseline Audit & Software Jailbreak Process**</span>

### <span style="color: #81A1C1;">**Filename:** `device_audit_and_jailbreak_process.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| **Author** | hack_kindle |
| **Created** | 2026-11-29 PST |
| **Host Machine** | `host` (`Ubuntu` Linux workstation) |
| **Target Hardware** | Amazon Kindle Paperwhite 3 (7th Gen, 2015, `PW3` / `DP75SDI` / `Musashi`) |
| **Verified Serial / FW** | `<REDACTED_SERIAL>` / `Kindle 5.13.7 (376300 075)` |
| **Status** | **Stage 0 Empirical Baseline Completed (Read-Only Inspection)** |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Verified Hardware & SoC Profile**</span>](#1-verified-hardware--soc-profile)
- [<span style="color: #88C0D0;">**2. Host USB Detection & Sandboxed Mount Procedure**</span>](#2-host-usb-detection--sandboxed-mount-procedure)
- [<span style="color: #88C0D0;">**3. Baseline Filesystem & OTA Risk Audit**</span>](#3-baseline-filesystem--ota-risk-audit)
- [<span style="color: #88C0D0;">**4. Jailbreak Selection & End-to-End Execution Process**</span>](#4-jailbreak-selection--end-to-end-execution-process)
- [<span style="color: #88C0D0;">**5. Cross-References**</span>](#5-cross-references)

---

## <span style="color: #88C0D0;">**1. Verified Hardware & SoC Profile**</span>

Connecting the Kindle to `host` on `2026-11-29` and inspecting USB/udev attributes confirmed the exact platform identity (`<REDACTED_SERIAL>` serial prefix = 7th-generation **Kindle Paperwhite 3**, Wi-Fi, `4 GB` eMMC):

| Subsystem | Observed / Platform Specification | Notes for Modding & Dashboard Use |
| :--- | :--- | :--- |
| **Model & Codename** | Kindle Paperwhite 3 (7th Gen, 2015, `DP75SDI`, `Musashi`) | Serial `<REDACTED_SERIAL>` (`udevadm` `ID_SERIAL_SHORT`) |
| **USB Descriptor** | `1949:0004` (`Lab126, Inc. Amazon Kindle 3/4/Paperwhite`) | Exposes `usb-storage` (`g_mass_storage`) in stock mode |
| **SoC & Architecture** | NXP / Freescale `i.MX6 SoloLite` (`ARMv7l` Cortex-A9 `1 GHz` + hardware EPDC) | Hardware E Ink Pixel Display Controller drives fast partial updates |
| **System Memory** | `512 MB` LPDDR2 RAM | Double the `PW2` (`256 MB`), ample for `FBInk` + daemons |
| **Flash Storage** | `4 GB` eMMC (`3.1 GB` visible `FAT32` user partition `/dev/sda1`) | `2.4 GB` free currently (`22%` used) |
| **Display Panel** | `6-inch` E Ink Carta, `1072 x 1448` px (`300 PPI`), 16-level grayscale | Ideal aspect ratio (`~1:1.35`) for dense server & home dashboards |
| **Touch & Illumination** | Capacitive multi-touch + 4-LED frontlight | Frontlight controllable via `sysfs` (can go down to `0` off) |
| **PMIC & RTC** | Maxim `MAX77696` PMIC + battery (`1350–1420 mAh`, e.g., `MC-354775-05`) | Supports `rtcwake` deep sleep + USB charging |
| **Base OS & Firmware** | Embedded Linux (`3.0.35-lab126` lineage) / **`Kindle 5.13.7 (376300 075)`** | Frozen officially at `5.16.2.1.1`; `5.13.7` is cleanly jailbreakable |

---

## <span style="color: #88C0D0;">**2. Host USB Detection & Sandboxed Mount Procedure**</span>

### <span style="color: #81A1C1;">2.1 Observed USB & Block Device State on `host`</span>

```text
lsusb:
  Bus 001 Device 004: ID 1949:0004 Lab126, Inc. Amazon Kindle 3/4/Paperwhite

lsblk:
  sda          3G                                             Internal St Kindle
  └─sda1       3G vfat     Kindle

udevadm info --query=property --name=/dev/sda:
  ID_VENDOR_ID=1949  ID_MODEL_ID=0004  ID_SERIAL_SHORT=<REDACTED_SERIAL>

udisksctl info -b /dev/sda1:
  IdType: vfat (FAT32) | IdLabel: Kindle | IdUUID: 386D-51DA | Size: 3269451776 B
```

### <span style="color: #81A1C1;">2.2 Why `udisksctl` Stalled & Standard Mount SOP</span>

1. **Root Cause of `udisksctl` Hang:** `loginctl list-sessions` on `host` showed local `seat0` sitting on `gdm-greeter-2` (no active physical desktop login), while the agent execution environment sets `no_new_privs` (blocking `sudo` and interactive Polkit authentication). As a result, `udisksctl mount -b /dev/sda1` stalled waiting on a Polkit prompt.
2. **Host-to-Agent Mount Propagation:** `/proc/self/mountinfo` confirms `/` is mounted with `master:1` propagation, so mounts executed in the host shell appear immediately inside the agent environment.
3. **Repeatable Mount & Safe Eject Commands (Run on Linux host):** Including `,utf8` is mandatory on Linux `vfat` to preserve UTF-16LE CJK filenames (`108/140` entries in `documents/` otherwise collapse to `'?'` under default `iocharset=iso8859-1`).

```bash
# Mount with current user ownership (UID/GID) and UTF-8 long filenames
sudo mkdir -p /media/$USER/Kindle && sudo mount -o uid=$(id -u),gid=$(id -g),utf8 /dev/sda1 /media/$USER/Kindle

# Always flush FAT32 metadata and cleanly unmount before unplugging the USB cable
sync && sudo umount /media/$USER/Kindle
```

---

## <span style="color: #88C0D0;">**3. Baseline Filesystem & OTA Risk Audit**</span>

All inspections on `2026-11-29` were strictly **read-only**. Zero files were modified on `/media/$USER/Kindle`.

### <span style="color: #81A1C1;">3.1 Storage & Directory Snapshot</span>

* **`df -h /media/$USER/Kindle`:** `3.1G` size, `675M` used (`22%`), `2.4G` available.
* **Firmware File (`/media/$USER/Kindle/system/version.txt`):** `Kindle 5.13.7 (376300 075)`.
* **Account & Store Cache:**
  * `.active_content_sandbox/` contains `adviewer`, `browser`, `csapp`, `odac`, `payment`, `prime`, and `store` (timestamps `2017–2019`).
  * `system/release_notes/3763000075-ATVPDKIKX0DER-zh_CN.html` (`1231 B`) confirms previous Amazon account registration and store linkage.
* **User Content (`documents/`):** Contains user-loaded `.txt`, `.mobi`, `.pdf`, `.kfx` books and `.sdr` reading position folders (plus macOS `._*` AppleDouble metadata files). **Must be backed up to `host` before modifying the device.**
* **Homebrew / Jailbreak Artifacts:** **None present.** No `mkk/`, `rp/`, `mrpackages/`, `extensions/`, `KUAL`, or `usbnet/` directories exist yet.

### <span style="color: #81A1C1;">3.2 Critical Finding: Live Partial OTA Firmware Download</span>

> [!WARNING]
> **Active OTA Update Threat (`update.bin.tmp.partial`)**
> At `/media/$USER/Kindle/update.bin.tmp.partial`, there is a **`145,331,546 B` (`~138.6 MiB`)** partial firmware package stamped **`Nov 29 15:53`** (with header strings `SP01` / `7E<`). Amazon's OTA daemon was actively downloading a newer firmware image over Wi-Fi right before the Kindle was connected to USB.
>
> **Required Action Before Reconnecting Wi-Fi:**
> 1. Enable **Airplane Mode** on the Kindle immediately after ejecting (or before reconnecting to Wi-Fi).
> 2. Delete `/media/$USER/Kindle/update.bin.tmp.partial` while mounted via USB.
> 3. Do **not** rely on creating a dummy `update.bin.tmp.partial` folder—Amazon firmware `5.11.x` and newer ignores that trick. Instead, install **`renameotabin`** via `KUAL` immediately after jailbreaking to neutralize the system OTA binaries cleanly.

---

## <span style="color: #88C0D0;">**4. Jailbreak Selection & End-to-End Execution Process**</span>

### <span style="color: #81A1C1;">4.1 Exploit Compatibility on Firmware `5.13.7`</span>

| Exploit Method | Supported Firmware Range | Account Requirement | Fit for This `PW3` (`5.13.7`) |
| :--- | :--- | :--- | :--- |
| **`WinterBreak` (`Mesquito`)** | `< 5.18.1` (includes `5.13.7`) | Must be registered to an Amazon account | **Primary Choice** — Cleanest store-cache loader (`Mesquito`); avoids retail demo-mode loops |
| **`WatchThis`** | `5.12.2.2`, `5.13.4 – 5.14.2` | Works unregistered via retail demo mode | **Verified Fallback** — Use only if Amazon account registration is inactive or deregistered |
| **`LanguageBreak`** | `5.14.3 – 5.16.2.1.1` | Unregistered pseudo-demo language picker | **Not Applicable** — `5.13.7` is below its minimum target version |

### <span style="color: #81A1C1;">4.2 End-to-End Stage 1 Process Flow</span>

```mermaid
flowchart LR
    BKP["1. Backup documents/<br/>to host & Delete<br/>update.bin.tmp.partial"] --> AIR["2. Enable Airplane Mode<br/>on PW3 & Check<br/>Simple Device Name"]
    AIR --> WB["3. Stage WinterBreak<br/>Extract on Host -> Copy<br/>Hidden Files to Root"]
    WB --> TRIG["4. Eject, Reboot & Tap<br/>Kindle Store Cart Icon<br/>Run Mesquito -> WinterBreak"]
    TRIG --> HOT["5. Install Hotfix + MRPI<br/>+ KUAL via Update<br/>& Log Menu"]
    HOT --> LOCK["6. Run renameotabin<br/>Block Amazon OTA<br/>(Must Restore Before Reset)"]
    LOCK --> TOOL["7. Install USBNetwork<br/>+ FBInk via MRPI<br/>Verify Root SSH"]
```

### <span style="color: #81A1C1;">4.3 Post-Jailbreak Core Toolchain Roles</span>

1. **`Hotfix` (`Update_jailbreak_hotfix_*.bin`):** Re-establishes developer keys (`MKK`) and bridge hooks across reboots and software restarts so the jailbreak never vanishes on power cycle.
2. **`MRPI` (MobileRead Package Installer) + `KUAL` (Kindle Unified Application Launcher):** `MRPI` (`extensions/MRInstaller` + `mrpackages/`) installs signed `.bin` packages via `;log mrpi` in the Kindle search bar; `KUAL` adds a launcher booklet in the library to toggle extensions cleanly.
3. **`renameotabin` (by `hius07`):** Safely renames system OTA update binaries on `5.11.x+` firmware so Amazon cannot force-update `5.13.7`. *(Safety rule: always run `Restore` inside `renameotabin` before any intentional firmware update or factory reset.)*
4. **`USBNetwork` (`g_ether` + `dropbear` SSH):** Switches USB from Mass Storage to an RNDIS/CDC-Ethernet interface (Kindle at `192.168.15.244`, Linux host configured at `192.168.15.201`) and enables root SSH over both USB and Wi-Fi.
5. **`FBInk` (FrameBuffer eInker by NiLuJe):** Lightweight native ARM binary/library writing text, shapes, and grayscale PNG/JPG images directly to `/dev/fb0` and the `i.MX6` EPDC waveform ioctls with deterministic ghosting control.

---

## <span style="color: #88C0D0;">**5. Cross-References**</span>

* **Repository Dashboard:** [readme.md](../../readme.md)
* **Immutable Project Diary:** [diary.md](../diary.md)
* **Post-Jailbreak Capabilities & Examples:** [post_jailbreak_capabilities_and_examples.md](post_jailbreak_capabilities_and_examples.md)
