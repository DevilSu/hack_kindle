# hack_kindle: Project Diary & Engineering Narrative

> **Rule Reference**: `RULE-DIARY-001` (`../dvs_skills/rules/project_diary.md`)  
> **Status**: **Append-Only & Strictly Immutable** (Historical Record)  
> **Target Media**: Source Material for the *Acquired*-Style Project Retrospective Podcast  

---

## Day 1 — 2026-11-29: Hardware Discovery, Polkit Sandbox Hurdle & Pre-Jailbreak OTA Catch

### 1. The Goal & Hypothesis
The goal of `hack_kindle` is to verify whether an existing 7th-generation **Amazon Kindle Paperwhite (`PW3`)** can be safely unlocked via software-only jailbreaking and repurposed into a dedicated Linux e-ink display appliance—specifically a **NAS / server telemetry monitor**, an **ultra-low-power Home Hub**, or a **capacitive-touch control pad**—without opening the enclosure or soldering UART headers.

Our initial working hypothesis was threefold:
1. The device exposes standard USB Mass Storage (`vfat`) when connected to `gs65`, allowing non-destructive inspection of firmware version and jailbreak readiness.
2. Firmware `5.13.7` falls directly inside the `WinterBreak` (`Mesquito`) compatibility window (`< 5.18.1`), provided the Kindle is already registered to an Amazon account and has not yet finalized an Over-The-Air (OTA) firmware upgrade.
3. Because the 2015 `PW3` WebKit browser struggles with modern JavaScript dashboards (like full Home Assistant Lovelace), offloading layout rendering to a Python/Pillow or server-side PNG pipeline paired with Kindle-native `FBInk` framebuffer rendering will deliver far higher contrast, zero browser bloat, and multi-week battery life when combined with hardware RTC sleep.

### 2. Actions & Technical Decisions
* **USB & Block-Device Identification on `gs65` (`15:55 PST`):** Confirmed via `lsusb` (`Bus 001 Device 004: ID 1949:0004 Lab126, Inc. Amazon Kindle 3/4/Paperwhite`) and `udevadm info` (`ID_SERIAL_SHORT=G090G1**********`, `ID_FS` `FAT32`, `3.0 GB` `/dev/sda1`, label `Kindle`, UUID `386D-51DA`). The `G090G1` serial prefix confirmed the hardware model as a **Kindle Paperwhite 3 (7th Gen, 2015, Wi-Fi, `4 GB` eMMC, codename `Musashi`, `DP75SDI`, `1072 x 1448` `300 PPI`)**.
* **Filesystem & Firmware Audit (`16:17 PST`):** Once mounted at `/media/$USER/Kindle` (`3.1 GB` total, `675 MB` used, `2.4 GB` free), inspected root and `system/` directories read-only:
  * Read `/media/$USER/Kindle/system/version.txt` -> **`Kindle 5.13.7 (376300 075)`**.
  * Verified `.active_content_sandbox/` contains `adviewer`, `browser`, `csapp`, `odac`, `payment`, `prime`, and `store`, plus `system/release_notes/3763000075-ATVPDKIKX0DER-zh_CN.html`—confirming an active store/account sandbox with **zero** existing jailbreak artifacts (`mkk`, `mrpackages`, `extensions`, `KUAL`).
  * Verified personal books/PDFs reside in `/media/$USER/Kindle/documents/` (`.txt`, `.mobi`, `.pdf`, `.kfx`, `.sdr`), which must be backed up before running any exploit.
* **Project Scaffolding (`16:27 PST`):** Created `hack_kindle/` adhering strictly to `RULE-REPO-001` (`readme.md`, `.gitignore`, `blueprints/diary.md`, `blueprints/research/`, `hw/`, `sw/`), initialized `git init -b main` without committing (`RULE-GIT-001`), and authored baseline documentation covering both the audit/jailbreak procedure and post-jailbreak capabilities.

### 3. Failures, Anomalies & Rabbit Holes
* **The `udisksctl` Polkit Stall (`task-23`, 11m 20s hang):** Running `udisksctl mount -b /dev/sda1` from the agent shell hung indefinitely without returning an error. Inspecting `loginctl list-sessions` and privilege flags revealed why: local display `seat0` was sitting on `gdm-greeter-2` (no active GUI user session on the physical console), so `udisks2` triggered an interactive Polkit authentication wait while the agent shell ran with `no new privileges` (`sudo` also blocked). Had to kill `task-23` cleanly.
* **Live Partial OTA Firmware Trap (`update.bin.tmp.partial`):** Root directory inspection exposed a `145,331,546 B` (`~138.6 MiB`) `update.bin.tmp.partial` file stamped `Nov 29 15:53` (header `SP01` / `7E<`)—captured mid-download minutes before USB attachment. Had the Kindle been unplugged on Wi-Fi without noticing this file, Amazon's daemon could have resumed downloading and auto-updated the device past `5.13.7`.
* **Obsolete Myth Check (`update.bin.tmp.partial` & `LanguageBreak`):** Confirmed that creating a dummy folder named `update.bin.tmp.partial` stopped blocking updates starting in firmware `5.11.x` (so `5.13.7` ignores it—requiring `renameotabin` instead), and that `LanguageBreak` targets `5.14.3`–`5.16.2.1.1`, making **`WinterBreak` (`Mesquito`)** the primary path (with **`WatchThis`** as offline fallback for `5.13.4`–`5.14.2`).

### 4. Root Causes & Breakthrough Moments
* **Host-to-Sandbox Mount Propagation (`/proc/self/mountinfo` `master:1`):** Checking `/proc/self/mountinfo` proved `/` uses shared/master propagation (`master:1`). Mounting `/dev/sda1` from the host terminal (`sudo mkdir -p /media/$USER/Kindle && sudo mount -o uid=$(id -u),gid=$(id -g),utf8 /dev/sda1 /media/$USER/Kindle`) exposed the entire Kindle filesystem immediately with user ownership and full UTF-8 CJK filenames—establishing our permanent USB workflow whenever the console sits at GDM.
* **FBInk + Raw Touch vs. Browser Architecture Decision:** Mapping the `PW3` constraints (`i.MX6 SoloLite`, `512 MB` RAM, 2015 WebKit ES5 limitations, `1350–1420 mAh` battery) clarified why **server/host PNG rendering + `FBInk` + optional `/dev/input/event*` touch decoding** unlocks dramatically cleaner UIs and lower power than fighting the stock browser.

### 5. Daily Verdict & Key Metrics
* **Status:** **Stage 0 (`research`, `backups`, `overall.md`, & `phase_1.md`) COMPLETED**; zero files altered on `/media/$USER/Kindle`; zero Git commits created pending user `acp` confirmation.
* **Verified Device Snapshot:**
  * **Device:** Kindle Paperwhite 3 (7th Gen, `PW3` / `DP75SDI` / `Musashi`), serial `G090G1**********`, USB `1949:0004`.
  * **Storage:** `/dev/sda1` (`FAT32`, UUID `386D-51DA`), `3.1 GB` visible (`675 MB` used, `2.4 GB` free, `22%` used).
  * **Firmware:** `Kindle 5.13.7 (376300 075)` (stock, no `mkk`/`KUAL`/`MRPI`/`extensions`).
  * **Active Risk Flag:** `update.bin.tmp.partial` (`145,331,546 B`, `Nov 29 15:53`) sitting at root of `/media/$USER/Kindle`.
* **Next Step:** Run Stage 1 (`blueprints/jailbreak_and_toolchain/phase_1.md`: purge `update.bin.tmp.partial`, run `WinterBreak`, install `Hotfix`/`MRPI`/`KUAL`/`renameotabin`/`USBNetwork`/`FBInk`), then build Stage 2 (`wired_ai_dashboard`) followed by Stage 3 (`wireless_rtc_dashboard`).


---

## Day 1 (Part 2) — 2026-11-29 Evening: Stage 1 Victory — WinterBreak, Wired RNDIS SSH & First 1072x1448 E-Ink Render

### 1. The Goal & Hypothesis
With the `668.05 MiB` UTF-8 backup verified, the goal for the evening session was to execute **Stage 1 (`jailbreak_and_toolchain`)** end-to-end: purge the pending `145.3 MB` OTA partial update, stage `WinterBreak v2.1.0` + `PEKI` (`KUAL`) + `MRPI` + `USBNetwork 0.22.N`, lock firmware `5.13.7` against Amazon OTA updates, bring up single-cable USB Ethernet (`g_ether`), and display our first host-rendered `1072 x 1448` verification card via `FBInk`.

Our working hypothesis was that `WinterBreak v2.1.0`'s modern `jb.sh` stack would establish persistent root + OTA locking cleanly if stale `amazon.cn`/`amazon.com` `LocalStorage` was cleared and `.bin` packages were isolated inside `mrpackages/` away from `destroy_otas()`, and that OpenSSH `BatchMode=yes` over wired RNDIS (`192.168.15.244`) would give us deterministic sub-millisecond framebuffer rendering.

### 2. Actions & Technical Decisions
* **Upstream Archive Verification & Staging (`stage_payloads.py`):** Verified `WinterBreak v2.1.0` (`288,883 B`), `PEKI v1.0` (`KUAL.sh` + `KUAL.jar`), `kual-mrinstaller-1.7.N-r19303.zip`, `kindle-usbnet-0.22.N-r19297.tar.xz` (`46,154,104 B`, SHA-256 `cf971557d42cc0a6d7699f1c743108c681fa41e3d67ee5802a91932d130d4032`, selecting `Update_usbnet_0.22.N_install_pw2_and_up.bin` after inspecting `build-updates.sh` for `-d paperwhite3`), `renameotabin.zip`, and precompiled `armel` `fbink` (`1,111,728 B`). Purged `update.bin.tmp.partial` and cleared stale `2021` Store `LocalStorage` entries before copying `WinterBreak` hidden directories.
* **On-Device Jailbreak & USBNetwork Switch (`18:34–19:06 PST`):** Triggered `WinterBreak` inside `Mesquito`, verified `/mnt/us/documents/JAILBROKEN.txt` (`KMC v2.6.0`), ran `;log mrpi` to install `USBNetwork 0.22.N`, toggled `USBNetwork` ON in `KUAL`, and configured persistent NetworkManager profile `Kindle-Direct` on `enp0s20f0u4i1` (`192.168.15.201/24`, `ipv4.never-default yes`).
* **Automated SSH Bootstrap, OTA Verification & `FBInk` Render (`verify_usb_ssh_fbink.py`):** Bootstrapped a gitignored Ed25519 keypair into `/mnt/us/usbnet/etc/authorized_keys`, verified `otaupd.bck` + `otav3.bck`, probed `/mnt/us/usbnet/bin/fbink` (`Muscat` on `Wario`, `1072 x 1448` @ `300 DPI`), and pushed `stage1_smoke_card.png` (`59,997 B`) via `fbink -c -f`.

### 3. Failures, Anomalies & Rabbit Holes
* **`umount` Left Kindle Stuck on USB Screen:** Simply running `sync && sudo umount` did not notify `volumd` to drop USB Mass Storage mode until we sent `sudo eject /dev/sda`.
* **Sandbox OpenSSH Permission Refusal (`exit 255`):** Inside the agent's user-namespace sandbox, `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` appears owned by `nobody:nogroup`, causing OpenSSH to abort before connecting.
* **`fbink -e` Format & `BusyBox` Loop Exit:** Checking upstream `fbink.c` showed `fbink -e` prints semicolon-delimited `KEY=VALUE;` shell pairs rather than JSON, while `fbink -V 2>&1` emits `[FBInk] Detected...` before version strings. Additionally, BusyBox `sh` exited `1` when the last `power_supply` entry (`max77696-uic`) lacked `capacity`, and `max77696-battery/voltage_now` reported `4200` in **millivolts** rather than microvolts—producing `0.00V` on our very first PNG inspection.

### 4. Root Causes & Breakthrough Moments
* **`-F /dev/null` + `SSH_ASKPASS_REQUIRE=force`:** Bypassing host `/etc/ssh/ssh_config` with `-F /dev/null` and feeding an empty newline via `SSH_ASKPASS` against Dropbear `-n` installed our dedicated Ed25519 key in one pass, making subsequent `BatchMode=yes` connections instant (`0.27–0.43 ms` RTT).
* **Visual Self-Inspection Caught Two Display Bugs Immediately:** Inspecting `stage1_smoke_card.png` caught both the `0.00V` mV/uV bug and right-edge `FBINK` string truncation before sign-off—confirming the value of keeping `read_file` PNG inspection in our loop for Stage 2.

### 5. Daily Verdict & Key Metrics
* **Status:** **Stage 1 (`jailbreak_and_toolchain`) COMPLETED & VERIFIED (`4/4` Steps PASSED at `19:24:09 PST`)**; `blueprints/overall.md` updated to `Stage 2 Next Up`, plus `summary.md` and `backup_evidences.md` archived.
* **Key Live Hardware Metrics (`PW3` `Muscat` on `Wario`, `5.13.7`):**
  * **USB RNDIS Link (`Kindle-Direct`):** `0%` packet loss, `0.202–0.434 ms` avg RTT, `BatchMode=yes` key-only root SSH.
  * **Firmware & OTA Lock:** `Kindle 5.13.7 (~~otaVersion~~)`, `otaupd.bck` (`5,340 B`) + `otav3.bck` (`84,564 B`) active, `mrpackages/` empty.
  * **Compute & Power:** `502 MB` RAM (`27 MB` free / `148 MB` cached), battery `98% | 4.20V | Full` (`25` cycles, `1408 mAh` full charge).
  * **Display (`FBInk v1.25.0-179-gacf31a3`):** `1072 x 1448`, `lineLength=1088`, `8 BPP`, `300 DPI`, `59,997 B` PNG card rendered via `fbink -c -f`.
* **Next Step:** Author Stage 2 (`wired_ai_dashboard`) plan for `.gemini-account2` token telemetry, quota reset countdown, and `projects_with_AI` workspace stage tracking over wired `g_ether` (`KUAL` `ai_dashboard` extension).
