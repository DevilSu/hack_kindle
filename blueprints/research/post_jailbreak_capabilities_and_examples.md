# <span style="color: #88C0D0;">**Post-Jailbreak Capabilities, Power Physics & Project Examples (`PW3`)**</span>

### <span style="color: #81A1C1;">**Filename:** `post_jailbreak_capabilities_and_examples.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| **Author** | hack_kindle |
| **Created** | 2026-11-29 PST |
| **Target Platform** | Jailbroken Kindle Paperwhite 3 (`PW3` / `i.MX6 SoloLite` / `512 MB` RAM / `1072 x 1448` `300 PPI`) |
| **Companion Host** | `host` (`Ubuntu 26.04 LTS`) or Home LAN NAS / Home Assistant |
| **Status** | **Stage 0 Capability Analysis Completed** |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Unlocked Linux Subsystems & Hardware Primitives**</span>](#1-unlocked-linux-subsystems--hardware-primitives)
- [<span style="color: #88C0D0;">**2. Display Waveform & Battery Power Physics**</span>](#2-display-waveform--battery-power-physics)
- [<span style="color: #88C0D0;">**3. Six Concrete Post-Jailbreak Project Examples**</span>](#3-six-concrete-post-jailbreak-project-examples)
- [<span style="color: #88C0D0;">**4. Hardware Guardrails & Real-World Limits**</span>](#4-hardware-guardrails--real-world-limits)
- [<span style="color: #88C0D0;">**5. Recommended Next Alignment Choices**</span>](#5-recommended-next-alignment-choices)

---

## <span style="color: #88C0D0;">**1. Unlocked Linux Subsystems & Hardware Primitives**</span>

Once jailbroken with `Hotfix`, `MRPI`, `KUAL`, `USBNetwork`, and `FBInk`, the `PW3` stops being a locked Amazon bookstore client and operates as a full root-accessible **ARMv7 embedded Linux node (`512 MB` RAM, `300 PPI` sunlight-readable e-ink touchscreen, Wi-Fi, USB OTG gadget, and RTC sleep controller)**.

```mermaid
flowchart TD
    subgraph KINDLE ["Jailbroken Kindle PW3 (ARMv7 Embedded Linux)"]
        SSH["Root Shell & Dropbear SSH<br/>(Wi-Fi or g_ether 192.168.15.244)"]
        SYS["Service Control (lipc / init)<br/>(Stop lab126_gui -> Reclaim >200 MB RAM)"]
        FB["FBInk -> /dev/fb0 + i.MX6 EPDC<br/>(Text, Grayscale PNGs & Partial/Full Flashes)"]
        TOUCH["Raw Capacitive Touch<br/>(/dev/input/event* Coordinate Reader)"]
        PWR["MAX77696 PMIC + Frontlight sysfs<br/>(rtcwake Deep Sleep & 0-24 LED Control)"]
        APPS["Static ARMv7 Binaries / Python 3<br/>/ Optional Alpine Linux chroot"]
    end

    HOST["host / NAS / Home Assistant<br/>(Python Pillow Renderer / MQTT / APIs)"] -->|"USB RNDIS or Wi-Fi Burst"| SSH
    SSH --> FB
    TOUCH -->|"MQTT / HTTP Webhook"| HOST
```

### <span style="color: #81A1C1;">1.1 What Jailbreaking Actually Unlocks</span>

1. **Full Root Linux & Dual Networking (`USBNetwork`):**
   - Root SSH login via **`USBNetwork`** over Wi-Fi or single-cable **USB Ethernet (`g_ether` / RNDIS)** with Kindle default IP `192.168.15.244` and host IP `192.168.15.201`.
   - Over USB RNDIS, a single Micro-USB cable simultaneously powers the display and carries `SSH`, `SCP`, `rsync`, or TCP telemetry streams without touching Wi-Fi.
2. **Direct Framebuffer & E-Ink Waveform Control (`FBInk`):**
   - Draw crisp text, geometric tiles, progress bars, QR codes, and dithered `1072 x 1448` grayscale PNG/JPG images directly to `/dev/fb0` and `i.MX6` EPDC ioctls (`fbink -g -f` / partial updates).
   - Full control over **partial vs. full-screen flash updates**, eliminating Amazon lock-screen banners, sleeping wallpapers, and browser chrome.
3. **Kindle GUI & Power Daemon Control (`lipc-set-prop` & Service Stop):**
   - Keep the screen permanently awake with `lipc-set-prop com.lab126.powerd preventScreenSaver 1`, or cleanly stop Amazon's Java/UI `framework` (`lab126_gui`) in dedicated kiosk mode—preventing screensaver popups and reclaiming `> 200 MB` of RAM.
4. **Raw Capacitive Multi-Touch Input (`/dev/input/event*`):**
   - Read hardware X/Y touch coordinates directly from Linux evdev nodes in a lightweight C/Python/shell loop—turning any `FBInk`-rendered grid of buttons into a fast touch interface without loading a browser.
5. **Programmable Frontlight & Hardware RTC Deep Sleep (`sysfs` & `MAX77696`):**
   - Drive frontlight LEDs via `sysfs` (including true `0` off—darker than stock UI minimum `"1"`—or blinking/pulsing as a quiet night-time notification indicator for NAS alerts).
   - Schedule `MAX77696` hardware RTC alarms (`rtcwake`) to keep CPU + Wi-Fi completely asleep between updates while the e-ink image stays visible at `0 mW` display draw.
6. **Custom Linux Tooling & Chroot Containers:**
   - Run cross-compiled static **`ARMv7` Go/Rust/C binaries**, NiLuJe's `Python 3` toolchain, `busybox` networking (`curl`, `nc`, `crond`), or even a full **`Alpine Linux` (`armhf`) chroot** stored as a loop image on `/mnt/us` for modern Python, `mosquitto_pub`, or `tailscale`/`ssh` tools.

---

## <span style="color: #88C0D0;">**2. Display Waveform & Battery Power Physics**</span>

### <span style="color: #81A1C1;">2.1 EPDC Waveform Modes (`FBInk`)</span>

| Mode | Typical Update Latency | Shades / Fidelity | Ghosting Behavior | Ideal Dashboard Role |
| :--- | :---: | :---: | :--- | :--- |
| **`GC16` (Full Flash)** | `~450–800 ms` | Full 16-level grayscale | Clears all residual ghosts | Every 10–20 updates or major screen changes |
| **`GL16` (Non-Flash)** | `~400–600 ms` | Full 16-level grayscale | Very slight over many cycles | Smooth photo/graph/weather icon updates |
| **`DU` (Direct Update)** | `~120–260 ms` | 1-bit monochrome (B/W) | Low ghosting | Instant button-press highlight, clock digits, counters |
| **`A2` (Animation)** | `~80–120 ms` | 1-bit monochrome (B/W) | Accumulates ghosting fast | Live `kterm` scrolling or rapid metric ticks |

### <span style="color: #81A1C1;">2.2 Battery Autonomy Modeling (`1350–1420 mAh` Cell)</span>

Because an e-ink Carta screen consumes **zero power to hold a static image**, cordless runtime depends almost entirely on the duty cycle of active wake bursts ($I_{\text{active}}$ during $t_{\text{wake}}$ per interval $T_{\text{period}}$) plus standby sleep draw ($I_{\text{sleep}}$):

$$
I_{\text{avg}} = \frac{I_{\text{active}} \cdot t_{\text{wake}} + I_{\text{sleep}} \cdot \left(T_{\text{period}} - t_{\text{wake}}\right)}{T_{\text{period}}}
$$

$$
T_{\text{batt}} \approx \frac{C_{\text{batt}} \cdot \eta}{I_{\text{avg}}}
$$

Using typical measured `PW3` operating profiles ($C_{\text{batt}} \approx 1400\text{ mAh}$, usable aging factor $\eta \approx 0.80$, sleep draw $I_{\text{sleep}} \approx 0.5\text{–}1.5\text{ mA}$, and a `10 s` Wi-Fi + `FBInk` wake burst drawing $I_{\text{active}} \approx 220\text{ mA}$):

| Operating Mode | Power Source | Refresh Cadence | Typical Battery Runtime | Best Use Case |
| :--- | :--- | :--- | :---: | :--- |
| **1. USB-Tethered (`g_ether`)** | `host` / NAS USB (`5 V`) | `5–60 s` (continuous) | **Unlimited** (wall/USB powered) | Live NAS / server / build telemetry |
| **2. Always-On Wi-Fi (`preventScreenSaver 1`)** | Internal battery (or USB) | `1–5 min` | `~1–3 days` on battery | Desk-docked Home Hub near outlet |
| **3. RTC Deep Sleep (`rtcwake` Burst)** | Internal battery (cordless) | `15–60 min` | **Weeks (est. `2–6+ weeks`)** | Magnetic wall mount / cordless room display |

*(Exact runtime depends on battery health of this 2015 unit and Wi-Fi association latency; Stage 3 will measure actual discharge slope empirically.)*

---

## <span style="color: #88C0D0;">**3. Six Concrete Post-Jailbreak Project Examples**</span>

### <span style="color: #81A1C1;">Example 1: Single-Cable USB-Ethernet NAS & `host` Telemetry Monitor</span>
* **Concept:** Plug the `PW3` via a single Micro-USB cable into `host` or a Linux NAS (`TrueNAS`, `Unraid`, `Proxmox`, Raspberry Pi). No Wi-Fi credentials or battery drain needed.
* **Data Pipeline:** A `Python` + `Pillow` daemon on `host` renders a crisp `1072 x 1448` 8-bit grayscale dashboard PNG every `30–60 s` and pushes it via `scp` or `nc`/HTTP over `192.168.15.244`, where a tiny Kindle script calls `fbink` (forcing a full flash every 15 frames):
  ```bash
  # Run on Kindle over USBNetwork (192.168.15.244):
  /mnt/us/extensions/fbink/bin/fbink -c -f -g file=/tmp/nas_dash.png
  ```
* **Metrics Displayed:** ZFS/RAID/NVMe disk SMART temps and free space, CPU/GPU thermals (`GTX 1070 Max-Q` / host load), `Tailscale` tunnel status (`tailscale0`), Docker container health, and long-running `FPGA` / `pytest` / soak-test build progress.

### <span style="color: #81A1C1;">Example 2: Cordless RTC Deep-Sleep Home Hub (`TRMNL` / Home Assistant Frame)</span>
* **Concept:** Mount the Kindle wirelessly on a wall, desk stand, or refrigerator. It wakes from deep suspend on a `15–60 min` schedule, fetches a pre-rendered `1072 x 1448` PNG over Wi-Fi, updates via `FBInk`, and immediately drops Wi-Fi + returns to suspend.
* **Ecosystem Options:**
  * **Home Assistant:** Run `sibbl/hass-lovelace-kindle-screensaver` (Docker) to snapshot any Lovelace view into e-ink-tuned grayscale PNGs.
  * **Custom Python / TRMNL-Style Backend:** Serve a single static `/dash.png` from `host` or a Raspberry Pi combining indoor/outdoor weather, Google/CalDAV calendar agenda, solar/power usage, transit alerts, or air quality.

### <span style="color: #81A1C1;">Example 3: Interactive Capacitive-Touch Control Pad (Zero Browser Overhead)</span>
* **Concept:** Instead of fighting the outdated 2015 Kindle web browser, stop `lab126_gui`, render a 2x4 or 3x4 grid of high-contrast vector buttons via `FBInk`, and read `/dev/input/event*` coordinates directly in a background daemon.
* **User Experience:**
  - Tapping a tile flashes an instant `~150 ms` `DU`-mode box invert for tactile confirmation and fires an HTTP POST / MQTT message (`lights/office/toggle`, `nas/scrub`, `ac/preset`, `scene/movie`, `host/trigger_backup`).
  - Optional frontlight pulse: blink the `PW3` frontlight gently when a NAS disk warning or build-finished notification arrives at night.

### <span style="color: #81A1C1;">Example 4: Eye-Strain-Free Linux Terminal & `tmux` Log Monitor (`kterm`)</span>
* **Concept:** Install **`kterm`** (native `PW3` GTK/Matchbox terminal emulator with optional on-screen keyboard) and SSH straight into `host` (`192.168.15.201` or LAN) attached to a shared `tmux` session.
* **Best Use:** Quietly watching `journalctl -f`, Vivado synthesis logs, audio soak tests, or `htop` on a crisp paper-like `300 PPI` display next to your main monitor.

### <span style="color: #81A1C1;">Example 5: Dual-Mode Academic Paper & E-Book Powerhouse (`KOReader`)</span>
* **Concept:** Jailbreaking never forces a permanent sacrifice of reading capabilities. Install **`KOReader`** (`;kpm install koreader` or `MRPI`) alongside dashboard scripts and switch modes with one tap in `KUAL`.
* **Why `KOReader` Beats Stock:** Hardware-accelerated multi-column PDF cropping/reflow for IEEE/arXiv papers, native EPUB/CBZ/DJVU support, wireless Calibre/Syncthing sync, custom gesture zones, and night-mode frontlight control down to true `0`.

### <span style="color: #81A1C1;">Example 6: Custom 3D-Printed Enclosure / Dock (`learn_AI_CAD_design` Synergy)</span>
* **Concept:** Measure the `PW3` bezel + recessed Micro-USB port and generate a parametric **`build123d`** desk stand or VESA/magnetic wall bezel in `learn_AI_CAD_design` (with hidden right-angle Micro-USB cable routing so the `PW3` looks like a purpose-built industrial appliance).

---

## <span style="color: #88C0D0;">**4. Hardware Guardrails & Real-World Limits**</span>

1. **2015 WebKit Engine (`com.lab126.browser`):** Lacks modern ES6+/CSS Grid/Flexbox features—native Home Assistant Lovelace cards or React dashboards fail or crawl locally. **Rule:** Render PNGs server-side or serve minimal ES5 HTML/SVG if a browser mode is ever used.
2. **`2.4 GHz`-Only `802.11n` Wi-Fi:** Does not see `5 GHz`-only SSIDs; ensure your LAN/IoT SSID broadcasts on `2.4 GHz` (or use `g_ether` USB networking).
3. **Old `glibc` / Kernel `3.0.35` ABI:** Modern Ubuntu dynamic `armhf` binaries will fail with `GLIBC_2.xx not found`. **Rule:** Compile static `ARMv7` binaries (Go `GOARCH=arm GOARM=7 CGO_ENABLED=0`, static C/Rust `musl`), use NiLuJe's toolchain/Python builds, or run inside an **Alpine Linux `armhf` chroot**.
4. **E-Ink Image Retention:** Leaving a partial-updated widget running for hours without a full refresh builds ghosting. **Rule:** Force `FBInk` full flash (`-f`) every 10–20 partial updates (or every 15 minutes).
5. **OTA & Factory Reset Safety:** Never factory-reset or install an Amazon `.bin` update while `renameotabin` is active without running **`Restore`** inside `KUAL` -> `renameotabin` first.

---

## <span style="color: #88C0D0;">**5. Recommended Next Alignment Choices**</span>

Before drafting `blueprints/overall.md` and `blueprints/jailbreak_and_toolchain/phase_1.md` (`DIR-PLAN-001`), align on two questions:

1. **Stage 1 Immediate Safety & Jailbreak Go-Ahead:** Confirm we should back up `/media/$USER/Kindle/documents/` to `host`, delete `update.bin.tmp.partial`, and verify Amazon account registration status (`WinterBreak` vs `WatchThis` fallback).
2. **Primary Target Application Priority:** Which build should follow Stage 1 first?
   - **Option A (`usb_nas_monitor`):** Single-cable USB-Ethernet monitor plugged into `host` or your NAS (fastest, zero battery concern, great for telemetry/logs).
   - **Option B (`wifi_rtc_home_hub`):** Cordless Wi-Fi + RTC deep-sleep frame (weather, calendar, Home Assistant / NAS summary).
   - **Option C (`touch_control_pad`):** Always-on interactive `FBInk` + raw touch pad driving Home Assistant / lab scripts via MQTT/webhooks.

---

## <span style="color: #88C0D0;">**6. Cross-References**</span>

* **Repository Dashboard:** [readme.md](../../readme.md)
* **Immutable Project Diary:** [diary.md](../diary.md)
* **Hardware Audit & Jailbreak SOP:** [device_audit_and_jailbreak_process.md](device_audit_and_jailbreak_process.md)
