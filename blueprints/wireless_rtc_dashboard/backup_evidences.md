# Stage 3 (`wireless_rtc_dashboard`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`../../dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `wireless_rtc_dashboard`  
> **Status**: Pending Implementation (`2026-11-30 20:10 PST`)

---

## Phase 1 Evidences (`phase_1.md`)

### Step 3.1: Top-Bar [SYNC] Hitbox & gs65 LAN HTTP Frame/Layout Server
- **Phase**: [phase_1.md#step-31-top-bar-sync-hitbox--gs65-lan-http-framelayout-server](phase_1.md#step-31-top-bar-sync-hitbox--gs65-lan-http-framelayout-server)
- **Completed**: Pending
- **Status**: PENDING

#### 1. Verification Objective
Confirm `render_dashboard.py` adds the `[SYNC]` (`force_refresh`) top-bar touch button cleanly across `PORTRAIT`, `LAND-R`, and `LAND-L` (`>= 24 px` font floor intact), and confirm `http_frame_server.py` serves `/frame.png` (`?force=0|1` + battery query overrides) and `/layout.json` framebuffer hitboxes.

#### 2. Quantitative Results & Logs
*Pending execution of `python3 sw/subprojects/wireless_rtc_dashboard/http_frame_server.py --self-test`.*

---

### Step 3.2: Autonomous On-Kindle Lua Cordless Touch & 5-Min Auto-Refresh Client (Mode 3B)
- **Phase**: [phase_1.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b](phase_1.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b)
- **Completed**: Pending
- **Status**: PENDING

#### 1. Verification Objective
Confirm `wireless_client.lua` (`Lua 5.1.4`) runs locally on `PW3`, defaults to `PORTRAIT` (`1072 x 1448`) and `300 s` (`5 min`) auto-pull over `wlan0`, enforces `bl_power=4`, and executes `1`-tap `[SYNC]` (`?force=1`), `< PREV`/`NEXT >`, `1/3`, `<> PORT`, and `RDR` actions against `gs65:8765`.

#### 2. Quantitative Results & Logs
*Pending execution of `python3 sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py --check-lua`.*

---

### Step 3.3: MAX77696 5-Min RTC Deep-Sleep Pull Loop & Power-Button Touch Window (Mode 3A)
- **Phase**: [phase_1.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a](phase_1.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a)
- **Completed**: Pending
- **Status**: PENDING

#### 1. Verification Objective
Confirm `rtc_pull_loop.sh` arms and clears `/sys/class/rtc/rtc1/wakealarm` (`300 s` default), pulls `PORTRAIT` PNGs with `bl_power=4`, and branches into the `20 s` interactive `wireless_client.lua` touch window upon early power-button wake.

#### 2. Quantitative Results & Logs
*Pending execution of `python3 sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py --check-rtc`.*

---

### Step 3.4: Unplugged 2.4 GHz Wi-Fi Hardware Verification & Live Tap Sign-Off
- **Phase**: [phase_1.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off](phase_1.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off)
- **Completed**: Pending
- **Status**: PENDING

#### 1. Verification Objective
Confirm physically unplugged `PW3` operation in `PORTRAIT` mode over `2.4 GHz` Wi-Fi: `1`-tap `[SYNC]` on-demand refresh, page/carousel/orientation taps, `5 min` auto-refresh, and unplugged battery SoC/voltage/mA logging.

#### 2. Quantitative Results & Logs
*Pending unplugged physical hardware sign-off.*
