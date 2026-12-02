# Stage 3 (`wireless_rtc_dashboard`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`../../dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `wireless_rtc_dashboard`  
> **Status**: **COMPLETED & VERIFIED (`4/4` Steps PASSED — `2026-12-01 19:26:20 PST`)**

---

## Phase 1 Evidences (`phase_1.md`)

### Step 3.1: Top-Bar [SYNC] Hitbox & host LAN HTTP Frame/Layout Server
- **Phase**: [phase_1.md#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server](phase_1.md#step-31-top-bar-sync-hitbox--host-lan-http-framelayout-server)
- **Completed**: `2026-11-30 20:40:00 PST`
- **Status**: **VERIFIED PASS**

#### 1. Verification Objective
Confirm `render_dashboard.py` adds the `[SYNC]` (`force_refresh`) top-bar touch button cleanly across `PORTRAIT`, `LAND-R`, and `LAND-L` (`>= 24 px` font floor intact, `0` overlapping hitboxes), and confirm `http_frame_server.py` serves `/frame.png` (`?force=0|1` + battery query overrides) and `/layout.json` framebuffer hitboxes under the `< 60 ms` cached latency budget.

#### 2. Quantitative Results & Logs
- **Renderer + Hitbox Non-Overlap Self-Test (`render_dashboard.py --self-test`)**:
  - `72/72` logical <-> physical framebuffer `(0..1071, 0..1447)` round-trip assertions passed across `land_r`, `land_l`, and `portrait` (`3` carousel slides each).
  - Strict pairwise non-overlap assertion caught and resolved a `4 px` divider overlap between `carousel_prev` (`x1 = bx0 + 72`) and `carousel_next` (`x0 = bx0 + 68` -> adjusted to `bx0 + 74`).
  - Exported updated samples: `hw/subprojects/wired_ai_dashboard/xl1_{land_r,portrait}_verified.png`.
- **LAN HTTP Frame & Layout Server Self-Test (`http_frame_server.py --self-test`)**:
  ```json
  {
    "status": "VERIFIED PASS",
    "default_orientation": "portrait",
    "refresh_interval_sec": 300,
    "cached_warm_http_ms": 0.86,
    "cached_new_page_http_ms": 34.32,
    "force_sync_http_ms": 133.72,
    "snapshot_seq_progression": [1, 2],
    "sync_button_fb_center_portrait": [210, 37],
    "saved_samples": [
      "hw/subprojects/wireless_rtc_dashboard/portrait_sync_verified.png",
      "hw/subprojects/wireless_rtc_dashboard/land_r_sync_verified.png"
    ]
  }
  ```
- **Live Wired Hardware Regression Check (`push_daemon.py --verify-loop`)**:
  - `force_refresh` (`[SYNC]`) action verified (`gc16_push_sec = 0.299 s`, `gl16_push_sec = 0.288 s` on physical PW3 with `bl_power=4`).
- **Live Daemon Port Binding Finding (`0.0.0.0:8766`)**:
  - Binding `0.0.0.0:8765` on `host` detected sibling `learn_AI_CAD_design` (`sw/common/serve_3d.py --host 0.0.0.0 --port 8765`) already listening on TCP `8765`; updated `wireless_config.json` default port to `8766` (with `SO_REUSEADDR`) so both workstation services coexist cleanly on `0.0.0.0:8765` and `0.0.0.0:8766`.
- **Visual Inspection (`portrait_sync_verified.png` & `land_r_sync_verified.png`)**:
  - Top `74 px` bar cleanly separates `[RDR]` (`x=18..132`), `[SYNC]` (`x=146..274`, FB center `(210, 37)` in `PORTRAIT`), `"AI HUB"` / `"HOST // AI HUB"`, timestamp + battery badge, and `[<> PORT]` / `[<> LAND-R]` with zero text clipping; `LIVE: VITALS` renders wireless battery telemetry (`96% (4.12V)` / `MAX77696 Wi-Fi · -74mA`).

---

### Step 3.2: Autonomous On-Kindle Lua Cordless Touch & 5-Min Auto-Refresh Client (Mode 3B)
- **Phase**: [phase_1.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b](phase_1.md#step-32-autonomous-on-kindle-lua-cordless-touch--5-min-auto-refresh-client-mode-3b)
- **Completed**: `2026-12-01 18:21:06 PST`
- **Status**: **VERIFIED PASS**

#### 1. Verification Objective
Confirm `wireless_client.lua` (`Lua 5.1.4`) runs locally on `PW3` with unbuffered PTY touch capture (`ev_pty_stream.sh` via `/usr/bin/script -q -f /dev/null`), defaults to `PORTRAIT` (`1072 x 1448`) and `300 s` (`5 min`) auto-pull over `wlan0`, enforces `bl_power=4`, and executes `1`-tap `[SYNC]` (`?force=1`), `< PREV`/`NEXT >`, `1/3`, `<> PORT`, and `RDR` actions against `host:8766`.

#### 2. Quantitative Results & Logs
- **KUAL Wireless Bundle + Crash-Safe Trap Verification (`deploy_kual.py --verify`)**:
  - Deployed `8` files (`/mnt/us/extensions/ai_dashboard/{config.xml,menu.json,wireless_endpoint.conf}` + `bin/{dashboard_ctl.sh,touch_stream.sh,ev_pty_stream.sh,wireless_client.lua,rtc_pull_loop.sh}`).
  - Eliminated `/proc` shell subshell forks in `dashboard_ctl.sh` via POSIX parameter expansion + `/usr/bin/pkill`, cutting `stop` Reader UI resume latency from `0.65 s` down to **`0.16 s`**.
- **On-Kindle `Lua 5.1.4` Mode 3B Verification (`verify_wireless_modes.py --check-lua`)**:
  ```json
  {
    "step": "3.2_mode_3b_lua",
    "status": "VERIFIED PASS",
    "wlan_healthz_rtt_ms": 413.95,
    "five_frame_sequence_sec": 1.544,
    "snapshot_seq_before_after_sync": [1728, 1729],
    "backlight_sysfs": {"bl": 0, "actual": 0, "bl_power": 4},
    "verified_actions": [
      "wireless_start(portrait)",
      "force_refresh([SYNC])",
      "repo_next(2/7)",
      "side_flip(land_r)",
      "reader_exit(RDR)"
    ]
  }
  ```

---

### Step 3.3: MAX77696 5-Min RTC Deep-Sleep Pull Loop & Power-Button Touch Window (Mode 3A)
- **Phase**: [phase_1.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a](phase_1.md#step-33-max77696-5-min-rtc-deep-sleep-pull-loop--power-button-touch-window-mode-3a)
- **Completed**: `2026-12-01 18:21:06 PST`
- **Status**: **VERIFIED PASS**

#### 1. Verification Objective
Confirm `rtc_pull_loop.sh` arms and clears `/sys/class/rtc/rtc1/wakealarm` (`max77696-rtc.1`, `300 s` default), pulls `PORTRAIT` PNGs over `wlan0` with `bl_power=4`, and branches into the `20 s` interactive `wireless_client.lua` touch window upon early power-button wake (`t_wake < t_target - 5`).

#### 2. Quantitative Results & Logs
- **MAX77696 `rtc1` & Early-Wake Verification (`verify_wireless_modes.py --check-rtc`)**:
  ```json
  {
    "step": "3.3_mode_3a_rtc",
    "status": "VERIFIED PASS",
    "rtc_verify_elapsed_sec": 1.24,
    "residual_rtc1_wakealarm": "",
    "early_wake_sync_seq": [1729, 1730]
  }
  ```
- **LAN-Only Wi-Fi SSH Readiness (`Step 3.4` Prep)**:
  - Enabled `USE_WIFI="true"` and `USE_WIFI_SSHD_ONLY="true"` in `/mnt/us/usbnet/etc/config` plus `/usr/sbin/iptables` `wlan0` TCP `22` rule; verified `WIFI_SSH_OK` (`rc=0`) prior to USB disconnect.

---

### Step 3.4: Unplugged 2.4 GHz Wi-Fi Hardware Verification & Live Tap Sign-Off
- **Phase**: [phase_1.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off](phase_1.md#step-34-unplugged-24-ghz-wi-fi-hardware-verification--live-tap-sign-off)
- **Completed**: `2026-12-01 19:26:20 PST`
- **Status**: **VERIFIED PASS**

#### 1. Verification Objective
Confirm physically unplugged `PW3` operation in `PORTRAIT` mode over `2.4 GHz` Wi-Fi: `KUAL` cordless launch, `1`-tap `[SYNC]` on-demand refresh (`?force=1`), page/carousel/orientation taps, `bl_power=4` zero LED glow, and unplugged `MAX77696` battery SoC/voltage/mA logging.

#### 2. Quantitative Results & Logs
- **Over-the-Air Diagnosis & Fix of `PEKI` `KUAL.sh` Launch Race**:
  - Upon first unplugged tap of `KUAL`, `/var/log/messages` (inspected over `wlan0` Wi-Fi SSH) revealed `PEKI`'s `/mnt/us/documents/KUAL.sh` lacked a trailing `&` on `nohup sh -c 'sleep 1; lipc-set-prop com.lab126.appmgrd start app://com.mobileread.ixtab.kindlelauncher'`, blocking `shell_integration.launcher`'s `savecontext` timeout and triggering an `appmgrd` rollback (`BookletStateTransitionWarn: from=0,to=4` / `NullPointerException`).
  - Patched `/mnt/us/documents/KUAL.sh` over Wi-Fi (`sleep 2; ... </dev/null >/dev/null 2>&1 &`), purged stale `/var/tmp/KUAL.cache`, persisted both in `deploy_kual.py`, and verified `KualBooklet` entered `state:3` (`RUNNING`) cleanly.
- **Unplugged Physical Finger-Tap Trace (`/var/tmp/ai_dashboard_wireless.log` on `PW3`)**:
  ```text
  [wireless-lua 11:25:19] drew reason=wireless_start orient=portrait page=1/7 carousel=1/3 force=0 wf=GC16
  [wireless-lua 11:25:22] tap fb=(1030,33) orient=portrait -> action=side_flip
  [wireless-lua 11:25:22] drew reason=side_flip orient=land_r page=1/4 carousel=1/3 force=0 wf=GC16
  [wireless-lua 11:25:36] tap fb=(1033,205) orient=land_r -> action=force_refresh
  [wireless-lua 11:25:36] drew reason=sync_tap orient=land_r page=1/4 carousel=1/3 force=1 wf=GC16
  [wireless-lua 11:25:38] tap fb=(938,1392) orient=land_r -> action=repo_next
  [wireless-lua 11:25:38] drew reason=repo_next orient=land_r page=2/4 carousel=1/3 force=0 wf=GL16
  [wireless-lua 11:25:46] drew reason=repo_next orient=land_r page=4/4 carousel=1/3 force=0 wf=GL16
  [wireless-lua 11:25:56] drew reason=repo_prev orient=land_r page=2/4 carousel=1/3 force=0 wf=GL16
  [wireless-lua 11:26:05] drew reason=carousel_prev orient=land_r page=2/4 carousel=1/3 force=0 wf=GL16
  [wireless-lua 11:26:12] tap fb=(1010,65) orient=land_r -> action=reader_exit
  [wireless-lua 11:26:12] RDR tapped -> exiting wireless dashboard
  ```
- **Unplugged `MAX77696` Fuel-Gauge & Backlight Verification**:
  - `downloads/wireless_battery_log.jsonl`: `batt_pct = 98%`, `voltage_v = 4.14–4.15 V`, active Wi-Fi Touch-Ready current `-39.0 mA` to `-97.0 mA` (`~-55 mA` typical, `-265.0 mA` peak during simultaneous `wlan0` TX + e-ink waveform burst); `http_frame_server.py` render time `49.57–69.61 ms`.
  - `/sys/class/backlight/max77696-bl/{actual_brightness,bl_power}` confirmed at `0` / `4` (`0%` LED glow); signed off in person by DVS (`"yes it works!"`).
