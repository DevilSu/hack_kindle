# <span style="color: #88C0D0;">**Stage 3 Summary: Cordless Portrait Wi-Fi Dashboard, On-Demand [SYNC] & MAX77696 RTC**</span>

### <span style="color: #81A1C1;">**Filename:** `summary.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Subproject**</span> | `wireless_rtc_dashboard` (`Stage 3`) |
| <span style="color: #EBCB8B;">**Completed**</span> | `2026-12-01 19:26:20 PST` |
| <span style="color: #EBCB8B;">**Parent Plan / Phase**</span> | [overall.md](../overall.md) / [phase_1.md](phase_1.md) |
| <span style="color: #EBCB8B;">**Evidence Archive**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Completed & Verified (`4/4` Steps PASSED)**</span> |

---

## <span style="color: #88C0D0;">**1. Verified Architecture & Performance Benchmarks**</span>

| Subsystem / Metric | Verified Result (`2026-12-01`) | Implementation Module |
| :--- | :--- | :--- |
| **Default Cordless Posture & Cadence** | **`PORTRAIT` (`1072 x 1448`, `PG 1/7`)** default + **`5 min` (`300 s`)** auto-pull | [wireless_config.json](../../sw/subprojects/wireless_rtc_dashboard/wireless_config.json) |
| **Host LAN HTTP Frame & Layout Server** | `0.86 ms` warm / `34.32 ms` new-page cached HTTP; `133.72 ms` `?force=1` (`[SYNC]`) on `:8766` | [http_frame_server.py](../../sw/subprojects/wireless_rtc_dashboard/http_frame_server.py) |
| **Mode 3B (`Lua 5.1.4` Touch-Ready)** | `~0.38 s`/frame over `2.4 GHz` Wi-Fi (`5`-action sequence in `1.544 s`, unbuffered PTY `evtest`) | [wireless_client.lua](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/wireless_client.lua), [ev_pty_stream.sh](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/ev_pty_stream.sh) |
| **Mode 3A (`MAX77696` `rtc1` Deep-Sleep)** | `rtc1/wakealarm` `300 s` `mem` sleep + `20 s` power-button wake touch window (`1.24 s` verify) | [rtc_pull_loop.sh](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/rtc_pull_loop.sh) |
| **Unplugged `MAX77696` Power & Glow** | `98%` (`4.14–4.15 V`), `-39` to `-97 mA` active Wi-Fi Touch-Ready; `bl_power=4` (`actual=0` LED) | [verify_wireless_modes.py](../../sw/subprojects/wireless_rtc_dashboard/verify_wireless_modes.py) |
| **Zero-Fork Reader Resume & KUAL Fix** | `0.16 s` `SIGCONT` Reader resume; patched `PEKI` `KUAL.sh` background `&` + `KUAL.cache` purge | [dashboard_ctl.sh](../../sw/subprojects/wired_ai_dashboard/kual_extension/bin/dashboard_ctl.sh), [deploy_kual.py](../../sw/subprojects/wired_ai_dashboard/deploy_kual.py) |

---

## <span style="color: #88C0D0;">**2. Cordless Touchscreen Controls & KUAL Profiles**</span>

| On-Screen Button / KUAL Entry | Location | Verified Cordless Behavior |
| :--- | :--- | :--- |
| **`SYNC`** | Top header beside `RDR` (`128 x 54 px`) | Fires `GET /frame.png?...&force=1`, runs live `host` snapshot collection, resets `300 s` timer, and blits `GC16` |
| **`RDR`** | Top-left header (`114 x 54 px`) | Stops local `evtest --grab` PTY, clears `rtc1/wakealarm`, resumes Kindle Reader UI in `0.16 s` |
| **`<> PORT` / `LAND-R` / `LAND-L`** | Top-right header (`168 / 224 x 54 px`) | Fetches new `/layout.tsv?orient=<o>` hitboxes and redraws rotated layout via `GC16` in `< 1 s` |
| **`Start Wireless [Touch · 5m · Portrait]`** | `KUAL -> AI Workstation Dashboard` | Launches autonomous `Mode 3B` (`PORTRAIT`, `5 min` auto-refresh, instant `1`-tap `[SYNC]` & paging anytime) |
| **`Start Wireless [RTC Sleep · 5m · Portrait]`** | `KUAL -> AI Workstation Dashboard` | Launches `Mode 3A` (`300 s` `rtc1/wakealarm` `mem` sleep; bottom power button opens `20 s` touch window) |
