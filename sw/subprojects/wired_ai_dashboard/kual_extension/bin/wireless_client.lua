#!/usr/bin/lua
-- Stage 3 Autonomous On-Kindle Cordless Dashboard Client (Lua 5.1.4)
-- Supports Mode 3B (continuous Touch-Ready + 5-min auto-refresh in PORTRAIT)
-- and Mode 3A helper (--window-sec 20 interactive touch window on power-button wake).

local EXT_DIR = "/mnt/us/extensions/ai_dashboard"
local CONF_PATH = EXT_DIR .. "/wireless_endpoint.conf"
local CTL_BIN = EXT_DIR .. "/bin/dashboard_ctl.sh"
local PTY_STREAM_BIN = EXT_DIR .. "/bin/ev_pty_stream.sh"
local CURL_BIN = "/usr/bin/curl"
local FBINK_BIN = "/mnt/us/usbnet/bin/fbink"
local STOP_SENTINEL = "/mnt/us/STOP_DASHBOARD"
local FRAME_TMP = "/var/tmp/ai_dashboard_wifi.png"

local ORIENT_CYCLE = {
    portrait = "land_r",
    land_r = "land_l",
    land_l = "portrait",
}

local function file_exists(path)
    local f = io.open(path, "rb")
    if f then
        f:close()
        return true
    end
    return false
end

if not file_exists(FBINK_BIN) then
    FBINK_BIN = "/mnt/us/libkh/bin/fbink"
end
if not file_exists(CURL_BIN) then
    CURL_BIN = "/mnt/us/usbnet/bin/curl"
end

local function read_first_line(path)
    local f = io.open(path, "r")
    if not f then
        return nil
    end
    local line = f:read("*l")
    f:close()
    if not line then
        return nil
    end
    return (line:gsub("%s+$", ""))
end

local function write_text(path, text)
    local f = io.open(path, "w")
    if not f then
        return false
    end
    f:write(text)
    f:close()
    return true
end

local function log_msg(msg)
    io.stdout:write(string.format("[wireless-lua %s] %s\n", os.date("%H:%M:%S"), msg))
    io.stdout:flush()
end

local function enforce_backlight_off()
    write_text("/sys/class/backlight/max77696-bl/brightness", "0\n")
    write_text("/sys/class/backlight/max77696-bl/bl_power", "4\n")
end

local function load_endpoint_conf()
    local cfg = {
        SERVER_URL = "",
        DEFAULT_ORIENT = "portrait",
        REFRESH_SEC = "300",
        GC16_EVERY = "12",
        WINDOW_SEC = "20",
    }
    local f = io.open(CONF_PATH, "r")
    if not f then
        return cfg
    end
    for line in f:lines() do
        local k, v = line:match("^%s*([A-Z0-9_]+)%s*=%s*\"?(.-)\"?%s*$")
        if k and v and v ~= "" then
            cfg[k] = v
        end
    end
    f:close()
    return cfg
end

local conf = load_endpoint_conf()

local state = {
    server_url = conf.SERVER_URL,
    orient = conf.DEFAULT_ORIENT or "portrait",
    page = 0,
    total_pages = 7,
    carousel = 0,
    carousel_slides = 3,
    refresh_sec = tonumber(conf.REFRESH_SEC) or 300,
    gc16_every = tonumber(conf.GC16_EVERY) or 12,
    window_sec = 0,
    replay_file = nil,
    state_out = nil,
    skip_initial_pull = false,
    pulls_since_gc16 = 0,
    hitboxes = {},
}

-- Parse CLI flags
local i = 1
while i <= #arg do
    local a = arg[i]
    if a == "--server-url" and arg[i + 1] then
        state.server_url = arg[i + 1]
        i = i + 2
    elseif a == "--orient" and arg[i + 1] then
        state.orient = arg[i + 1]
        i = i + 2
    elseif a == "--page" and arg[i + 1] then
        state.page = tonumber(arg[i + 1]) or 0
        i = i + 2
    elseif a == "--carousel" and arg[i + 1] then
        state.carousel = tonumber(arg[i + 1]) or 0
        i = i + 2
    elseif a == "--interval" and arg[i + 1] then
        state.refresh_sec = tonumber(arg[i + 1]) or 300
        i = i + 2
    elseif a == "--window-sec" and arg[i + 1] then
        state.window_sec = tonumber(arg[i + 1]) or 0
        i = i + 2
    elseif a == "--replay-file" and arg[i + 1] then
        state.replay_file = arg[i + 1]
        i = i + 2
    elseif a == "--state-out" and arg[i + 1] then
        state.state_out = arg[i + 1]
        i = i + 2
    elseif a == "--skip-initial-pull" then
        state.skip_initial_pull = true
        i = i + 1
    else
        i = i + 1
    end
end

if state.orient ~= "portrait" and state.orient ~= "land_r" and state.orient ~= "land_l" then
    state.orient = "portrait"
end

local function save_ui_state()
    if state.state_out then
        write_text(
            state.state_out,
            string.format(
                "ORIENT=%s\nPAGE=%d\nCAROUSEL=%d\n",
                state.orient,
                state.page,
                state.carousel
            )
        )
    end
end

local function fallback_rdr_box(orient)
    if orient == "portrait" then
        return { action = "reader_exit", x0 = 0, y0 = 0, x1 = 145, y1 = 84 }
    elseif orient == "land_r" then
        return { action = "reader_exit", x0 = 985, y0 = 0, x1 = 1071, y1 = 145 }
    else
        return { action = "reader_exit", x0 = 0, y0 = 1300, x1 = 84, y1 = 1447 }
    end
end

local function parse_layout_tsv(tsv_path)
    local f = io.open(tsv_path, "r")
    if not f then
        return false
    end
    local boxes = {}
    for line in f:lines() do
        line = line:gsub("\r$", "")
        if line:sub(1, 5) == "META\t" then
            local _, tot_p, c_slides = line:match("^META\t([^\t]+)\t(%d+)\t(%d+)")
            if tot_p then
                state.total_pages = math.max(1, tonumber(tot_p) or 7)
            end
            if c_slides then
                state.carousel_slides = math.max(1, tonumber(c_slides) or 3)
            end
        elseif line:sub(1, 4) == "BOX\t" then
            local act, x0, y0, x1, y1 = line:match("^BOX\t([^\t]+)\t(%d+)\t(%d+)\t(%d+)\t(%d+)")
            if act then
                boxes[#boxes + 1] = {
                    action = act,
                    x0 = tonumber(x0),
                    y0 = tonumber(y0),
                    x1 = tonumber(x1),
                    y1 = tonumber(y1),
                }
            end
        end
    end
    f:close()
    if #boxes > 0 then
        state.hitboxes = boxes
        return true
    end
    return false
end

local function fetch_layout()
    local cache_path = string.format("/var/tmp/ai_dashboard_layout_%s.tsv", state.orient)
    if state.server_url ~= "" then
        local url = string.format("%s/layout.tsv?orient=%s", state.server_url, state.orient)
        local cmd = string.format(
            "'%s' -fsS --connect-timeout 4 --max-time 8 -o '%s.tmp' '%s' 2>/dev/null && mv '%s.tmp' '%s'",
            CURL_BIN, cache_path, url, cache_path, cache_path
        )
        os.execute(cmd)
    end
    if not parse_layout_tsv(cache_path) then
        state.hitboxes = { fallback_rdr_box(state.orient) }
        state.total_pages = (state.orient == "portrait") and 7 or 4
        log_msg("layout fetch unavailable; installed offline RDR fallback hitbox")
    else
        log_msg(string.format("loaded %d hitboxes for orient=%s (pages=%d)", #state.hitboxes, state.orient, state.total_pages))
    end
end

local function hit_test_fb(x_fb, y_fb)
    for idx = 1, #state.hitboxes do
        local hb = state.hitboxes[idx]
        if x_fb >= hb.x0 and x_fb <= hb.x1 and y_fb >= hb.y0 and y_fb <= hb.y1 then
            return hb.action
        end
    end
    return nil
end

local function read_battery()
    local base = "/sys/class/power_supply/max77696-battery"
    local cap = read_first_line(base .. "/capacity") or ""
    local volt = read_first_line(base .. "/voltage_now") or ""
    local curr = read_first_line(base .. "/current_now") or read_first_line(base .. "/current_avg") or ""
    return { cap = cap, volt = volt, curr = curr }
end

local function valid_png_file(path)
    local f = io.open(path, "rb")
    if not f then
        return false
    end
    local hdr = f:read(8)
    local size = f:seek("end")
    f:close()
    return hdr == "\137PNG\r\n\026\n" and size and size > 1024
end

local function pull_and_draw(force_sync, force_gc16, reason)
    if state.server_url == "" then
        log_msg("ERROR: SERVER_URL empty in wireless_endpoint.conf")
        return false
    end
    state.page = state.page % math.max(1, state.total_pages)
    state.carousel = state.carousel % math.max(1, state.carousel_slides)
    local batt = read_battery()
    local mode_tag = (state.window_sec > 0) and "3a_win" or "3b_touch"
    local url = string.format(
        "%s/frame.png?orient=%s&page=%d&carousel=%d&force=%d&batt_pct=%s&batt_v=%s&curr_ma=%s&mode=%s",
        state.server_url,
        state.orient,
        state.page,
        state.carousel,
        force_sync and 1 or 0,
        batt.cap,
        batt.volt,
        batt.curr,
        mode_tag
    )
    local tmp_dl = FRAME_TMP .. ".part"
    local dl_cmd = string.format(
        "'%s' -fsS --connect-timeout 4 --max-time 12 -o '%s' '%s' 2>/dev/null",
        CURL_BIN, tmp_dl, url
    )
    local rc = os.execute(dl_cmd)
    if rc ~= 0 or not valid_png_file(tmp_dl) then
        os.remove(tmp_dl)
        log_msg("pull failed for reason=" .. reason .. " (preserving current e-ink frame)")
        enforce_backlight_off()
        return false
    end
    os.rename(tmp_dl, FRAME_TMP)

    local do_gc16 = force_gc16 or (state.pulls_since_gc16 >= state.gc16_every)
    if do_gc16 then
        state.pulls_since_gc16 = 0
    else
        state.pulls_since_gc16 = state.pulls_since_gc16 + 1
    end
    local flags = do_gc16 and "-q -c -f" or "-q -f"
    os.execute(string.format("'%s' %s -g file='%s' >/dev/null 2>&1", FBINK_BIN, flags, FRAME_TMP))
    enforce_backlight_off()
    log_msg(
        string.format(
            "drew reason=%s orient=%s page=%d/%d carousel=%d/3 force=%d wf=%s",
            reason,
            state.orient,
            state.page + 1,
            state.total_pages,
            state.carousel + 1,
            force_sync and 1 or 0,
            do_gc16 and "GC16" or "GL16"
        )
    )
    return true
end

local function stop_pty_children()
    for _, pfile in ipairs({
        "/var/tmp/ai_dashboard_pty/evtest.pid",
        "/var/tmp/ai_dashboard_pty/tick.pid",
        "/var/tmp/ai_dashboard_pty/inner_sh.pid",
    }) do
        local pid = read_first_line(pfile)
        if pid and pid:match("^%d+$") then
            os.execute("kill " .. pid .. " 2>/dev/null || true")
        end
        os.remove(pfile)
    end
end

-- MT Type-B stateful decoder matching push_daemon.py EvtestTapDecoder
local decoder = {
    cur_slot = 0,
    slot_x = { [0] = 0 },
    slot_y = { [0] = 0 },
    finger_down = false,
    pending_down = false,
    hdr_code = nil,
    last_ev_ts = 0.0,
}

local function feed_evtest_line(line)
    local s = line:match("^%s*(.-)%s*$")
    if s == "" then
        return nil, nil
    end

    local hcode = s:match("Event code%s+%d+%s+%(([A-Z0-9_]+)%)")
    if hcode then
        decoder.hdr_code = hcode
        return nil, nil
    end
    local hval = line:match("^%s*Value%s+(-?%d+)")
    if hval and decoder.hdr_code then
        local v = tonumber(hval)
        if decoder.hdr_code == "ABS_MT_SLOT" then
            decoder.cur_slot = math.max(0, v)
        elseif decoder.hdr_code == "ABS_MT_POSITION_X" then
            decoder.slot_x[decoder.cur_slot] = v
        elseif decoder.hdr_code == "ABS_MT_POSITION_Y" then
            decoder.slot_y[decoder.cur_slot] = v
        end
        decoder.hdr_code = nil
        return nil, nil
    end

    local t_sec, t_usec = s:match("Event:%s+time%s+(%d+)%.(%d+)")
    local ev_ts = nil
    if t_sec and t_usec then
        ev_ts = tonumber(t_sec) + (tonumber(t_usec) / 1000000.0)
        decoder.last_ev_ts = ev_ts
    end

    if s:find("SYN_REPORT", 1, true) then
        if decoder.pending_down then
            decoder.pending_down = false
            decoder.finger_down = true
            return (decoder.slot_x[0] or 0), (decoder.slot_y[0] or 0), decoder.last_ev_ts
        end
        return nil, nil
    end

    local cname, val_s = s:match("code%s+%d+%s+%(([A-Z0-9_]+)%)[,]%s+value%s+(-?%d+)")
    if not cname then
        return nil, nil
    end
    local val = tonumber(val_s)
    if cname == "ABS_MT_SLOT" then
        decoder.cur_slot = math.max(0, val)
    elseif cname == "ABS_MT_POSITION_X" then
        decoder.slot_x[decoder.cur_slot] = val
    elseif cname == "ABS_MT_POSITION_Y" then
        decoder.slot_y[decoder.cur_slot] = val
    elseif cname == "ABS_MT_TRACKING_ID" and decoder.cur_slot == 0 then
        if val >= 0 and not decoder.finger_down then
            decoder.pending_down = true
        elseif val < 0 then
            decoder.finger_down = false
            decoder.pending_down = false
        end
    elseif cname == "BTN_TOUCH" then
        if val == 1 and not decoder.finger_down then
            decoder.pending_down = true
        elseif val == 0 then
            decoder.finger_down = false
            decoder.pending_down = false
        end
    end
    return nil, nil
end

-- Startup initialization
enforce_backlight_off()
fetch_layout()
local last_pull_epoch = os.time()
local last_activity_epoch = os.time()
local last_tap_ev_ts = -10.0

if not state.skip_initial_pull then
    pull_and_draw(false, true, "wireless_start")
    last_pull_epoch = os.time()
end
save_ui_state()

local stream_fh = nil
local using_pty = false
if state.replay_file then
    stream_fh = io.open(state.replay_file, "r")
    if not stream_fh then
        log_msg("ERROR: cannot open replay file " .. state.replay_file)
        os.exit(2)
    end
else
    local tick = (state.window_sec > 0) and 2 or 5
    local cmd = string.format("AI_DASH_TICK_SEC=%d '%s' 2>/dev/null", tick, PTY_STREAM_BIN)
    stream_fh = io.popen(cmd, "r")
    using_pty = true
end

local exit_code = 0
for raw_line in stream_fh:lines() do
    local line = raw_line:gsub("\r$", "")

    if file_exists(STOP_SENTINEL) then
        os.remove(STOP_SENTINEL)
        log_msg("STOP_DASHBOARD sentinel detected -> exiting to Reader")
        exit_code = 42
        break
    end

    local hb_epoch = line:match("^__HEARTBEAT__%s+(%d+)")
    if hb_epoch then
        local now_ep = tonumber(hb_epoch) or os.time()
        if state.window_sec > 0 and (now_ep - last_activity_epoch) >= state.window_sec then
            log_msg(string.format("touch window (%ds) elapsed -> returning to RTC sleep", state.window_sec))
            exit_code = 0
            break
        end
        if state.refresh_sec > 0 and (now_ep - last_pull_epoch) >= state.refresh_sec then
            pull_and_draw(false, false, "periodic_5m")
            last_pull_epoch = os.time()
        end
    else
        local x_fb, y_fb, ev_ts = feed_evtest_line(line)
        if x_fb and y_fb then
            local now_ts = (ev_ts and ev_ts > 0) and ev_ts or os.time()
            if (now_ts - last_tap_ev_ts) >= 0.22 then
                local action = hit_test_fb(x_fb, y_fb)
                log_msg(string.format("tap fb=(%d,%d) orient=%s -> action=%s", x_fb, y_fb, state.orient, tostring(action)))
                if action then
                    last_tap_ev_ts = now_ts
                    last_activity_epoch = os.time()

                    if action == "reader_exit" then
                        log_msg("RDR tapped -> exiting wireless dashboard")
                        exit_code = 42
                        break
                    elseif action == "force_refresh" then
                        pull_and_draw(true, true, "sync_tap")
                        last_pull_epoch = os.time()
                    elseif action == "side_flip" then
                        state.orient = ORIENT_CYCLE[state.orient] or "portrait"
                        state.page = 0
                        fetch_layout()
                        pull_and_draw(false, true, "side_flip")
                        last_pull_epoch = os.time()
                    elseif action == "repo_next" then
                        state.page = (state.page + 1) % math.max(1, state.total_pages)
                        pull_and_draw(false, false, "repo_next")
                    elseif action == "repo_prev" then
                        state.page = (state.page - 1) % math.max(1, state.total_pages)
                        pull_and_draw(false, false, "repo_prev")
                    elseif action == "carousel_next" then
                        state.carousel = (state.carousel + 1) % math.max(1, state.carousel_slides)
                        pull_and_draw(false, false, "carousel_next")
                    elseif action == "carousel_prev" then
                        state.carousel = (state.carousel - 1) % math.max(1, state.carousel_slides)
                        pull_and_draw(false, false, "carousel_prev")
                    end
                    save_ui_state()
                end
            end
        end
    end
end

if using_pty then
    stop_pty_children()
end
stream_fh:close()
save_ui_state()

-- In standalone Mode 3B (window_sec == 0), tapping RDR directly restores Kindle Reader UI
if state.window_sec == 0 and exit_code == 42 and not state.replay_file then
    os.execute(string.format("'%s' stop --from-client >/dev/null 2>&1", CTL_BIN))
    os.exit(0)
end

os.exit(exit_code)
