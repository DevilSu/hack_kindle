# Stage 2 (`wired_ai_dashboard`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`../../dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `wired_ai_dashboard`  
> **Status**: Completed & Verified Across All Stage 2 Steps (`2026-11-30 19:00:22 PST`)

---

## Phase 1 Evidences (`phase_1.md`)

### Step 2.1: Shared Kindle SSH/FBInk Transport & Hardware Profile Extension
- **Phase**: [phase_1.md#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension](phase_1.md#step-21-shared-kindle-sshfbink-transport--hardware-profile-extension)
- **Completed**: 2026-11-29 21:05:07
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `hw/common/pw3_hardware_profile.json` and `sw/common/kindle_ssh.py` establish passwordless `BatchMode=yes` (`-F /dev/null` + `ControlMaster=auto`) SSH to `192.168.15.244`, verify `cyttsp4_mt` (`/dev/input/event1` + `/mnt/us/usbnet/bin/evtest`) capabilities, parse `max77696-battery` millivolt/SoC sysfs fields, and round-trip `flIntensity` without mutating permanent settings.

#### 2. Quantitative Results & Logs
Executed `python3 sw/common/kindle_ssh.py --self-test`:

```json
{
  "status": "VERIFIED PASS",
  "kindle_ip": "192.168.15.244",
  "ping_avg_ms": 0.334,
  "fbink": {
    "version": "v1.25.0-179-gacf31a3",
    "width": 1072,
    "height": 1448,
    "codename": "Muscat"
  },
  "touch_driver": "cyttsp4_mt",
  "battery": {
    "capacity_pct": 100,
    "voltage_v": 4.2,
    "status": "Full"
  },
  "true_off_backlight_sysfs": {
    "bl": 0,
    "actual": 0,
    "bl_power": 4
  },
  "restored_fl_intensity": 0
}
```

---

### Step 2.2: Host Telemetry, Quota Window & projects_with_AI Stage Collectors
- **Phase**: [phase_1.md#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors](phase_1.md#step-22-host-telemetry-quota-window--projects_with_ai-stage-collectors)
- **Completed**: 2026-11-29 21:09:12
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `collectors.py` deduplicates Antigravity profile roots by `(st_dev, st_ino)`, computes rolling `5 h` + `24 h` + cumulative token breakdowns across model tiers, extracts all `7` workspace blueprint repo stages (`readme.md` and `README.md`, handling both `Stage 0..N` and `Phase 1..N` schemas) and `diary.md` `Day X` badges sorted by recency, and queries `conversation_summaries.db` read-only (`?mode=ro`).

#### 2. Quantitative Results & Logs
Executed `python3 sw/subprojects/wired_ai_dashboard/collectors.py --self-test` (passing synthetic symlink/inode deduplication unit test + live workspace scan):

```json
{
  "status": "VERIFIED PASS",
  "captured_at": "21:09",
  "dedup_profiles_scanned": 2,
  "tokens_5h": 8315361,
  "tokens_24h": 9333548,
  "tokens_all": 22322749,
  "steps_all": 993,
  "reset_in": "00h 01m",
  "threads_count": 3,
  "daemons": {
    "telegram": "STANDBY",
    "tailscale": "UP (mesh)",
    "usb_ssh": "OK (0.3 ms)",
    "agy_daemons": "3 active"
  },
  "vitals": {
    "gs65_cpu": "Load 0.63 | 45C",
    "gs65_ram": "21% (6.4G)",
    "pw3_batt": "100% (USB)"
  }
}
```

---

### Step 2.3: Adaptive 300 PPI XL-1 Swiss Cockpit Renderer & Hitbox Registry
- **Phase**: [phase_1.md#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry](phase_1.md#step-23-adaptive-300-ppi-xl-1-swiss-cockpit-renderer--hitbox-registry)
- **Completed**: 2026-11-29 21:11:59
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `eink_canvas.py` and `render_dashboard.py` render crisp `>= 24 px` `XL-1` PNGs for `land_r`, `land_l`, and `portrait` across all project pages and carousel cards (`1/3..3/3`), verify forward/inverse touchscreen hitbox round-trip coordinates across all `6` interactive controls (`reader_exit`, `side_flip`, `repo_prev`, `repo_next`, `carousel_prev`, `carousel_next`), and visually inspect generated PNGs.

#### 2. Quantitative Results & Logs
Executed `python3 sw/subprojects/wired_ai_dashboard/render_dashboard.py --self-test`:

```json
{
  "status": "VERIFIED PASS",
  "roundtrip_hitbox_assertions": 63,
  "saved_samples": [
    "hw/subprojects/wired_ai_dashboard/xl1_land_r_verified.png",
    "hw/subprojects/wired_ai_dashboard/xl1_land_l_verified.png",
    "hw/subprojects/wired_ai_dashboard/xl1_portrait_verified.png"
  ]
}
```

---

### Step 2.4: Dual-Use KUAL Extension & Crash-Safe UI Pause / Touch Streamer
- **Phase**: [phase_1.md#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer](phase_1.md#step-24-dual-use-kual-extension--crash-safe-ui-pause--touch-streamer)
- **Completed**: 2026-11-29 21:17:07
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `/mnt/us/extensions/ai_dashboard/` deploys cleanly via `deploy_kual.py`, wakes `powerd` if in `screenSaver`, pauses `cvm`/`awesome`/`pillowd` with `SIGSTOP` (`stat=T`) + `EVIOCGRAB` (`/mnt/us/usbnet/bin/evtest --grab /dev/input/event1`) and sets `preventScreenSaver 1` + `flIntensity=0` on `start`, and recovers Kindle Reader UI cleanly via `SIGCONT` both on `stop` (`0.65 s`) and on forced SSH session kill.

#### 2. Quantitative Results & Logs
Executed `python3 sw/subprojects/wired_ai_dashboard/deploy_kual.py --verify`:

```json
{
  "status": "VERIFIED PASS",
  "deployed_files": [
    "/mnt/us/extensions/ai_dashboard/config.xml",
    "/mnt/us/extensions/ai_dashboard/menu.json",
    "/mnt/us/extensions/ai_dashboard/bin/dashboard_ctl.sh",
    "/mnt/us/extensions/ai_dashboard/bin/touch_stream.sh"
  ],
  "paused_states": {
    "awesome": "T",
    "pillowd": "T",
    "cvm": "T"
  },
  "resumed_states_after_stop": {
    "awesome": "D",
    "pillowd": "S",
    "cvm": "S"
  },
  "resumed_states_after_ssh_kill_trap": {
    "awesome": "D",
    "pillowd": "S",
    "cvm": "S"
  },
  "stop_resume_latency_sec": 0.65,
  "total_verify_sec": 6.056
}
```

---

### Step 2.5: Interactive Wired Push & Touch Loop Daemon & Live Hardware Sign-Off
- **Phase**: [phase_1.md#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off](phase_1.md#step-25-interactive-wired-push--touch-loop-daemon--live-hardware-sign-off)
- **Completed**: 2026-11-30 19:00:22
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm `push_daemon.py` decodes Linux Type-B Multi-Touch (`cyttsp4_mt`) events including repeated same-coordinate taps, pushes `GC16` / `GL16` frames over multiplexed USB SSH in `< 0.5 s`, executes live periodic `GL16` telemetry refreshes (`45 s` configured default), and responds cleanly to physical user finger taps (`RDR`, `<> SIDE`, `< PREV`, `NEXT >`, `< 1/3 ●○○ >`) on the Kindle PW3.

#### 2. Quantitative Results & Logs
Executed `python3 sw/subprojects/wired_ai_dashboard/push_daemon.py --verify-loop`, captured live physical user finger-tap telemetry across all `5` actions and all `3` orientations (`land_l -> portrait -> land_r -> land_l`), and verified periodic `GL16` refresh:

```json
{
  "status": "VERIFIED PASS",
  "mt_b_same_coord_taps_decoded": 2,
  "gc16_push_sec": 0.304,
  "gl16_push_sec": 0.288
}
```

Verified physical touchscreen tap trace on `PW3` (`0.170–0.230 s` response):

```text
[dashboard] starting wired interactive session (orient=land_l, refresh_sec=0.0)
[dashboard] drew reason=session_start orient=land_l page=1/4 carousel=1/3 waveform=GC16 dt=0.272s
[dashboard] tap fb=(54, 74) orient=land_l -> action=side_flip
[dashboard] drew reason=side_flip orient=portrait page=1/7 carousel=1/3 waveform=GC16 dt=0.17s
[dashboard] tap fb=(1026, 53) orient=portrait -> action=side_flip
[dashboard] drew reason=side_flip orient=land_r page=1/4 carousel=1/3 waveform=GC16 dt=0.23s
[dashboard] tap fb=(1032, 1266) orient=land_r -> action=side_flip
[dashboard] drew reason=side_flip orient=land_l page=1/4 carousel=1/3 waveform=GC16 dt=0.225s
[dashboard] tap fb=(140, 376) orient=land_l -> action=repo_prev
[dashboard] drew reason=repo_prev orient=land_l page=4/4 carousel=1/3 waveform=GL16 dt=0.201s
[dashboard] tap fb=(138, 359) orient=land_l -> action=repo_prev
[dashboard] drew reason=repo_prev orient=land_l page=3/4 carousel=1/3 waveform=GL16 dt=0.221s
[dashboard] tap fb=(136, 86) orient=land_l -> action=repo_next
[dashboard] drew reason=repo_next orient=land_l page=1/4 carousel=1/3 waveform=GL16 dt=0.226s
[dashboard] tap fb=(718, 944) orient=land_l -> action=carousel_next
[dashboard] drew reason=carousel_next orient=land_l page=1/4 carousel=2/3 waveform=GL16 dt=0.219s
[dashboard] tap fb=(719, 962) orient=land_l -> action=carousel_next
[dashboard] drew reason=carousel_next orient=land_l page=1/4 carousel=3/3 waveform=GL16 dt=0.219s
[dashboard] tap fb=(57, 1339) orient=land_l -> action=reader_exit
[dashboard] RDR tapped -> resuming Kindle Reader UI
[dashboard] Kindle is in Reader mode; watching state.json (tap KUAL -> AI Workstation Dashboard -> Start Wired to re-enter)...
```

Verified live periodic `GL16` auto-refresh tick (`2026-11-30 19:00:22 PST`):

```text
[dashboard] starting wired interactive session (orient=land_l, refresh_sec=6.0)
[dashboard] drew reason=session_start orient=land_l page=1/4 carousel=1/3 waveform=GC16 dt=0.273s
[dashboard] drew reason=periodic orient=land_l page=1/4 carousel=1/3 waveform=GL16 dt=0.258s
```
