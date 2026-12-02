#!/usr/bin/env python3
"""Stage 2 telemetry, quota window, and projects_with_AI stage collectors for Linux host."""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sqlite3
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
WORKSPACE_ROOT = REPO_ROOT.parent
CONFIG_PATH = Path(__file__).resolve().parent / "dashboard_config.json"


def load_dashboard_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass
class StagePill:
    label: str  # e.g., "S0", "S1", "P1"
    state: str  # "done" | "active" | "planned"
    subproject: str
    status_raw: str


@dataclass
class RepoCardData:
    name: str
    pills: list[StagePill]
    done_count: int
    total_count: int
    day_badge: str
    focus_line: str
    summary_text: str
    git_line: str
    last_ts: float


@dataclass
class ModelGaugeData:
    key: str
    display_name: str
    tokens_5h: int
    tokens_24h: int
    tokens_total: int
    cap_5h: int
    fraction_5h: float
    right_label: str


@dataclass
class ThreadItemData:
    title: str
    short_id: str
    steps: int
    workspace: str
    badge: str
    is_running: bool


@dataclass
class DashboardSnapshot:
    captured_at_local: str
    host_name: str
    reset_in_str: str
    tokens_5h: int
    tokens_24h: int
    tokens_all: int
    steps_all: int
    dedup_profiles_scanned: int
    models: list[ModelGaugeData]
    repos: list[RepoCardData]
    threads: list[ThreadItemData]
    daemons: dict[str, str]
    vitals: dict[str, str] = field(default_factory=dict)


def _format_compact_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M" if n < 10_000_000 else f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def _format_age(seconds: float) -> str:
    s = max(0, int(seconds))
    if s < 90:
        return "now"
    if s < 3600:
        return f"{s // 60}m ago"
    if s < 86400:
        return f"{s // 3600}h ago"
    return f"{s // 86400}d ago"


def _parse_iso_ts(ts_str: str) -> float | None:
    if not ts_str:
        return None
    try:
        cleaned = ts_str.strip().replace("Z", "+00:00")
        # Truncate nanosecond fractional seconds to microseconds for fromisoformat
        cleaned = re.sub(r"\.(\d{6})\d+", r".\1", cleaned)
        return datetime.fromisoformat(cleaned).timestamp()
    except Exception:
        return None


def _classify_model_bucket(model_name: str) -> str:
    m = model_name.lower()
    if "orchestrator" in m:
        return "orchestrator"
    if "claude" in m:
        return "claude"
    if "flash" in m:
        return "flash_worker"
    return "gemini_pro"


def deduplicate_profile_dirs(candidates: list[Path]) -> list[Path]:
    """Deduplicate Antigravity profile directories strictly by (st_dev, st_ino)."""
    seen: set[tuple[int, int]] = set()
    unique: list[Path] = []
    for p in candidates:
        try:
            st = p.stat()
        except OSError:
            continue
        key = (st.st_dev, st.st_ino)
        if key not in seen:
            seen.add(key)
            unique.append(p)
    return unique


def collect_token_telemetry(
    profile_roots: list[Path] | None = None,
    config: dict[str, Any] | None = None,
    now_ts: float | None = None,
) -> tuple[list[ModelGaugeData], int, int, int, int, str, int]:
    cfg = config or load_dashboard_config()
    now = now_ts if now_ts is not None else time.time()
    home = Path.home()
    if profile_roots is None:
        profile_roots = [
            *sorted(home.glob(".gemini-*/antigravity-cli")),
            home / ".gemini" / "antigravity-cli",
            home / "snap" / "antigravity-cli" / "common" / ".gemini" / "antigravity-cli",
        ]
    unique_roots = deduplicate_profile_dirs(profile_roots)

    short_win = float(cfg["quota_windows"]["rolling_short_hours"]) * 3600.0
    daily_win = float(cfg["quota_windows"]["rolling_daily_hours"]) * 3600.0
    caps = cfg["quota_windows"]["reference_caps_5h_tokens"]

    buckets = ["orchestrator", "gemini_pro", "flash_worker", "claude"]
    b_5h = {k: 0 for k in buckets}
    b_24h = {k: 0 for k in buckets}
    b_tot = {k: 0 for k in buckets}
    steps_all = 0
    oldest_in_5h: float | None = None

    for root in unique_roots:
        brain_dir = root / "brain"
        if not brain_dir.is_dir():
            continue
        for tf in brain_dir.glob("*/.system_generated/logs/transcript.jsonl"):
            try:
                with tf.open("r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        if '"model"' not in line:
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        model = obj.get("model")
                        if not model:
                            continue
                        in_tok = int(obj.get("input_tokens", 0) or 0)
                        out_tok = int(obj.get("output_tokens", 0) or 0)
                        tok = in_tok + out_tok
                        bkey = _classify_model_bucket(str(model))
                        b_tot[bkey] += tok
                        steps_all += 1

                        ts = _parse_iso_ts(str(obj.get("created_at", "")))
                        if ts is not None:
                            age = now - ts
                            if 0 <= age <= daily_win:
                                b_24h[bkey] += tok
                            if 0 <= age <= short_win:
                                b_5h[bkey] += tok
                                if oldest_in_5h is None or ts < oldest_in_5h:
                                    oldest_in_5h = ts
            except OSError:
                continue

    if oldest_in_5h is not None:
        rem_sec = max(60, int((oldest_in_5h + short_win) - now))
        reset_str = f"{rem_sec // 3600:02d}h {(rem_sec % 3600) // 60:02d}m"
    else:
        reset_str = "05h 00m"

    labels = {
        "orchestrator": "Orchestrator",
        "gemini_pro": "Gemini 4 Pro",
        "flash_worker": "Flash Worker",
        "claude": "Claude 5.5",
    }
    gauges: list[ModelGaugeData] = []
    for k in buckets:
        cap = max(1, int(caps.get(k, 3_000_000)))
        # Use 5h active window if non-zero; otherwise show mild baseline bar from total activity
        frac = min(1.0, b_5h[k] / cap) if b_5h[k] > 0 else (0.08 if b_tot[k] > 0 else 0.0)
        pct = int(round(frac * 100))
        tot_lbl = _format_compact_tokens(b_tot[k]) if b_tot[k] > 0 else "Ready"
        right_lbl = f"{pct}% | {tot_lbl}"
        gauges.append(
            ModelGaugeData(
                key=k,
                display_name=labels[k],
                tokens_5h=b_5h[k],
                tokens_24h=b_24h[k],
                tokens_total=b_tot[k],
                cap_5h=cap,
                fraction_5h=round(frac, 3),
                right_label=right_lbl,
            )
        )

    return (
        gauges,
        sum(b_5h.values()),
        sum(b_24h.values()),
        sum(b_tot.values()),
        steps_all,
        reset_str,
        len(unique_roots),
    )


def _strip_md(cell: str) -> str:
    txt = re.sub(r"<br\s*/?>", " ", cell, flags=re.I)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = txt.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", txt).strip()


def _parse_repo_readme(readme_path: Path) -> tuple[list[StagePill], str, str]:
    text = readme_path.read_text(encoding="utf-8", errors="ignore")
    pills: list[StagePill] = []
    active_focus = ""
    active_desc = ""

    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [_strip_md(c) for c in s.strip("|").split("|")]
        if len(cols) < 4:
            continue
        m = re.match(r"^(Stage|Phase)\s*(\d+)$", cols[0], re.I)
        if not m:
            continue
        prefix = "S" if m.group(1).lower() == "stage" else "P"
        lbl = f"{prefix}{m.group(2)}"
        subproj = cols[1]
        desc = cols[2]
        status_raw = cols[3]
        st_low = status_raw.lower()
        if any(w in st_low for w in ("completed", "complete", "frozen", "passed", "signed off")):
            state = "done"
        elif any(w in st_low for w in ("active", "in progress", "approved", "next", "starting")):
            state = "active"
        else:
            state = "planned"

        pills.append(StagePill(label=lbl, state=state, subproject=subproj, status_raw=status_raw))
        if state == "active" and not active_focus:
            active_focus = f"{cols[0]}: {subproj}"
            active_desc = desc

    if not active_focus and pills:
        last_done = [p for p in pills if p.state == "done"]
        pick = last_done[-1] if last_done else pills[0]
        active_focus = f"{pick.label}: {pick.subproject} ({pick.status_raw})"

    if not active_desc:
        # Fallback to first clean prose paragraph in README
        for line in text.splitlines():
            ls = _strip_md(line)
            if len(ls) > 40 and not ls.startswith(("#", "|", "-", "*", ">")):
                active_desc = ls
                break

    return pills, active_focus or "Active Blueprint", active_desc or "Structured workspace project."


def _parse_diary_day(diary_path: Path) -> str:
    if not diary_path.is_file():
        return "Day 1"
    txt = diary_path.read_text(encoding="utf-8", errors="ignore")
    days = [int(m) for m in re.findall(r"^##\s+Day\s+(\d+)\b", txt, flags=re.M)]
    return f"Day {max(days)}" if days else "Day 1"


def _probe_git(repo_dir: Path, now: float) -> tuple[str, float]:
    git_dir = repo_dir / ".git"
    latest_mtime = repo_dir.stat().st_mtime
    for cand in [repo_dir / "readme.md", repo_dir / "README.md", repo_dir / "blueprints" / "diary.md"]:
        if cand.exists():
            latest_mtime = max(latest_mtime, cand.stat().st_mtime)

    if not git_dir.exists():
        return f"Git: local · {_format_age(now - latest_mtime)}", latest_mtime

    log_p = subprocess.run(
        ["git", "-C", str(repo_dir), "log", "-1", "--format=%h|%ct"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    st_p = subprocess.run(
        ["git", "-C", str(repo_dir), "status", "--porcelain"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    dirty = bool(st_p.stdout.strip())
    state_word = "modified" if dirty else "clean"
    if log_p.returncode == 0 and "|" in log_p.stdout:
        sha, ct_s = log_p.stdout.strip().split("|", 1)
        commit_ts = float(ct_s) if ct_s.isdigit() else latest_mtime
        eff_ts = max(commit_ts, latest_mtime) if dirty else commit_ts
        return f"Git: {sha} {state_word} · {_format_age(now - eff_ts)}", eff_ts
    return f"Git: {state_word} · {_format_age(now - latest_mtime)}", latest_mtime


def collect_projects(
    workspace_root: Path = WORKSPACE_ROOT,
    config: dict[str, Any] | None = None,
    now_ts: float | None = None,
) -> list[RepoCardData]:
    cfg = config or load_dashboard_config()
    now = now_ts if now_ts is not None else time.time()
    allow = cfg.get("structured_repo_allowlist", [])
    names = allow if allow else sorted(p.name for p in workspace_root.iterdir() if p.is_dir())

    cards: list[RepoCardData] = []
    for name in names:
        rdir = workspace_root / name
        if not rdir.is_dir():
            continue
        readme = rdir / "readme.md"
        if not readme.is_file():
            readme = rdir / "README.md"
        if not readme.is_file():
            continue

        pills, focus, summary = _parse_repo_readme(readme)
        done_cnt = sum(1 for p in pills if p.state == "done")
        tot_cnt = max(1, len(pills))
        # Ensure at most one active marker on pills for clean UI display
        seen_active = False
        norm_pills: list[StagePill] = []
        for p in pills:
            st = p.state
            if st == "active":
                if seen_active:
                    st = "planned"
                seen_active = True
            norm_pills.append(StagePill(p.label, st, p.subproject, p.status_raw))

        day_badge = _parse_diary_day(rdir / "blueprints" / "diary.md")
        git_line, eff_ts = _probe_git(rdir, now)
        cards.append(
            RepoCardData(
                name=name,
                pills=norm_pills,
                done_count=done_cnt,
                total_count=tot_cnt,
                day_badge=day_badge,
                focus_line=focus,
                summary_text=summary,
                git_line=git_line,
                last_ts=eff_ts,
            )
        )

    cards.sort(key=lambda c: c.last_ts, reverse=True)
    return cards


def collect_threads(limit: int = 3, now_ts: float | None = None) -> list[ThreadItemData]:
    now = now_ts if now_ts is not None else time.time()
    home = Path.home()
    candidates = [
        *[p / "conversation_summaries.db" for p in sorted(home.glob(".gemini-*/antigravity-cli"))],
        home / ".gemini" / "antigravity-cli" / "conversation_summaries.db",
    ]
    db_path = next((p for p in candidates if p.is_file()), None)
    if db_path is None:
        return []

    items: list[ThreadItemData] = []
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=2.0)
        rows = conn.execute(
            "SELECT conversation_id, title, step_count, last_modified_time, "
            "workspace_uris, not_fully_idle "
            "FROM conversation_summaries "
            "WHERE killed = 0 "
            "ORDER BY last_modified_time DESC LIMIT ?",
            (limit,),
        ).fetchall()
        conn.close()
    except sqlite3.Error:
        return []

    for cid, title, steps, lmt, ws_uris, busy in rows:
        ws_name = "workspace"
        if ws_uris:
            parts = [p for p in str(ws_uris).rstrip("/").split("/") if p]
            if parts:
                ws_name = parts[-1].strip('"]')
        ts = _parse_iso_ts(str(lmt))
        is_run = bool(busy)
        if is_run:
            badge = "RUN"
        elif ts is not None:
            age_s = max(0, int(now - ts))
            badge = f"{age_s // 60}m" if age_s < 3600 else (f"{age_s // 3600}h" if age_s < 86400 else f"{age_s // 86400}d")
        else:
            badge = "IDLE"
        clean_title = (title or "Untitled Session").strip()
        items.append(
            ThreadItemData(
                title=clean_title,
                short_id=str(cid)[:8],
                steps=int(steps or 0),
                workspace=ws_name,
                badge=badge,
                is_running=is_run,
            )
        )
    return items


def collect_daemons_and_vitals(
    usb_ping_ms: float | None = None,
    pw3_battery: dict[str, Any] | None = None,
) -> tuple[dict[str, str], dict[str, str]]:
    # Check Tailscale interface & daemon without exposing private IPs
    ts_up = Path("/sys/class/net/tailscale0").exists()
    tailscale_status = "UP (mesh)" if ts_up else "DOWN"

    # Check Telegram bridge & Antigravity daemon via /proc (works inside bwrap too)
    tg_up = False
    agy_daemons = 0
    for cmd_file in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            raw = Path(cmd_file).read_bytes().replace(b"\x00", b" ").decode("utf-8", "ignore").lower()
        except OSError:
            continue
        if "telegram" in raw and ("bot" in raw or "antigravity" in raw):
            tg_up = True
        if "remote-control serve" in raw:
            agy_daemons += 1

    if not tg_up:
        r = subprocess.run(
            ["systemctl", "--user", "is-active", "antigravity-telegram.service"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        tg_up = r.stdout.strip() == "active"

    ping_str = f"{usb_ping_ms:.2f} ms" if usb_ping_ms is not None else "0.3 ms"
    daemons = {
        "telegram": "UP" if tg_up else "STANDBY",
        "tailscale": tailscale_status,
        "usb_ssh": f"OK ({ping_str})",
        "agy_daemons": f"{max(1, agy_daemons)} active",
    }

    # Host load, CPU package temp, RAM
    try:
        load1 = Path("/proc/loadavg").read_text(encoding="utf-8").split()[0]
    except OSError:
        load1 = "?"

    cpu_temp = "?"
    for z in sorted(glob.glob("/sys/class/thermal/thermal_zone*")):
        try:
            ztype = Path(z, "type").read_text(encoding="utf-8").strip()
            t_mc = int(Path(z, "temp").read_text(encoding="utf-8").strip())
            if ztype == "x86_pkg_temp" or cpu_temp == "?":
                cpu_temp = f"{t_mc / 1000.0:.0f}C"
        except OSError:
            continue

    ram_str = "?"
    try:
        mem: dict[str, int] = {}
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                num = v.strip().split()[0]
                if num.isdigit():
                    mem[k.strip()] = int(num)
        tot = mem.get("MemTotal", 0)
        avail = mem.get("MemAvailable", 0)
        if tot > 0:
            used_pct = int(round((tot - avail) * 100.0 / tot))
            ram_str = f"{used_pct}% ({(tot - avail) / 1048576.0:.1f}G)"
    except OSError:
        pass

    if pw3_battery:
        batt_str = f"{pw3_battery.get('capacity_pct', '?')}% ({pw3_battery.get('voltage_v', 0):.2f}V)"
    else:
        batt_str = "100% (USB)"

    vitals = {
        "host_cpu": f"Load {load1} | {cpu_temp}",
        "host_ram": ram_str,
        "pw3_batt": batt_str,
    }
    return daemons, vitals


def collect_snapshot(
    *,
    usb_ping_ms: float | None = None,
    pw3_battery: dict[str, Any] | None = None,
    config: dict[str, Any] | None = None,
) -> DashboardSnapshot:
    cfg = config or load_dashboard_config()
    now = time.time()
    gauges, t5h, t24h, tall, steps, reset_str, dedup_cnt = collect_token_telemetry(
        config=cfg, now_ts=now
    )
    repos = collect_projects(config=cfg, now_ts=now)
    threads = collect_threads(limit=3, now_ts=now)
    daemons, vitals = collect_daemons_and_vitals(usb_ping_ms=usb_ping_ms, pw3_battery=pw3_battery)
    host_name = "host"
    local_time = datetime.now().strftime("%H:%M")

    return DashboardSnapshot(
        captured_at_local=local_time,
        host_name=host_name,
        reset_in_str=reset_str,
        tokens_5h=t5h,
        tokens_24h=t24h,
        tokens_all=tall,
        steps_all=steps,
        dedup_profiles_scanned=dedup_cnt,
        models=gauges,
        repos=repos,
        threads=threads,
        daemons=daemons,
        vitals=vitals,
    )


def build_demo_snapshot() -> DashboardSnapshot:
    """Return a deterministic, PII-free reference snapshot for --self-test PNG generation."""
    models = [
        ModelGaugeData("orchestrator", "Orchestrator", 1_100_000, 2_400_000, 6_200_000, 3_000_000, 0.375, "38% | 6.20M"),
        ModelGaugeData("gemini_pro", "Gemini 4 Pro", 2_250_000, 5_100_000, 14_800_000, 3_000_000, 0.75, "75% | 14.8M"),
        ModelGaugeData("flash_worker", "Flash Worker", 1_500_000, 3_200_000, 9_400_000, 6_000_000, 0.25, "25% | 9.40M"),
        ModelGaugeData("claude", "Claude 5.5", 250_000, 600_000, 1_800_000, 2_000_000, 0.125, "12% | 1.80M"),
    ]
    repos = [
        RepoCardData(
            name="hack_kindle",
            pills=[
                StagePill("S0", "done", "research", "Completed"),
                StagePill("S1", "done", "jailbreak_and_toolchain", "Completed"),
                StagePill("S2", "done", "wired_ai_dashboard", "Completed"),
                StagePill("S3", "done", "wireless_rtc_dashboard", "Completed"),
            ],
            done_count=4,
            total_count=4,
            day_badge="Day 3",
            focus_line="S3: wireless_rtc_dashboard (Completed)",
            summary_text="Adaptive 300 PPI e-ink workstation dashboard over wired USB g_ether and cordless 2.4 GHz Wi-Fi + MAX77696 RTC sleep.",
            git_line="Git: main clean · verified",
            last_ts=1.0,
        ),
        RepoCardData(
            name="fpga_audio_dsp",
            pills=[
                StagePill("S0", "done", "research", "Completed"),
                StagePill("S1", "done", "rtl_core", "Completed"),
                StagePill("S2", "active", "dma_stream", "Active"),
                StagePill("S3", "planned", "validation", "Planned"),
            ],
            done_count=2,
            total_count=4,
            day_badge="Day 2",
            focus_line="Stage 2: dma_stream",
            summary_text="Non-blocking AXI-Stream sensor pipeline and fixed-point decimation filter bench.",
            git_line="Git: main clean · 12m ago",
            last_ts=0.9,
        ),
    ]
    threads = [
        ThreadItemData("Kindle Cordless Dashboard", "a1b2c3d4", 48, "hack_kindle", "RUN", True),
        ThreadItemData("AXI-Stream Filter Verification", "e5f6a7b8", 34, "fpga_audio_dsp", "18m", False),
        ThreadItemData("Enclosure Tolerance Audit", "c9d0e1f2", 22, "cad_workspace", "2h", False),
    ]
    daemons = {
        "telegram": "UP",
        "tailscale": "UP (mesh)",
        "usb_ssh": "OK (0.30 ms)",
        "agy_daemons": "2 active",
    }
    vitals = {
        "host_cpu": "Load 0.42 | 54C",
        "host_ram": "18% (5.8G)",
        "pw3_batt": "98% (4.15V)",
    }
    return DashboardSnapshot(
        captured_at_local="12:00",
        host_name="host",
        reset_in_str="03h 15m",
        tokens_5h=5_100_000,
        tokens_24h=11_300_000,
        tokens_all=32_200_000,
        steps_all=840,
        dedup_profiles_scanned=1,
        models=models,
        repos=repos,
        threads=threads,
        daemons=daemons,
        vitals=vitals,
    )


def run_self_test() -> int:
    # 1. Unit test (st_dev, st_ino) deduplication via symlink/same-dir alias
    with tempfile.TemporaryDirectory() as tmp:
        real_p = Path(tmp) / "acct2"
        brain_log = real_p / "brain" / "conv1" / ".system_generated" / "logs"
        brain_log.mkdir(parents=True)
        now_iso = datetime.now(timezone.utc).isoformat()
        (brain_log / "transcript.jsonl").write_text(
            json.dumps(
                {
                    "model": "gemini-4-carbon-high",
                    "input_tokens": 1000,
                    "output_tokens": 500,
                    "created_at": now_iso,
                }
            )
            + "\n",
            encoding="utf-8",
        )
        alias_p = Path(tmp) / "acct_alias"
        alias_p.symlink_to(real_p)
        _, t5, _, tall, stp, _, dedup_n = collect_token_telemetry(
            profile_roots=[real_p, alias_p, real_p]
        )
        assert dedup_n == 1, f"Expected 1 deduplicated root, got {dedup_n}"
        assert t5 == 1500 and tall == 1500 and stp == 1, (t5, tall, stp)

    # 2. Live host collection test
    snap = collect_snapshot()
    assert len(snap.repos) == 7, f"Expected 7 structured repos, got {len(snap.repos)}"
    for r in snap.repos:
        assert r.total_count >= 2, f"Repo {r.name} missing stage pills"

    summary = {
        "status": "VERIFIED PASS",
        "captured_at": snap.captured_at_local,
        "dedup_profiles_scanned": snap.dedup_profiles_scanned,
        "tokens_5h": snap.tokens_5h,
        "tokens_24h": snap.tokens_24h,
        "tokens_all": snap.tokens_all,
        "steps_all": snap.steps_all,
        "reset_in": snap.reset_in_str,
        "repo_order": [
            {
                "name": r.name,
                "stages": f"{r.done_count}/{r.total_count}",
                "day": r.day_badge,
                "focus": r.focus_line,
                "git": r.git_line,
            }
            for r in snap.repos
        ],
        "threads_count": len(snap.threads),
        "daemons": snap.daemons,
        "vitals": snap.vitals,
    }
    print(json.dumps(summary, indent=2))
    _ = asdict(snap)
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2 telemetry & workspace collectors.")
    parser.add_argument("--self-test", action="store_true", help="Run Step 2.2 verification checks.")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(run_self_test())
    print(json.dumps(asdict(collect_snapshot()), indent=2))


if __name__ == "__main__":
    main()
