# Stage 1 (`jailbreak_and_toolchain`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`../../dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `jailbreak_and_toolchain`  
> **Status**: Shared Empirical Evidence Archive Across All Phases (Pre-Execution Skeleton)  

---

## Phase 1 Evidences (`phase_1.md`)

### Step 1.1: Pre-Jailbreak OTA Purge & WinterBreak Payload Staging
- **Phase**: [phase_1.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging](phase_1.md#step-11-pre-jailbreak-ota-purge--winterbreak-payload-staging)
- **Completed**: PENDING
- **Status**: PENDING EXECUTION

#### 1. Verification Objective
Confirm `update.bin.tmp.partial` (`145,331,546 B`) is purged from the Kindle root, the UTF-8 stock backup remains verified (`0` missing files), and all `WinterBreak` (`Mesquito`) + `Hotfix` + `MRPI` + `KUAL` + `renameotabin` + `USBNetwork` + `FBInk` archives are staged with verified integrity prior to ejecting USB.

#### 2. Quantitative Results & Logs
Pending execution of Step 1.1.

#### 3. Visual & Structural Evidence
Pending execution of Step 1.1.

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --verify-only
```

---

### Step 1.2: On-Device WinterBreak Execution, Hotfix Persistence & KUAL/MRPI Bootstrap
- **Phase**: [phase_1.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap](phase_1.md#step-12-on-device-winterbreak-execution-hotfix-persistence--kualmrpi-bootstrap)
- **Completed**: PENDING
- **Status**: PENDING EXECUTION

#### 1. Verification Objective
Verify `WinterBreak` launches via `Mesquito`, developer keys survive reboot via `Hotfix`, `KUAL` opens cleanly as a Kindle library item, and `MRPI` (`;log mrpi`) installs queued `.bin` extensions cleanly.

#### 2. Quantitative Results & Logs
Pending execution of Step 1.2.

#### 3. Visual & Structural Evidence
Pending execution of Step 1.2.

#### 4. Reproducibility Command
```text
# On Kindle PW3: Airplane Mode ON -> Tap Kindle Store -> Mesquito -> WinterBreak -> Update Hotfix -> KUAL / ;log mrpi
```

---

### Step 1.3: Permanent OTA Firmware Lock via renameotabin
- **Phase**: [phase_1.md#step-13-permanent-ota-firmware-lock-via-renameotabin](phase_1.md#step-13-permanent-ota-firmware-lock-via-renameotabin)
- **Completed**: PENDING
- **Status**: PENDING EXECUTION

#### 1. Verification Objective
Confirm `renameotabin` has renamed the OTA binaries on the `PW3` so `Kindle 5.13.7` cannot auto-update when Wi-Fi is enabled later, while preserving `/mnt/us/system/version.txt` (`5.13.7`).

#### 2. Quantitative Results & Logs
Pending execution of Step 1.3.

#### 3. Visual & Structural Evidence
Pending execution of Step 1.3.

#### 4. Reproducibility Command
```bash
ssh root@192.168.15.244 "cat /etc/prettyversion.txt && ls -la /usr/bin/*otabin* 2>/dev/null || ls -la /usr/bin/*ota*"
```

---

### Step 1.4: USBNetwork (g_ether) Root SSH & FBInk 1072x1448 Framebuffer Smoke Test
- **Phase**: [phase_1.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test](phase_1.md#step-14-usbnetwork-g_ether-root-ssh--fbink-1072x1448-framebuffer-smoke-test)
- **Completed**: PENDING
- **Status**: PENDING EXECUTION

#### 1. Verification Objective
Confirm single-cable USB `g_ether` connectivity (`gs65` `192.168.15.201` <-> `PW3` `192.168.15.244`), passwordless or key-authenticated root SSH, hardware `FBInk` geometry probe (`1072 x 1448`), and clean full-flash test banner rendering on the Kindle screen.

#### 2. Quantitative Results & Logs
Pending execution of Step 1.4.

#### 3. Visual & Structural Evidence
Pending execution of Step 1.4.

#### 4. Reproducibility Command
```bash
python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py
```
