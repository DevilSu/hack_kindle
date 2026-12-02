# hack_kindle: Project Diary and Engineering Narrative

> **Rule Reference**: `RULE-DIARY-001`  
> **Status**: **Append-Only & Strictly Immutable** (Historical Record)  
> **Target Media**: Source Material for the *Acquired*-Style Project Retrospective Podcast  

---

## Day 1 — 2026-11-29: Hardware Discovery, Polkit Sandbox Hurdle and Pre-Jailbreak OTA Catch

### 1. The Goal and Hypothesis
The goal of `hack_kindle` is to verify whether an existing 7th-generation **Amazon Kindle Paperwhite (`PW3`)** can be safely unlocked via software-only jailbreaking and repurposed into a dedicated Linux e-ink display appliance—specifically a **NAS / server telemetry monitor**, an **ultra-low-power Home Hub**, or a **capacitive-touch control pad**—without opening the enclosure or soldering UART headers.

Our initial working hypothesis was threefold:
1. The device exposes standard USB Mass Storage (`vfat`) when connected to `host`, allowing non-destructive inspection of firmware version and jailbreak readiness.
2. Firmware `5.13.7` falls directly inside the `WinterBreak` (`Mesquito`) compatibility window (`< 5.18.1`), provided the Kindle is already registered to an Amazon account and has not yet finalized an Over-The-Air (OTA) firmware upgrade.
3. Because the 2015 `PW3` WebKit browser struggles with modern JavaScript dashboards (like full Home Assistant Lovelace), offloading layout rendering to a Python/Pillow or server-side PNG pipeline paired with Kindle-native `FBInk` framebuffer rendering will deliver far higher contrast, zero browser bloat, and multi-week battery life when combined with hardware RTC sleep.

### 2. Actions and Technical Decisions
* **USB & Block-Device Identification on `host` (`15:55 PST`):** Confirmed via `lsusb` (`Bus 001 Device 004: ID 1949:0004 Lab126, Inc. Amazon Kindle 3/4/Paperwhite`) and `udevadm info` (`ID_SERIAL_SHORT=<REDACTED_SERIAL>`, `ID_FS` `FAT32`, `3.0 GB` `/dev/sda1`, label `Kindle`, UUID `386D-51DA`). The `<REDACTED_SERIAL>` serial prefix confirmed the hardware model as a **Kindle Paperwhite 3 (7th Gen, 2015, Wi-Fi, `4 GB` eMMC, codename `Musashi`, `DP75SDI`, `1072 x 1448` `300 PPI`)**.
* **Filesystem & Firmware Audit (`16:17 PST`):** Once mounted at `/media/$USER/Kindle` (`3.1 GB` total, `675 MB` used, `2.4 GB` free), inspected root and `system/` directories read-only:
  * Read `/media/$USER/Kindle/system/version.txt` -> **`Kindle 5.13.7 (376300 075)`**.
  * Verified `.active_content_sandbox/` contains `adviewer`, `browser`, `csapp`, `odac`, `payment`, `prime`, and `store`, plus `system/release_notes/3763000075-ATVPDKIKX0DER-zh_CN.html`—confirming an active store/account sandbox with **zero** existing jailbreak artifacts (`mkk`, `mrpackages`, `extensions`, `KUAL`).
  * Verified personal books/PDFs reside in `/media/$USER/Kindle/documents/` (`.txt`, `.mobi`, `.pdf`, `.kfx`, `.sdr`), which must be backed up before running any exploit.
* **Project Scaffolding (`16:27 PST`):** Created `hack_kindle/` adhering strictly to `RULE-REPO-001` (`readme.md`, `.gitignore`, `blueprints/diary.md`, `blueprints/research/`, `hw/`, `sw/`), initialized `git init -b main` without committing (`RULE-GIT-001`), and authored baseline documentation covering both the audit/jailbreak procedure and post-jailbreak capabilities.

### 3. Failures, Anomalies and Rabbit Holes
* **The `udisksctl` Polkit Stall (`task-23`, 11m 20s hang):** Running `udisksctl mount -b /dev/sda1` from the agent shell hung indefinitely without returning an error. Inspecting `loginctl list-sessions` and privilege flags revealed why: local display `seat0` was sitting on `gdm-greeter-2` (no active GUI user session on the physical console), so `udisks2` triggered an interactive Polkit authentication wait while the agent shell ran with `no new privileges` (`sudo` also blocked). Had to kill `task-23` cleanly.
* **Live Partial OTA Firmware Trap (`update.bin.tmp.partial`):** Root directory inspection exposed a `145,331,546 B` (`~138.6 MiB`) `update.bin.tmp.partial` file stamped `Nov 29 15:53` (header `SP01` / `7E<`)—captured mid-download minutes before USB attachment. Had the Kindle been unplugged on Wi-Fi without noticing this file, Amazon's daemon could have resumed downloading and auto-updated the device past `5.13.7`.
* **Obsolete Myth Check (`update.bin.tmp.partial` & `LanguageBreak`):** Confirmed that creating a dummy folder named `update.bin.tmp.partial` stopped blocking updates starting in firmware `5.11.x` (so `5.13.7` ignores it—requiring `renameotabin` instead), and that `LanguageBreak` targets `5.14.3`–`5.16.2.1.1`, making **`WinterBreak` (`Mesquito`)** the primary path (with **`WatchThis`** as offline fallback for `5.13.4`–`5.14.2`).

### 4. Root Causes and Breakthrough Moments
* **Host-to-Sandbox Mount Propagation (`/proc/self/mountinfo` `master:1`):** Checking `/proc/self/mountinfo` proved `/` uses shared/master propagation (`master:1`). Mounting `/dev/sda1` from the host terminal (`sudo mkdir -p /media/$USER/Kindle && sudo mount -o uid=$(id -u),gid=$(id -g),utf8 /dev/sda1 /media/$USER/Kindle`) exposed the entire Kindle filesystem immediately with user ownership and full UTF-8 CJK filenames—establishing our permanent USB workflow whenever the console sits at GDM.
* **FBInk + Raw Touch vs. Browser Architecture Decision:** Mapping the `PW3` constraints (`i.MX6 SoloLite`, `512 MB` RAM, 2015 WebKit ES5 limitations, `1350–1420 mAh` battery) clarified why **server/host PNG rendering + `FBInk` + optional `/dev/input/event*` touch decoding** unlocks dramatically cleaner UIs and lower power than fighting the stock browser.

### 5. Daily Verdict and Key Metrics
* **Status:** **Stage 0 (`research`, `backups`, `overall.md`, & `phase_1.md`) COMPLETED**; zero files altered on `/media/$USER/Kindle`; zero Git commits created pending user `acp` confirmation.
* **Verified Device Snapshot:**
  * **Device:** Kindle Paperwhite 3 (7th Gen, `PW3` / `DP75SDI` / `Musashi`), serial `<REDACTED_SERIAL>`, USB `1949:0004`.
  * **Storage:** `/dev/sda1` (`FAT32`, UUID `386D-51DA`), `3.1 GB` visible (`675 MB` used, `2.4 GB` free, `22%` used).
  * **Firmware:** `Kindle 5.13.7 (376300 075)` (stock, no `mkk`/`KUAL`/`MRPI`/`extensions`).
  * **Active Risk Flag:** `update.bin.tmp.partial` (`145,331,546 B`, `Nov 29 15:53`) sitting at root of `/media/$USER/Kindle`.
* **Next Step:** Run Stage 1 (`blueprints/jailbreak_and_toolchain/phase_1.md`: purge `update.bin.tmp.partial`, run `WinterBreak`, install `Hotfix`/`MRPI`/`KUAL`/`renameotabin`/`USBNetwork`/`FBInk`), then build Stage 2 (`wired_ai_dashboard`) followed by Stage 3 (`wireless_rtc_dashboard`).


---

## Day 1 (Part 2) — 2026-11-29 Evening: Stage 1 Victory — WinterBreak, Wired RNDIS SSH and First 1072x1448 E-Ink Render

### 1. The Goal and Hypothesis
With the `668.05 MiB` UTF-8 backup verified, the goal for the evening session was to execute **Stage 1 (`jailbreak_and_toolchain`)** end-to-end: purge the pending `145.3 MB` OTA partial update, stage `WinterBreak v2.1.0` + `PEKI` (`KUAL`) + `MRPI` + `USBNetwork 0.22.N`, lock firmware `5.13.7` against Amazon OTA updates, bring up single-cable USB Ethernet (`g_ether`), and display our first host-rendered `1072 x 1448` verification card via `FBInk`.

Our working hypothesis was that `WinterBreak v2.1.0`'s modern `jb.sh` stack would establish persistent root + OTA locking cleanly if stale `amazon.cn`/`amazon.com` `LocalStorage` was cleared and `.bin` packages were isolated inside `mrpackages/` away from `destroy_otas()`, and that OpenSSH `BatchMode=yes` over wired RNDIS (`192.168.15.244`) would give us deterministic sub-millisecond framebuffer rendering.

### 2. Actions and Technical Decisions
* **Upstream Archive Verification & Staging (`stage_payloads.py`):** Verified `WinterBreak v2.1.0` (`288,883 B`), `PEKI v1.0` (`KUAL.sh` + `KUAL.jar`), `kual-mrinstaller-1.7.N-r19303.zip`, `kindle-usbnet-0.22.N-r19297.tar.xz` (`46,154,104 B`, SHA-256 `cf971557d42cc0a6d7699f1c743108c681fa41e3d67ee5802a91932d130d4032`, selecting `Update_usbnet_0.22.N_install_pw2_and_up.bin` after inspecting `build-updates.sh` for `-d paperwhite3`), `renameotabin.zip`, and precompiled `armel` `fbink` (`1,111,728 B`). Purged `update.bin.tmp.partial` and cleared stale `2021` Store `LocalStorage` entries before copying `WinterBreak` hidden directories.
* **On-Device Jailbreak & USBNetwork Switch (`18:34–19:06 PST`):** Triggered `WinterBreak` inside `Mesquito`, verified `/mnt/us/documents/JAILBROKEN.txt` (`KMC v2.6.0`), ran `;log mrpi` to install `USBNetwork 0.22.N`, toggled `USBNetwork` ON in `KUAL`, and configured persistent NetworkManager profile `Kindle-Direct` on `enp0s20f0u4i1` (`192.168.15.201/24`, `ipv4.never-default yes`).
* **Automated SSH Bootstrap, OTA Verification & `FBInk` Render (`verify_usb_ssh_fbink.py`):** Bootstrapped a gitignored Ed25519 keypair into `/mnt/us/usbnet/etc/authorized_keys`, verified `otaupd.bck` + `otav3.bck`, probed `/mnt/us/usbnet/bin/fbink` (`Muscat` on `Wario`, `1072 x 1448` @ `300 DPI`), and pushed `stage1_smoke_card.png` (`59,997 B`) via `fbink -c -f`.

### 3. Failures, Anomalies and Rabbit Holes
* **`umount` Left Kindle Stuck on USB Screen:** Simply running `sync && sudo umount` did not notify `volumd` to drop USB Mass Storage mode until we sent `sudo eject /dev/sda`.
* **Sandbox OpenSSH Permission Refusal (`exit 255`):** Inside the agent's user-namespace sandbox, `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` appears owned by `nobody:nogroup`, causing OpenSSH to abort before connecting.
* **`fbink -e` Format & `BusyBox` Loop Exit:** Checking upstream `fbink.c` showed `fbink -e` prints semicolon-delimited `KEY=VALUE;` shell pairs rather than JSON, while `fbink -V 2>&1` emits `[FBInk] Detected...` before version strings. Additionally, BusyBox `sh` exited `1` when the last `power_supply` entry (`max77696-uic`) lacked `capacity`, and `max77696-battery/voltage_now` reported `4200` in **millivolts** rather than microvolts—producing `0.00V` on our very first PNG inspection.

### 4. Root Causes and Breakthrough Moments
* **`-F /dev/null` + `SSH_ASKPASS_REQUIRE=force`:** Bypassing host `/etc/ssh/ssh_config` with `-F /dev/null` and feeding an empty newline via `SSH_ASKPASS` against Dropbear `-n` installed our dedicated Ed25519 key in one pass, making subsequent `BatchMode=yes` connections instant (`0.27–0.43 ms` RTT).
* **Visual Self-Inspection Caught Two Display Bugs Immediately:** Inspecting `stage1_smoke_card.png` caught both the `0.00V` mV/uV bug and right-edge `FBINK` string truncation before sign-off—confirming the value of keeping `read_file` PNG inspection in our loop for Stage 2.

### 5. Daily Verdict and Key Metrics
* **Status:** **Stage 1 (`jailbreak_and_toolchain`) COMPLETED & VERIFIED (`4/4` Steps PASSED at `19:24:09 PST`)**; `blueprints/overall.md` updated to `Stage 2 Next Up`, plus `summary.md` and `backup_evidences.md` archived.
* **Key Live Hardware Metrics (`PW3` `Muscat` on `Wario`, `5.13.7`):**
  * **USB RNDIS Link (`Kindle-Direct`):** `0%` packet loss, `0.202–0.434 ms` avg RTT, `BatchMode=yes` key-only root SSH.
  * **Firmware & OTA Lock:** `Kindle 5.13.7 (~~otaVersion~~)`, `otaupd.bck` (`5,340 B`) + `otav3.bck` (`84,564 B`) active, `mrpackages/` empty.
  * **Compute & Power:** `502 MB` RAM (`27 MB` free / `148 MB` cached), battery `98% | 4.20V | Full` (`25` cycles, `1408 mAh` full charge).
  * **Display (`FBInk v1.25.0-179-gacf31a3`):** `1072 x 1448`, `lineLength=1088`, `8 BPP`, `300 DPI`, `59,997 B` PNG card rendered via `fbink -c -f`.
* **Next Step:** Author Stage 2 (`wired_ai_dashboard`) plan for `.gemini*` token telemetry, quota reset countdown, and `projects_with_AI` workspace stage tracking over wired `g_ether` (`KUAL` `ai_dashboard` extension).


---

## Day 1 (Part 3) — 2026-11-29 Late Evening: Physical 300 PPI Scale Calibration and Stage 2 Interactive Touch Cockpit

### 1. The Goal and Hypothesis
With Stage 1 pushed (`768961c`), our late-evening goal was to lock the Stage 2 (`wired_ai_dashboard`) visual layout on physical hardware and bring up interactive touchscreen controls (`< PREV`, `NEXT >`, `< 1/3 ●○○ >`, `<> SIDE`, and `RDR`) over wired USB `g_ether`.

Initially we hypothesized that `13–25 px` typography across `4` project cards per page (`PG 1/2`) would look clean on the `1448 x 1072` widescreen layout, and that pausing `cvm` via `killall` would isolate touch input.

### 2. Actions and Technical Decisions
* **Live Hardware IMU Probe & Software Orientation Engine:** Probed `/proc/bus/input/devices` (`event0` `max77696-onkey`, `event1` `cyttsp4_mt` `0..1071` x `0..1447`), I2C buses, and `winmgr` (`accelerometer=U`), confirming `PW3` (`Muscat` on `Wario`) lacks a hardware accelerometer. Implemented host-side `ROTATE_270` (`LAND-R`), `ROTATE_90` (`LAND-L`), and `0°` (`PORTRAIT`) rendering with exact inverse touch coordinate mapping.
* **`/grill-me` Walkthrough & `300 PPI` Physical Scale Calibration (`XL-1`):** Evaluated `4` distinct archetypes (`Swiss Cockpit`, `E-Paper Broadsheet`, `Hardware Lab HUD`, `Focus + Glance`), then recalibrated pixel sizing after live on-device review (`flIntensity=0`) into **`XL-1`**: strict `>= 24 px` (`5.8 pt`) font floor up to `78 px` hero countdown, `2` business-card-sized project tiles per page (`PG 1/4`), `8`-segment model gauges, and a tap-only `3`-card live carousel (`Threads` / `Daemons` / `Vitals`).
* **End-to-End Stage 2 Build (`Steps 2.1–2.5`):** Built `sw/common/{kindle_ssh.py,eink_canvas.py}` and `sw/subprojects/wired_ai_dashboard/{collectors.py,render_dashboard.py,deploy_kual.py,push_daemon.py}`, deployed `/mnt/us/extensions/ai_dashboard/` (`KUAL` launcher + crash-safe `touch_stream.sh`), and started the live interactive session (`--refresh-sec 0 --orient land_r`).

### 3. Failures, Anomalies and Rabbit Holes
* **Desktop-Monitor Pixel Blindspot ("too small" on Physical `6.0"` Panel):** On a `96 PPI` laptop monitor, `14 px` text spans `3.7 mm` (`10.5 pt`), whereas on the `300 PPI` `6.0"` Carta panel (`122.6 mm x 90.8 mm`, `1 pt = 4.17 px`), `13–25 px` shrank `3.1x` down to `3.1–6.0 pt` fine print.
* **`powerd` `screenSaver` Disables `cyttsp4_mt` & `Xorg` Buffers Un-Grabbed Clicks:** Idle timeout dropped `powerd` into `state=screenSaver` (disabling touch scanning while USB RNDIS SSH stayed alive), and `/proc/*/fd/*` inspection showed `Xorg` (`pid 2638`) holds `/dev/input/event1` open—meaning `SIGSTOP` alone without `EVIOCGRAB` would queue clicks in `Xorg`'s kernel client ring buffer.
* **Mixed `README.md` Casing & `Stage` vs `Phase` Schemas:** Sibling workspace scan revealed `mic_arr_spatial` and `realtime_anc` use uppercase `README.md` and `Phase 1..3` tables while others use `readme.md` and `Stage 0..5` / `Stage 1..4`.

### 4. Root Causes and Breakthrough Moments
* **`/mnt/us/usbnet/bin/evtest --grab` over `ssh -tt` + `/proc/*/comm` `SIGSTOP` Trap:** Discovering modern `evtest --grab` inside `USBNetwork 0.22.N` gave us kernel-level `EVIOCGRAB` exclusive access over line-buffered `ssh -tt` (zero clicks reaching `Xorg`), paired with `/proc/[0-9]*/comm` `SIGSTOP`/`SIGCONT` on `cvm`, `awesome`, and `pillowd` plus an `EXIT HUP INT TERM` shell trap (`0.65 s` Reader recovery even on abrupt SSH kill).
* **Linux MT Type-B Axis Persistence & `ControlMaster` `0.228 s` Blits:** Persisting `slot_x`/`slot_y` across taps inside `EvtestTapDecoder` handled kernel `input_mt` unchanged-coordinate suppression for repeated button taps, while OpenSSH `ControlMaster=auto` cut end-to-end `Pillow -> SSH -> FBInk` frame latency to `0.228–0.304 s`.

### 5. Daily Verdict and Key Metrics
* **Status:** **Stage 2 `Steps 2.1–2.4` VERIFIED PASS; `Step 2.5` interactive touch daemon LIVE on physical `PW3` (`task-755`)** awaiting user finger-tap sign-off.
* **Key Live Metrics:** `0.228 s` multiplexed `GC16` draw (`0.288 s` `GL16`), `0.65 s` Reader UI `SIGCONT` resume, `63/63` hitbox coordinate round-trips across `LAND-R`/`LAND-L`/`PORTRAIT`, and `22.32M` tokens (`993` steps) + `7` workspace repos live-rendered at `>= 24 px`.

* **Late-Evening Addendum (`22:16 PST`) — Killing Amazon `powerd`'s Residual `raw=1` Frontlight Floor:** Live inspection revealed that `lipc-set-prop com.lab126.powerd flIntensity 0` clamps `flRawIntensity=1` (`/sys/class/backlight/max77696-bl/brightness=1`, `bl_power=0`), leaving a dim night-glow on the `4` WLEDs. Writing `0` to `brightness` and `4` (`FB_BLANK_POWERDOWN`) to `bl_power` inside `kindle_ssh.py`, `dashboard_ctl.sh`, and `push_daemon.py` shut the `MAX77696` WLED boost converter completely off (`actual=0`, `bl_power=4`).


---

## Day 2 — 2026-11-30 Evening: Stage 2 Hardware Tap Sign-Off, Live 45s Auto-Refresh and Subproject Freeze

### 1. The Goal and Hypothesis
Review overnight hardware telemetry from the Stage 2 interactive session, verify live periodic `GL16` auto-refresh (`refresh_interval_sec: 45`), archive `summary.md` + `Step 2.5` sign-off evidences, and prepare the repository cleanly for Stage 2 commit confirmation prior to Stage 3 (`wireless_rtc_dashboard`).

### 2. Actions and Technical Decisions
* **Verified All `5` Physical Touchscreen Controls (`0.170–0.230 s`):** Inspected `task-807` logs capturing live finger taps cycling `land_l -> portrait -> land_r -> land_l` (`0.170–0.230 s` `GC16`), paging `repo_prev` (`4/4..1/4`, `0.199–0.223 s` `GL16`) and `repo_next` (`0.226 s`), advancing `carousel_next` (`1/3 -> 2/3 -> 3/3`, `0.219 s`), and tapping `RDR` (`reader_exit`) to resume Kindle Reader cleanly and watch `state.json`.
* **Live Periodic Auto-Refresh Verification & Config Freeze:** Switched `dashboard_config.json` from `refresh_interval_sec: 0` to `45`, verified live `reason=periodic` `GL16` background redraw (`0.258 s`), refreshed `hw/subprojects/wired_ai_dashboard/` reference renders, and completed `phase_1.md`, `summary.md`, `backup_evidences.md`, `overall.md`, and `readme.md`.
* **Stage 3 Hardware Readiness Probe:** Confirmed `PW3` `2.4 GHz` Wi-Fi association (`5/5` signal), `/usr/bin/curl`, and `MAX77696` `/sys/class/rtc/rtc1/wakealarm` + `powerd` `rtcWakeup` availability (noting BusyBox omits `rtcwake`).

### 3. Daily Verdict and Key Metrics
* **Status:** **Stage 2 (`wired_ai_dashboard`) COMPLETED & FROZEN (`5/5` Steps PASSED at `2026-11-30 19:00:22 PST`)**; ready for user-confirmed `acp` and Stage 3 (`wireless_rtc_dashboard`) planning.


---

## Day 3 — 2026-12-01 Evening: Stage 3 Cordless Portrait Hub, On-Demand `SYNC` and Unplugged KUAL Race Diagnosis

### 1. The Goal and Hypothesis
Untether the Kindle Paperwhite (`PW3`) from USB `g_ether` onto `2.4 GHz` Wi-Fi (`wireless_rtc_dashboard`) with **`PORTRAIT` (`1072 x 1448`)** as the cordless default, a **`5 min` (`300 s`)** refresh cadence, and a dedicated top-bar **`[SYNC]`** button for on-demand refreshes.

Because kernel sysfs probing showed `cyttsp4_mt` powers down during `echo mem > /sys/power/state` (only `max77696-rtc`, `snvs_rtc`, and `max77696-onkey` wake from `mem`), we hypothesized that pairing two `KUAL` cordless profiles—**`Mode 3B` (`Wireless Touch-Ready`)** running a native `Lua 5.1.4` HTTP + `evtest --grab` loop for instant `1`-tap `[SYNC]` anytime, and **`Mode 3A` (`Wireless RTC Deep-Sleep`)** arming `/sys/class/rtc/rtc1/wakealarm` (`+300 s`) with an early power-button wake `20 s` touch window—would give both zero-cable interactivity and multi-week standby.

### 2. Actions and Technical Decisions
* **Top-Bar `[SYNC]` (`force_refresh`) & `host` HTTP Frame/Hitbox Server (`Step 3.1`):** Added `[SYNC]` (`128 x 54 px` beside `[RDR]`) across all three orientations (`72/72` pairwise non-overlapping hitbox round-trips) and built `http_frame_server.py` serving `/frame.png` (`0.86 ms` warm / `34.32 ms` new-page cached; `133.72 ms` `?force=1` live collect+render), `/layout.json`, and zero-dependency `/layout.tsv`.
* **Autonomous On-Kindle `Lua 5.1.4` Client (`Step 3.2`) & `MAX77696` `rtc1` Sleep Loop (`Step 3.3`):** Authored `wireless_client.lua` + `ev_pty_stream.sh` (`Mode 3B`) and `rtc_pull_loop.sh` (`Mode 3A`), plus enabled LAN-only Dropbear Wi-Fi SSH (`USE_WIFI="true"`, `USE_WIFI_SSHD_ONLY="true"`, `wlan0` TCP `22` rule) right before unplugging USB.
* **Unplugged `2.4 GHz` Wi-Fi Hardware Sign-Off (`Step 3.4`):** Disconnected Micro-USB, diagnosed and patched `PEKI`'s `KUAL.sh` launcher live over Wi-Fi SSH, and verified untethered `PORTRAIT` startup, `side_flip` (`PORTRAIT -> LAND-R`), `1`-tap `[SYNC]` (`?force=1`), `repo_next`/`repo_prev`, `carousel_prev`, and `[RDR]` exit on battery (`98%`, `4.14–4.15 V`, `-39` to `-97 mA` steady Wi-Fi draw, `bl_power=4`).

### 3. Failures, Anomalies and Rabbit Holes
* **TCP `:8765` Sibling Service Collision on `host`:** Binding `http_frame_server.py` to `0.0.0.0:8765` hit `EADDRINUSE` because `learn_AI_CAD_design`'s `serve_3d.py` was already serving 3D CAD previews on `:8765`; shifting `wireless_config.json` to `0.0.0.0:8766` (with `SO_REUSEADDR`) resolved it cleanly.
* **`4 KB` `glibc` Pipe Buffering on `evtest` & `600`-Subshell `/proc` Cleanup Lag:** Piping `evtest --grab` into `Lua` `io.popen` without a TTY triggers full `4 KB` block buffering, while scanning `/proc/[0-9]*/cmdline` via shell `cut`/`tr` subshells stretched `dashboard_ctl.sh stop` past `0.6 s`.
* **Unplugged `KUAL` Freeze & Bounce-Back on First Cordless Tap:** Right after unplugging USB, tapping the `KUAL` booklet froze for `1 s` and refreshed straight back to the Kindle Home screen without opening the menu.

### 4. Root Causes and Breakthrough Moments
* **`/usr/bin/script -q -f /dev/null` PTY Wrapper & Zero-Fork `/proc` Signaling:** Wrapping `evtest --grab` + a periodic `__HEARTBEAT__` emitter inside `SHELL=... /usr/bin/script -q -f /dev/null` gave `Lua 5.1.4` unbuffered line-by-line touch events (`5`-action Wi-Fi sequence in `1.544 s`), while replacing shell subshells with POSIX parameter expansion + `/usr/bin/pkill` dropped Reader UI resume latency to **`0.16 s`**.
* **Over-the-Air Diagnosis of `PEKI`'s Missing `&` in `KUAL.sh`:** Because we enabled Wi-Fi SSH minutes before unplugging, `/var/log/messages` immediately exposed why `KUAL` bounced back: `PEKI`'s `/mnt/us/documents/KUAL.sh` ran `nohup sh -c 'sleep 1; lipc-set-prop com.lab126.appmgrd start app://com.mobileread.ixtab.kindlelauncher'` synchronously **without a trailing `&`**, stalling `shell_integration.launcher`'s `savecontext` transition until `appmgrd` fired a back-button rollback (`NullPointerException` in `KualBooklet`). Adding `</dev/null >/dev/null 2>&1 &` and purging `/var/tmp/KUAL.cache` over Wi-Fi fixed `KUAL` (`state:3` `RUNNING`) without ever plugging USB back in!

### 5. Daily Verdict and Key Metrics
* **Final Project Wrap-Up (`19:56 PST`):** Following unplugged hardware sign-off, DVS trimmed the optional CAD desk-stand milestone (`Stage 4`) from scope—closing `hack_kindle` cleanly at **`4/4` Completed Stages (`Stage 0`–`Stage 3`)**—and requested a concise **ASD-STE100** project conclusion (`blueprints/conclusion.md`) alongside a golden-path setup guide (`blueprints/reproduction_guide.md`).
* **Status:** **`hack_kindle` PROJECT COMPLETED & FROZEN (`4/4` Stages PASSED at `2026-12-01 20:00 PST`)**; ready for final user-confirmed `acp`.
