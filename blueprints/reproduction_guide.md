# Kindle PW3 AI Workstation Dashboard — Step-by-Step Setup Guide

This guide gives the direct, verified procedure to turn a stock **Amazon Kindle Paperwhite 3 (`PW3` / `DP75SDI`, firmware `5.13.7`–`5.16.2.1.1`)** and a Linux workstation into a zero-glow `300 PPI` e-ink dashboard supporting both **cordless `2.4 GHz` Wi-Fi** and **wired USB** operation.

---

## 1. Prerequisites

| Item | Requirement |
| :--- | :--- |
| **Kindle Hardware** | Kindle Paperwhite 3 (`PW3`, `Wario` / `i.MX6 SoloLite`, `1072 x 1448` @ `300 PPI`), registered to an Amazon account, firmware `<= 5.16.2.1.1` |
| **USB Cable** | Data-capable Micro-USB cable (charge-only cables do not expose `/dev/sdX` or `g_ether`) |
| **Network** | `2.4 GHz` WPA2 Wi-Fi network shared between the Kindle and your Linux host (`PW3` has no `5 GHz` radio) |
| **Linux Host Packages** | `Python 3.12+`, `Pillow` (`python3-pil`), `openssh-client`, `git`, and Liberation / DejaVu TrueType fonts |

Clone this repository on your Linux workstation:

```bash
git clone <repo-url>
cd hack_kindle
```

---

## 2. Step 1 — Pre-Jailbreak UTF-8 Backup and Queued OTA Removal

1. Put the Kindle in **Airplane Mode** first so it cannot finish downloading a firmware update.
2. Plug the Kindle into your Linux host over Micro-USB so it mounts as USB Mass Storage (`/media/$USER/Kindle`).
3. If your library contains CJK or non-ASCII book filenames, remount the FAT32 partition with `,utf8` before copying:
   ```bash
   MOUNT_DEV=$(findmnt -no SOURCE "/media/$USER/Kindle")
   sudo mount -o remount,rw,utf8 "$MOUNT_DEV" "/media/$USER/Kindle"
   ```
4. Delete any queued Amazon OTA payload in the Kindle root immediately:
   ```bash
   rm -f "/media/$USER/Kindle/"update*.bin*
   ```
5. Copy `/media/$USER/Kindle/` into `backups/` for safekeeping before modifying the device.

---

## 3. Step 2 — Jailbreak, Hotfix, OTA Lock, KUAL and USBNetwork

### 3.1 Download Upstream Jailbreak Archives into `downloads/`
Download these official upstream releases into `hack_kindle/downloads/` (gitignored):
- **`WinterBreak`** (`WinterBreak.tar.gz`) & **`Update_hotfix_universal.bin`** (from KindleModding / HackerDude releases)
- **`PEKI`** (`PEKI.zip`, providing `KUAL.sh` + `KUAL.jar` for firmware `>= 5.9`)
- **`kual-mrinstaller`** (`MRPI` extensions `MRInstaller` + `Helper`)
- **`kindle-usbnetwork`** (`Update_usbnetwork_*_khw.bin`, containing `SSH` + `FBInk` + `evtest`)
- **`renameotabin`** (`renameotabin.zip`, KUAL extension that disables `otaupd` / `otav3`)

### 3.2 Stage Payloads and Execute On-Device Jailbreak
1. With the Kindle mounted at `/media/$USER/Kindle`, stage the `WinterBreak` files:
   ```bash
   python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --stage winterbreak
   ```
2. Safely eject USB, turn **Wi-Fi ON** briefly, tap the **Shopping Cart (Store)** icon on the Kindle toolbar, and wait for the `WinterBreak` (`Mesquito`) screen to finish (`JAILBROKEN`).
3. Plug USB back in, stage `Update_hotfix_universal.bin` to the Kindle root, eject, and tap **Settings -> Update Your Kindle** (reboots and installs the **Run Hotfix** book in your Library). Open **Run Hotfix** once after reboot.
4. Plug USB back in and stage `PEKI` (`KUAL`), `MRPI`, `USBNetwork` (`.bin` into `/mnt/us/mrpackages/`), and `renameotabin`:
   ```bash
   python3 sw/subprojects/jailbreak_and_toolchain/stage_payloads.py --stage post-hotfix
   ```
5. Eject USB, open **`KUAL`** once so `PEKI` registers `KUALBooklet.jar`, then type **`;log mrpi`** into the Kindle top search bar and press **Enter**. Wait for `MRPI` to install `USBNetwork` and reboot/return to Home.
6. Lock your firmware version permanently: open **`KUAL` -> `Rename OTA binaries` -> `Rename`**.

### 3.3 Enable Root SSH (USB RNDIS and LAN Wi-Fi)
1. Generate a dedicated SSH keypair on the host:
   ```bash
   mkdir -p downloads/ssh
   ssh-keygen -t ed25519 -N "" -f downloads/ssh/id_ed25519_kindle
   ```
2. While mounted as USB storage, copy `downloads/ssh/id_ed25519_kindle.pub` to `/media/$USER/Kindle/usbnet/etc/authorized_keys`, then eject.
3. On the Kindle search bar, type **`;un`** and press **Enter** to switch USB from Mass Storage to `g_ether` RNDIS (`192.168.15.244`).
4. Plug USB in and assign `192.168.15.201/24` to the new USB Ethernet interface on your Linux host (for example via `nmcli`):
   ```bash
   USB_IF=$(ip -o link | awk -F': ' '/enx|usb0/{print $2; exit}')
   nmcli con add type ethernet ifname "$USB_IF" con-name Kindle-Direct ipv4.method manual ipv4.addresses 192.168.15.201/24
   nmcli con up Kindle-Direct
   ```
5. Verify passwordless root SSH and `FBInk` rendering over USB:
   ```bash
   python3 sw/subprojects/jailbreak_and_toolchain/verify_usb_ssh_fbink.py
   ```
6. *(Recommended for cordless diagnostics)* Enable LAN-only SSH over `wlan0`:
   ```bash
   ssh -F /dev/null -i downloads/ssh/id_ed25519_kindle root@192.168.15.244 '
     sed -i "s/^USE_WIFI=\"false\"/USE_WIFI=\"true\"/" /mnt/us/usbnet/etc/config &&
     sed -i "s/^USE_WIFI_SSHD_ONLY=\"false\"/USE_WIFI_SSHD_ONLY=\"true\"/" /mnt/us/usbnet/etc/config &&
     (/usr/sbin/iptables -C INPUT -i wlan0 -p tcp --dport 22 -j ACCEPT 2>/dev/null ||
      /usr/sbin/iptables -I INPUT 1 -i wlan0 -p tcp --dport 22 -j ACCEPT)
   '
   ```

---

## 4. Step 3 — Configure Collectors and Deploy the Dashboard Extension

1. Review [dashboard_config.json](../sw/subprojects/wired_ai_dashboard/dashboard_config.json) (workspace repository allowlist, quota window caps, `45 s` wired refresh) and [wireless_config.json](../sw/subprojects/wireless_rtc_dashboard/wireless_config.json) (`http_port: 8766`, `default_wireless_orientation: "portrait"`, `refresh_interval_sec: 300`).
2. Run the host collector and `300 PPI` renderer self-tests:
   ```bash
   python3 sw/subprojects/wired_ai_dashboard/collectors.py --self-test
   python3 sw/subprojects/wired_ai_dashboard/render_dashboard.py --self-test
   python3 sw/subprojects/wireless_rtc_dashboard/http_frame_server.py --self-test
   ```
3. With the Kindle connected over USB (`192.168.15.244`), deploy the complete wired + wireless `KUAL` extension (`/mnt/us/extensions/ai_dashboard/`, auto-detecting your host LAN IP into `wireless_endpoint.conf` and patching `KUAL.sh` background launch):
   ```bash
   python3 sw/subprojects/wired_ai_dashboard/deploy_kual.py --verify
   ```

---

## 5. Step 4 — Daily Operation (Cordless Wi-Fi or Wired USB)

### Mode A: Cordless `2.4 GHz` Wi-Fi (Recommended Daily Setup)
1. Start the lightweight HTTP frame & hitbox server on your Linux workstation (`0.0.0.0:8766`):
   ```bash
   python3 sw/subprojects/wireless_rtc_dashboard/http_frame_server.py
   ```
2. **Unplug the Micro-USB cable** from the Kindle.
3. On the Kindle, open **Your Library -> `KUAL` -> `AI Workstation Dashboard`** and select one of the two cordless profiles:
   - **`Start Wireless [Touch · 5m · Portrait]` (`Mode 3B`):** Starts in `PORTRAIT` (`1072 x 1448`), turns the LED frontlight completely off (`bl_power=4`), auto-refreshes every `5 min` (`300 s`), and keeps the touchscreen live at all times for instant `1`-tap **`[SYNC]`**, page turns, orientation flips, and **`[RDR]`** exit.
   - **`Start Wireless [RTC Sleep · 5m · Portrait]` (`Mode 3A`):** Enters ultra-low-power `MAX77696` `rtc1/wakealarm` deep sleep (`mem`) between `5 min` Wi-Fi pulls; clicking the bottom physical power button opens a `20 s` touch window to tap **`[SYNC]`** or **`[RDR]`**.

### Mode B: Wired Micro-USB (`g_ether`)
1. Plug the Kindle into your Linux host over Micro-USB (`192.168.15.244`).
2. Start the interactive USB push + touch daemon on the host:
   ```bash
   python3 sw/subprojects/wired_ai_dashboard/push_daemon.py --orient land_l
   ```
3. To re-enter from Kindle Reader later, open **`KUAL` -> `AI Workstation Dashboard` -> `Start Wired [LAND-R / LAND-L / PORTRAIT]`**.

---

## 6. On-Screen Controls and Emergency Recovery

| Control / File | Action |
| :--- | :--- |
| **`RDR`** (top-left) | Releases touch capture, clears any `rtc1` alarm, resumes Kindle Reader UI in `0.16 s`, and returns to Home |
| **`SYNC`** (beside `RDR`) | Forces an immediate live telemetry collection (`?force=1`) on the host and redraws with a clean `GC16` flash |
| **`<> PORT` / `LAND-R` / `LAND-L`** (top-right) | Rotates between `PORTRAIT` (`1` repo card/page) and `LANDSCAPE` (`2` repo cards/page) |
| **`< PREV` / `NEXT >`** | Pages backward or forward through tracked workspace repositories |
| **`< 1/3 ●○○ >`** | Cycles the live status card between `1/3 Threads`, `2/3 Daemons & Net`, and `3/3 Host & Kindle Vitals` |
| `/mnt/us/STOP_DASHBOARD` | Creating this empty file on `/mnt/us/` forces any active wireless or `RTC` loop to exit cleanly to Reader |
| `dashboard_ctl.sh stop` | Running `/mnt/us/extensions/ai_dashboard/bin/dashboard_ctl.sh stop` over SSH immediately restores Reader mode |
