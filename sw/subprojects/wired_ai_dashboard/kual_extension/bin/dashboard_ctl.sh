#!/bin/sh
# Manage Kindle PW3 AI Workstation Dashboard state, wired/wireless modes, and UI pause/resume.

EXT_DIR="/mnt/us/extensions/ai_dashboard"
STATE_FILE="$EXT_DIR/state.json"
PREV_FL_FILE="/var/tmp/ai_dashboard_prev_fl"
WIRELESS_PID_FILE="/var/tmp/ai_dashboard_wireless.pid"
WIRELESS_LOG="/var/tmp/ai_dashboard_wireless.log"
FBINK_BIN="/mnt/us/usbnet/bin/fbink"
[ -x "$FBINK_BIN" ] || FBINK_BIN="/mnt/us/libkh/bin/fbink"

signal_reader_procs() {
    sig="$1"
    for comm_path in /proc/[0-9]*/comm; do
        [ -r "$comm_path" ] || continue
        read -r cname < "$comm_path" 2>/dev/null || continue
        case "$cname" in
            cvm|awesome|pillowd)
                tmp="${comm_path#/proc/}"
                pid="${tmp%/comm}"
                kill "-$sig" "$pid" 2>/dev/null || true
                ;;
        esac
    done
}

stop_wireless_daemons() {
    echo 0 > /sys/class/rtc/rtc1/wakealarm 2>/dev/null || true
    if [ -f "$WIRELESS_PID_FILE" ]; then
        read -r wpid < "$WIRELESS_PID_FILE" 2>/dev/null || wpid=""
        [ -n "$wpid" ] && kill "$wpid" 2>/dev/null || true
        rm -f "$WIRELESS_PID_FILE"
    fi
    for pfile in /var/tmp/ai_dashboard_pty/evtest.pid /var/tmp/ai_dashboard_pty/tick.pid /var/tmp/ai_dashboard_pty/inner_sh.pid; do
        if [ -f "$pfile" ]; then
            read -r cpid < "$pfile" 2>/dev/null || cpid=""
            [ -n "$cpid" ] && kill "$cpid" 2>/dev/null || true
            rm -f "$pfile"
        fi
    done
    /usr/bin/pkill -f 'wireless_client\.lua|rtc_pull_loop\.sh|ev_pty_stream\.sh' 2>/dev/null || true
}

prepare_dashboard_display() {
    pstate=$(lipc-get-prop com.lab126.powerd state 2>/dev/null || echo "active")
    if [ "$pstate" != "active" ] && [ -x /usr/bin/powerd_test ]; then
        /usr/bin/powerd_test -p >/dev/null 2>&1 || true
        sleep 1
    fi
    if [ ! -f "$PREV_FL_FILE" ]; then
        lipc-get-prop com.lab126.powerd flIntensity > "$PREV_FL_FILE" 2>/dev/null || true
    fi
    lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1 || true
    lipc-set-prop com.lab126.powerd flIntensity 0 >/dev/null 2>&1 || true
    echo 0 > /sys/class/backlight/max77696-bl/brightness 2>/dev/null || true
    echo 4 > /sys/class/backlight/max77696-bl/bl_power 2>/dev/null || true
    signal_reader_procs STOP
}

read_saved_orient() {
    if [ -f "$STATE_FILE" ]; then
        sed -n 's/.*"orientation"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$STATE_FILE" | head -n 1
    fi
}

write_state() {
    mode="$1"
    orient="$2"
    mkdir -p "$EXT_DIR"
    printf '{"mode":"%s","orientation":"%s","updated":%s}\n' \
        "$mode" "$orient" "$(date +%s)" > "$STATE_FILE"
}

cmd="${1:-status}"
arg2="${2:-}"

case "$cmd" in
    start)
        orient="$arg2"
        [ -n "$orient" ] || orient=$(read_saved_orient)
        [ -n "$orient" ] || orient="land_r"
        stop_wireless_daemons
        prepare_dashboard_display
        write_state "wired" "$orient"
        ;;
    start_wireless_touch)
        orient="${arg2:-portrait}"
        stop_wireless_daemons
        prepare_dashboard_display
        write_state "wireless_touch" "$orient"
        nohup /usr/bin/lua "$EXT_DIR/bin/wireless_client.lua" --orient "$orient" \
            </dev/null >>"$WIRELESS_LOG" 2>&1 &
        echo "$!" > "$WIRELESS_PID_FILE"
        ;;
    start_wireless_rtc)
        orient="${arg2:-portrait}"
        stop_wireless_daemons
        prepare_dashboard_display
        write_state "wireless_rtc" "$orient"
        nohup "$EXT_DIR/bin/rtc_pull_loop.sh" --orient "$orient" \
            </dev/null >>"$WIRELESS_LOG" 2>&1 &
        echo "$!" > "$WIRELESS_PID_FILE"
        ;;
    stop)
        signal_reader_procs CONT
        lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1 || true
        if [ "$arg2" != "--from-client" ]; then
            stop_wireless_daemons
        else
            echo 0 > /sys/class/rtc/rtc1/wakealarm 2>/dev/null || true
            rm -f "$WIRELESS_PID_FILE"
        fi
        orient=$(read_saved_orient)
        [ -n "$orient" ] || orient="portrait"
        if [ -f "$PREV_FL_FILE" ]; then
            prev_fl=$(cat "$PREV_FL_FILE" 2>/dev/null | tr -dc '0-9')
            if [ -n "$prev_fl" ] && [ "$prev_fl" -gt 0 ]; then
                echo 0 > /sys/class/backlight/max77696-bl/bl_power 2>/dev/null || true
                lipc-set-prop com.lab126.powerd flIntensity "$prev_fl" >/dev/null 2>&1 || true
            else
                echo 0 > /sys/class/backlight/max77696-bl/brightness 2>/dev/null || true
                echo 4 > /sys/class/backlight/max77696-bl/bl_power 2>/dev/null || true
            fi
            rm -f "$PREV_FL_FILE"
        fi
        write_state "reader" "$orient"
        if [ -x "$FBINK_BIN" ]; then
            "$FBINK_BIN" -q -c -f >/dev/null 2>&1 || true
        fi
        lipc-set-prop com.lab126.appmgrd start app://com.lab126.booklet.home >/dev/null 2>&1 || true
        ;;
    orient)
        orient="${arg2:-portrait}"
        write_state "wired" "$orient"
        ;;
    status)
        pstate=$(lipc-get-prop com.lab126.powerd state 2>/dev/null || echo "?")
        pss=$(lipc-get-prop com.lab126.powerd preventScreenSaver 2>/dev/null || echo "?")
        fl=$(lipc-get-prop com.lab126.powerd flIntensity 2>/dev/null || echo "?")
        printf 'powerd=%s preventScreenSaver=%s flIntensity=%s\n' "$pstate" "$pss" "$fl"
        for comm_path in /proc/[0-9]*/comm; do
            [ -r "$comm_path" ] || continue
            cname=$(cat "$comm_path" 2>/dev/null || true)
            case "$cname" in
                cvm|awesome|pillowd)
                    pid=$(echo "$comm_path" | cut -d/ -f3)
                    pstat=$(cut -d' ' -f3 "/proc/$pid/stat" 2>/dev/null || echo "?")
                    printf 'proc=%s pid=%s stat=%s\n' "$cname" "$pid" "$pstat"
                    ;;
            esac
        done
        [ -f "$STATE_FILE" ] && cat "$STATE_FILE"
        ;;
    *)
        echo "Usage: $0 {start|start_wireless_touch|start_wireless_rtc|stop|orient|status} [portrait|land_r|land_l]" >&2
        exit 2
        ;;
esac
