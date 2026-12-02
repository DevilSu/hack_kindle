#!/bin/sh
# Crash-safe touch capture wrapper: grabs /dev/input/event1 and guarantees Reader UI resume on exit.

EXT_DIR="/mnt/us/extensions/ai_dashboard"
CTL="$EXT_DIR/bin/dashboard_ctl.sh"
EVTEST="/mnt/us/usbnet/bin/evtest"
TOUCH_DEV="/dev/input/event1"
ORIENT="${1:-land_r}"
EV_PID=""
CLEANED=0

cleanup() {
    [ "$CLEANED" -eq 1 ] && return
    CLEANED=1
    if [ -n "$EV_PID" ]; then
        kill "$EV_PID" 2>/dev/null || true
    fi
    "$CTL" stop >/dev/null 2>&1 || true
}

trap cleanup EXIT HUP INT TERM

"$CTL" start "$ORIENT" >/dev/null 2>&1
"$EVTEST" --grab "$TOUCH_DEV" &
EV_PID=$!
wait "$EV_PID" 2>/dev/null || true
