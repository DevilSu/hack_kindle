# Stage 1 (`jailbreak_and_toolchain`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`../../dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `jailbreak_and_toolchain`  
> **Status**: Completed & Verified Across All Stage 1 Steps (`2026-11-29 19:24:09 PST`)  

---

## Phase 1 Evidences (`phase_1.md`)

### Step 1.1: Pre-Jailbreak OTA Purge & WinterBreak Payload Staging
- **Phase**: [phase_1.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging](phase_1.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging)
- **Completed**: 2026-11-29 18:12:17
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `update.bin.tmp.partial` (`145,331,546 B`) is purged from the Kindle root after SHA-256 verification against the backup manifest, stale store `LocalStorage` entries are cleared, zero stray root `*.bin` files exist, and all `WinterBreak v2.1.0` (`hdnext`), `PEKI v1.0` (`KUAL.sh` + `KUAL.jar`), `MRPI 1.7.N-r19303`, `USBNetwork 0.22.N-r19297` (`pw2_and_up`), `renameotabin`, and `armel` `FBInk` binaries are staged with non-zero byte counts prior to safe USB unmount.

#### 2. Quantitative Results & Logs
Verified upstream archive checksums in `downloads/`:

| Archive | Size (`B`) | SHA-256 |
| :--- | :---: | :--- |
| **`WinterBreak.tar.gz` (`v2.1.0`)** | `288,883` | `dc04fff5fcb685834cba9f9e95d4818b473d4100b2d40b8bb7c598ad09eb850d` |
| **`PEKI.zip` (`v1.0`)** | `115,806` | `f653045909ed230496c3d8176c9901d3a6a1f693c52b488569be6a60e0852499` |
| **`kual-mrinstaller-1.7.N-r19303.zip`** | `1,825,525` | `aa564dd3988bf5c94c093ebe63bc59e9d66f6c19684984225a02bcc75848e996` |
| **`kindle-usbnet-0.22.N-r19297.tar.xz`** | `46,154,104` | `cf971557d42cc0a6d7699f1c743108c681fa41e3d67ee5802a91932d130d4032` |
| **`renameotabin.zip`** | `1,031` | `d2d333620420096e040e2f195c05bebfc97bdeeb5adf26b04c21a254e48ac439` |
| **`FBInk-v1.25.0.tar.xz` (upstream src)** | `1,808,892` | `d598e99ed20994e08e1bb768512bc55c97cee941ffe6b1ac237aa754690e1ed5` |

Live `stage_payloads.py --verify-only` output (`2026-11-29 18:12:17 PST`):

```json
{
  "status": "VERIFIED PASS",
  "firmware": "Kindle 5.13.7 (376300 075)",
  "backup_manifest_files": 908,
  "root_ota_files_remaining": [],
  "stale_localstorage_remaining": [],
  "free_bytes": 2703056896,
  "free_gib": 2.517,
  "staged_artifacts": {
    "$KINDLE_MNT/.active_content_sandbox/store/resource/cachedResources/index.html": 2488,
    "$KINDLE_MNT/.active_content_sandbox/store/resource/cachedResources/secondaryStore.html": 2488,
    "$KINDLE_MNT/mesquito/index.html": 1217,
    "$KINDLE_MNT/mesquito/sdk.js": 8546,
    "$KINDLE_MNT/apps/tech.hackerdude.winterbreak/index.html": 1384,
    "$KINDLE_MNT/apps/tech.hackerdude.winterbreak/dialoger.html": 790,
    "$KINDLE_MNT/documents/KUAL.sh": 99692,
    "$KINDLE_MNT/documents/KUAL.jar": 50709,
    "$KINDLE_MNT/extensions/MRInstaller/bin/mrinstaller.sh": 40408,
    "$KINDLE_MNT/extensions/MRInstaller/menu.json": 474,
    "$KINDLE_MNT/extensions/renameotabin/config.xml": 166,
    "$KINDLE_MNT/extensions/renameotabin/menu.json": 368,
    "$KINDLE_MNT/mrpackages/Update_usbnet_0.22.N_install_pw2_and_up.bin": 15207559,
    "$KINDLE_MNT/extensions/fbink/bin/fbink": 1111728
  }
}
```

#### 3. Visual & Structural Evidence
Staging actions cleared `update.bin.tmp.partial` (`145,331,546 B` preserved in `backups/`) and stale `2021` `amazon.cn`/`amazon.com` `LocalStorage` files, copied `17` `WinterBreak` files (including hidden `.active_content_sandbox`), staged `Update_usbnet_0.22.N_install_pw2_and_up.bin` strictly inside `mrpackages/`, and left `2.517 GiB` (`2,703,056,896 B`) free on `/dev/sda1`.

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --verify-only
```

---

### Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence & KUAL/MRPI Bootstrap
- **Phase**: [phase_1.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap](phase_1.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap)
- **Completed**: 2026-11-29 19:24:09
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Verify `WinterBreak` (`v2.1.0` / `jb.sh`) executed cleanly via `Mesquito`, persisted developer keys (`KMC v2.6.0`), created `/mnt/us/documents/JAILBROKEN.txt`, and installed `USBNetwork` (`0.22.N-r19297`) via `;log mrpi` with zero leftover `.bin` files in `/mnt/us/mrpackages`.

#### 2. Quantitative Results & Logs
Live SSH readback via `verify_usb_ssh_fbink.py`:

```text
kmc_version: "v2.6.0"
jailbroken_marker_present: true   (/mnt/us/documents/JAILBROKEN.txt)
mrpackages_leftover_bins: []
mrpi_log_tail:
  system: I usbnet:install::installing preinit upstart job
  system: I usbnet:install::installing upstart job
  system: I usbnet:install::cleaning up
  system: I usbnet:install::done

  Success! :)
```

#### 3. Visual & Structural Evidence
`KUAL` (`PEKI.zip`) and `USBNetwork` (`Update_usbnet_0.22.N_install_pw2_and_up.bin`) installed cleanly via `;log mrpi` without error banners, and toggling `USBNetwork` ON inside `KUAL` switched the USB gadget to `0525:a4a2 Linux-USB Ethernet/RNDIS Gadget`.

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py --no-render
```

---

### Step 1.3: Permanent OTA Firmware Lock via renameotabin
- **Phase**: [phase_1.md#step-13-permanent-ota-firmware-lock-via-renameotabin](phase_1.md#step-13-permanent-ota-firmware-lock-via-renameotabin)
- **Completed**: 2026-11-29 19:24:09
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm system OTA binaries (`/usr/bin/otaupd`, `/usr/bin/otav3`) are renamed to `.bck` so `Kindle 5.13.7` cannot auto-update when Wi-Fi is active.

#### 2. Quantitative Results & Logs
Live SSH root filesystem readback (`2026-11-29 19:24:09 PST`):

```text
prettyversion: Kindle 5.13.7 (~~otaVersion~~)
flags: otaupd=NO otaupd.bck=YES otav3=NO otav3.bck=YES
-rwxr-xr-x    1 root     root          5340 Jul 31  2021 /usr/bin/otaupd.bck
-rwxr-xr-x    1 root     root         84564 Jul 31  2021 /usr/bin/otav3.bck
```

#### 3. Visual & Structural Evidence
Both OTA binaries (`otaupd.bck` and `otav3.bck`) are verified locked on the read-only rootfs while `extensions/renameotabin/` remains staged in `KUAL` to run `Restore` prior to any intentional factory reset or firmware change.

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py --no-render
```

---

### Step 1.4: USBNetwork (g_ether) Root SSH & FBInk 1072x1448 Framebuffer Smoke Test
- **Phase**: [phase_1.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test](phase_1.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test)
- **Completed**: 2026-11-29 19:24:09
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm single-cable USB `g_ether` connectivity (`Kindle-Direct` host `192.168.15.201/24` <-> `PW3` `192.168.15.244`), passwordless `BatchMode=yes` Ed25519 SSH authentication, hardware `FBInk` geometry probe (`1072 x 1448` @ `300 DPI`), and crisp full-flash (`-c -f`) PNG rendering on the `PW3` display.

#### 2. Quantitative Results & Logs
Live `verify_usb_ssh_fbink.py` (`2026-11-29 19:24:09 PST`) + `--no-render` idempotent re-check (`ssh_key_newly_installed: false`):

```json
{
  "status": "VERIFIED PASS",
  "target": "root@192.168.15.244",
  "ssh_key_newly_installed": false,
  "ping": { "packets": 3, "loss_pct": 0, "rtt_ms": { "min": 0.222, "avg": 0.434, "max": 0.757 } },
  "uname": "Linux kindle 3.0.35-lab126 #2 PREEMPT Sat Jul 31 01:22:30 UTC 2021 armv7l GNU/Linux",
  "memory_mb": { "MemTotal": 502, "MemFree": 27, "Buffers": 58, "Cached": 148 },
  "battery": [ "max77696-battery cap=98% volt_uv=4200 status=Full cycles=25 mAh=1408" ],
  "fbink": {
    "binary": "/mnt/us/usbnet/bin/fbink",
    "geometry": {
      "FBINK_VERSION": "v1.25.0-179-gacf31a3",
      "viewWidth": 1072,
      "viewHeight": 1448,
      "DPI": 300,
      "BPP": 8,
      "lineLength": 1088,
      "FBID": "mxc_epdc_fb",
      "deviceName": "PaperWhite 3",
      "deviceId": 513,
      "deviceCodename": "Muscat",
      "devicePlatform": "Wario",
      "currentRota": 3,
      "canHWInvert": 1
    },
    "smoke_render": "VERIFIED (59997 B PNG -> /mnt/us/usbnet/bin/fbink -c -f)"
  }
}
```

#### 3. Visual & Structural Evidence
Rendered `1072 x 1448` (`8-bit` `'L'`) verification card (`59,997 B`) pushed over USB RNDIS SSH and displayed on the `PW3` (`mxc_epdc_fb`) with full-flash `GC16` clear and 16-level grayscale calibration strip:

![Stage 1 FBInk Smoke Card](../../hw/subprojects/jailbreak_and_toolchain/stage1_smoke_card.png)

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py
```
