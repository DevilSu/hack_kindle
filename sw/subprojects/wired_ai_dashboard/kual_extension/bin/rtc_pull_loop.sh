#!/bin/sh
# Stage 3 Mode 3A: MAX77696 rtc1/wakealarm 5-min (300 s) PORTRAIT deep-sleep pull loop
# with 20 s interactive Lua touch window ([SYNC] / paging / [RDR]) on early power-button wake.

EXT_DIR="/mnt/us/extensions/ai_dashboard"
CONF_FILE="$EXT_DIR/wireless_endpoint.conf"
CTL_BIN="$EXT_DIR/bin/dashboard_ctl.sh"
LUA_CLIENT="$EXT_DIR/bin/wireless_client.lua"
CURL_BIN="/usr/bin/curl"
[ -x "$CURL_BIN" ] || CURL_BIN="/mnt/us/usbnet/bin/curl"
FBINK_BIN="/mnt/us/usbnet/bin/fbink"
[ -x "$FBINK_BIN" ] || FBINK_BIN="/mnt/us/libkh/bin/fbink"

RTC_DEV="/sys/class/rtc/rtc1"
BATT_DIR="/sys/class/power_supply/max77696-battery"
BL_DIR="/sys/class/backlight/max77696-bl"
STOP_SENTINEL="/mnt/us/STOP_DASHBOARD"
FRAME_TMP="/var/tmp/ai_dashboard_rtc.png"
RTC_UI_STATE="/var/tmp/ai_dashboard_rtc_ui.state"

SERVER_URL=""
DEFAULT_ORIENT="portrait"
REFRESH_SEC="300"
GC16_EVERY="12"
WINDOW_SEC="20"

[ -f "$CONF_FILE" ] && . "$CONF_FILE"

ORIENT="${DEFAULT_ORIENT:-portrait}"
PAGE=0
CAROUSEL=0
VERIFY_MODE=0
REPLAY_FILE=""

while [ $# -gt 0 ]; do
    case "$1" in
        --orient)
            ORIENT="$2"
            shift 2
            ;;
        --interval)
            REFRESH_SEC="$2"
            shift 2
            ;;
        --window-sec)
            WINDOW_SEC="$2"
            shift 2
            ;;
        --verify-rtc)
            VERIFY_MODE=1
            shift
            ;;
        --replay-file)
            REPLAY_FILE="$2"
            shift 2
            ;;
        *)
            shift
            ;;
    esac
done

case "$ORIENT" in
    portrait|land_r|land_l) ;;
    *) ORIENT="portrait" ;;
esac

enforce_bl_off() {
    echo 0 > "$BL_DIR/brightness" 2>/dev/null || true
    echo 4 > "$BL_DIR/bl_power" 2>/dev/null || true
}

clear_rtc_alarm() {
    echo 0 > "$RTC_DEV/wakealarm" 2>/dev/null || true
}

log_rtc() {
    printf '[rtc-loop %s] %s\n' "$(date +%H:%M:%S)" "$1"
}

STOP_CLEAN_HANDLED=0
cleanup_rtc() {
    clear_rtc_alarm
    enforce_bl_off
    if [ "$VERIFY_MODE" -eq 0 ] && [ "$STOP_CLEAN_HANDLED" -eq 0 ]; then
        STOP_CLEAN_HANDLED=1
        "$CTL_BIN" stop --from-client >/dev/null 2>&1 || true
    fi
}
trap cleanup_rtc EXIT HUP INT TERM

wait_for_wifi() {
    tries=0
    if ! ifconfig wlan0 2>/dev/null | grep -q 'inet addr'; then
        lipc-set-prop com.lab126.wifid enable 1 >/dev/null 2>&1 || true
    fi
    while [ "$tries" -lt 24 ]; do
        if ifconfig wlan0 2>/dev/null | grep -q 'inet addr'; then
            return 0
        fi
        sleep 0.5
        tries=$((tries + 1))
    done
    return 1
}

load_ui_state() {
    if [ -f "$RTC_UI_STATE" ]; then
        s_orient=$(sed -n 's/^ORIENT=//p' "$RTC_UI_STATE" | head -n 1)
        s_page=$(sed -n 's/^PAGE=//p' "$RTC_UI_STATE" | head -n 1)
        s_car=$(sed -n 's/^CAROUSEL=//p' "$RTC_UI_STATE" | head -n 1)
        [ -n "$s_orient" ] && ORIENT="$s_orient"
        [ -n "$s_page" ] && PAGE="$s_page"
        [ -n "$s_car" ] && CAROUSEL="$s_car"
    fi
}

PULL_COUNT=0
pull_rtc_frame() {
    force_flag="${1:-0}"
    enforce_bl_off
    if ! wait_for_wifi; then
        log_rtc "wlan0 not ready within 12s; retaining current e-ink frame"
        return 1
    fi
    cap=$(cat "$BATT_DIR/capacity" 2>/dev/null || echo "")
    volt=$(cat "$BATT_DIR/voltage_now" 2>/dev/null || echo "")
    curr=$(cat "$BATT_DIR/current_now" 2>/dev/null || cat "$BATT_DIR/current_avg" 2>/dev/null || echo "")
    url="${SERVER_URL}/frame.png?orient=${ORIENT}&page=${PAGE}&carousel=${CAROUSEL}&force=${force_flag}&batt_pct=${cap}&batt_v=${volt}&curr_ma=${curr}&mode=3a_rtc"

    if "$CURL_BIN" -fsS --connect-timeout 4 --max-time 12 -o "${FRAME_TMP}.part" "$url" 2>/dev/null; then
        fsize=$(wc -c < "${FRAME_TMP}.part" 2>/dev/null | tr -dc '0-9')
        if [ -n "$fsize" ] && [ "$fsize" -gt 1024 ]; then
            mv "${FRAME_TMP}.part" "$FRAME_TMP"
            if [ $((PULL_COUNT % GC16_EVERY)) -eq 0 ]; then
                "$FBINK_BIN" -q -c -f -g "file=$FRAME_TMP" >/dev/null 2>&1 || true
                wf="GC16"
            else
                "$FBINK_BIN" -q -f -g "file=$FRAME_TMP" >/dev/null 2>&1 || true
                wf="GL16"
            fi
            PULL_COUNT=$((PULL_COUNT + 1))
            enforce_bl_off
            log_rtc "pulled orient=$ORIENT page=$PAGE carousel=$CAROUSEL wf=$wf bytes=$fsize"
            return 0
        fi
    fi
    rm -f "${FRAME_TMP}.part"
    enforce_bl_off
    log_rtc "HTTP pull failed; retaining current frame"
    return 1
}

run_early_wake_window() {
    pstate=$(lipc-get-prop com.lab126.powerd state 2>/dev/null || echo "active")
    if [ "$pstate" != "active" ] && [ -x /usr/bin/powerd_test ]; then
        /usr/bin/powerd_test -p >/dev/null 2>&1 || true
        sleep 0.6
    fi
    lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1 || true
    enforce_bl_off

    if [ -n "$REPLAY_FILE" ]; then
        /usr/bin/lua "$LUA_CLIENT" \
            --orient "$ORIENT" --page "$PAGE" --carousel "$CAROUSEL" \
            --window-sec "$WINDOW_SEC" --state-out "$RTC_UI_STATE" \
            --skip-initial-pull --replay-file "$REPLAY_FILE"
        rc=$?
    else
        /usr/bin/lua "$LUA_CLIENT" \
            --orient "$ORIENT" --page "$PAGE" --carousel "$CAROUSEL" \
            --window-sec "$WINDOW_SEC" --state-out "$RTC_UI_STATE" \
            --skip-initial-pull
        rc=$?
    fi
    load_ui_state
    return "$rc"
}

# Step 3.3 deterministic hardware verification mode (no mem suspend required)
if [ "$VERIFY_MODE" -eq 1 ]; then
    clear_rtc_alarm
    now_ep=$(cat "$RTC_DEV/since_epoch")
    target_ep=$((now_ep + REFRESH_SEC))
    echo "$target_ep" > "$RTC_DEV/wakealarm"
    armed_ep=$(cat "$RTC_DEV/wakealarm" 2>/dev/null | tr -dc '0-9')
    clear_rtc_alarm
    cleared_ep=$(cat "$RTC_DEV/wakealarm" 2>/dev/null | tr -dc '0-9')
    printf 'RTC_VERIFY now=%s target=%s armed=%s cleared=%s\n' "$now_ep" "$target_ep" "$armed_ep" "${cleared_ep:-empty}"
    if [ "$armed_ep" != "$target_ep" ] || [ -n "$cleared_ep" ]; then
        exit 3
    fi

    pull_rtc_frame 0 || exit 4
    bl_actual=$(cat "$BL_DIR/actual_brightness" 2>/dev/null || echo "?")
    bl_pow=$(cat "$BL_DIR/bl_power" 2>/dev/null || echo "?")
    printf 'BL_VERIFY actual=%s bl_power=%s\n' "$bl_actual" "$bl_pow"

    # Simulate early power-button wake (t_wake < t_target - 5)
    sim_wake=$((target_ep - 120))
    if [ "$sim_wake" -lt $((target_ep - 5)) ]; then
        printf 'EARLY_WAKE_BRANCH=taken sim_wake=%s target=%s\n' "$sim_wake" "$target_ep"
        if [ -n "$REPLAY_FILE" ]; then
            run_early_wake_window
            wrc=$?
            printf 'EARLY_WAKE_WINDOW_EXIT=%s\n' "$wrc"
        fi
    fi
    exit 0
fi

# Production Mode 3A cordless loop
printf 'ORIENT=%s\nPAGE=0\nCAROUSEL=0\n' "$ORIENT" > "$RTC_UI_STATE"

while true; do
    if [ -f "$STOP_SENTINEL" ]; then
        rm -f "$STOP_SENTINEL"
        STOP_CLEAN_HANDLED=1
        "$CTL_BIN" stop --from-client >/dev/null 2>&1 || true
        exit 0
    fi

    pull_rtc_frame 0

    clear_rtc_alarm
    t_sleep=$(cat "$RTC_DEV/since_epoch")
    t_target=$((t_sleep + REFRESH_SEC))
    echo "$t_target" > "$RTC_DEV/wakealarm" 2>/dev/null || true

    # Allow kernel suspend while Reader UI remains SIGSTOPped
    lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1 || true
    enforce_bl_off
    sync
    echo mem > /sys/power/state 2>/dev/null || sleep "$REFRESH_SEC"

    # Immediate zero-glow guard upon resume
    enforce_bl_off
    t_wake=$(cat "$RTC_DEV/since_epoch")
    clear_rtc_alarm

    if [ -f "$STOP_SENTINEL" ]; then
        rm -f "$STOP_SENTINEL"
        STOP_CLEAN_HANDLED=1
        "$CTL_BIN" stop --from-client >/dev/null 2>&1 || true
        exit 0
    fi

    if [ "$t_wake" -lt $((t_target - 5)) ]; then
        log_rtc "early power-button wake (t_wake=$t_wake < $((t_target - 5))) -> opening ${WINDOW_SEC}s touch window"
        run_early_wake_window
        wrc=$?
        if [ "$wrc" -eq 42 ]; then
            log_rtc "RDR tapped in wake window -> exiting to Kindle Reader"
            STOP_CLEAN_HANDLED=1
            "$CTL_BIN" stop --from-client >/dev/null 2>&1 || true
            exit 0
        fi
    fi
done
