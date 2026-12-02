#!/bin/sh
# Unbuffered PTY wrapper around evtest --grab + periodic epoch heartbeat for Lua 5.1.4.
# Invoked either directly (spawning /usr/bin/script -q -f /dev/null) or as SHELL inside script.

EXT_DIR="/mnt/us/extensions/ai_dashboard"
SELF="$EXT_DIR/bin/ev_pty_stream.sh"
EVTEST="/mnt/us/usbnet/bin/evtest"
TOUCH_DEV="/dev/input/event1"
TICK_SEC="${AI_DASH_TICK_SEC:-5}"
PID_DIR="/var/tmp/ai_dashboard_pty"

if [ "${AI_DASH_IN_PTY:-0}" != "1" ]; then
    mkdir -p "$PID_DIR"
    export AI_DASH_IN_PTY=1
    export AI_DASH_TICK_SEC="$TICK_SEC"
    exec env SHELL="$SELF" /usr/bin/script -q -f /dev/null </dev/null
fi

mkdir -p "$PID_DIR"
echo "$$" > "$PID_DIR/inner_sh.pid"

(
    while sleep "$TICK_SEC"; do
        printf '__HEARTBEAT__ %s\n' "$(date +%s)"
    done
) &
TICK_PID=$!
echo "$TICK_PID" > "$PID_DIR/tick.pid"

cleanup_inner() {
    kill "$TICK_PID" 2>/dev/null || true
    [ -n "$EV_PID" ] && kill "$EV_PID" 2>/dev/null || true
}
trap cleanup_inner EXIT HUP INT TERM

"$EVTEST" --grab "$TOUCH_DEV" &
EV_PID=$!
echo "$EV_PID" > "$PID_DIR/evtest.pid"
wait "$EV_PID" 2>/dev/null || true
