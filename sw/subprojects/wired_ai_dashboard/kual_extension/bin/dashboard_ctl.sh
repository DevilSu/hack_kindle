#!/bin/sh
# Manage Kindle PW3 AI Workstation Dashboard state, screensaver lock, and UI pause/resume.

EXT_DIR="/mnt/us/extensions/ai_dashboard"
STATE_FILE="$EXT_DIR/state.json"
PREV_FL_FILE="/var/tmp/ai_dashboard_prev_fl"
FBINK_BIN="/mnt/us/usbnet/bin/fbink"
[ -x "$FBINK_BIN" ] || FBINK_BIN="/mnt/us/libkh/bin/fbink"

signal_reader_procs() {
    sig="$1"
    for comm_path in /proc/[0-9]*/comm; do
        [ -r "$comm_path" ] || continue
        cname=$(cat "$comm_path" 2>/dev/null || true)
        case "$cname" in
            cvm|awesome|pillowd)
                pid=$(echo "$comm_path" | cut -d/ -f3)
                kill "-$sig" "$pid" 2>/dev/null || true
                ;;
        esac
    done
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
orient="${2:-}"
[ -n "$orient" ] || orient=$(read_saved_orient)
[ -n "$orient" ] || orient="land_r"

case "$cmd" in
    start)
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
        write_state "wired" "$orient"
        ;;
    stop)
        signal_reader_procs CONT
        lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1 || true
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
        echo "Usage: $0 {start|stop|orient|status} [land_r|land_l|portrait]" >&2
        exit 2
        ;;
esac
