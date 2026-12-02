#!/usr/bin/env python3
"""Adaptive 300 PPI XL-1 Swiss Cockpit renderer across LAND-R, LAND-L, and PORTRAIT."""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.eink_canvas import (  # noqa: E402
    HitboxRegistry,
    Orientation,
    center_text,
    draw_button,
    draw_segmented_bar,
    fb_to_logical,
    fit_text,
    load_font,
    logical_dimensions,
    logical_to_fb,
    right_text,
    rotate_for_framebuffer,
    wrap_lines,
)
from sw.subprojects.wired_ai_dashboard.collectors import (  # noqa: E402
    DashboardSnapshot,
    RepoCardData,
    StagePill,
    build_demo_snapshot,
)

HW_OUT_DIR = REPO_ROOT / "hw" / "subprojects" / "wired_ai_dashboard"

ORIENT_BADGE = {
    "land_r": "<> LAND-R",
    "land_l": "<> LAND-L",
    "portrait": "<> PORT",
}


@dataclass
class UIState:
    orientation: Orientation = "land_r"
    repo_page: int = 0
    carousel_idx: int = 0  # 0=Threads, 1=Daemons/Net, 2=Vitals
    fl_intensity: int = 0

    def cards_per_page(self) -> int:
        return 2 if self.orientation in ("land_r", "land_l") else 1

    def total_repo_pages(self, repo_count: int) -> int:
        cpp = self.cards_per_page()
        return max(1, math.ceil(max(1, repo_count) / cpp))

    def clamp(self, repo_count: int) -> None:
        tot = self.total_repo_pages(repo_count)
        self.repo_page = self.repo_page % tot
        self.carousel_idx = self.carousel_idx % 3


def _fmt_tok(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M" if n < 10_000_000 else f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def _draw_stage_pills(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    pills: list[StagePill],
    max_w: int,
) -> None:
    if not pills:
        return
    n = len(pills)
    gap = 10
    pill_w = min(98, (max_w - gap * (n - 1)) // n)
    pill_h = 50
    fnt = load_font("sans_bold", 26)
    cx = x
    for p in pills:
        lbl = p.label
        if p.state == "done":
            fill, outline, text_c, bw = 0, 0, 255, 2
        elif p.state == "active":
            fill, outline, text_c, bw = 224, 0, 0, 4
            lbl = f">{lbl}"
        else:
            fill, outline, text_c, bw = 255, 130, 100, 2
        draw.rectangle([cx, y, cx + pill_w, y + pill_h], fill=fill, outline=outline, width=bw)
        box = draw.textbbox((0, 0), lbl, font=fnt)
        tw_v, th_v = box[2] - box[0], box[3] - box[1]
        draw.text(
            (cx + (pill_w - tw_v) // 2, y + (pill_h - th_v) // 2 - 2),
            lbl,
            font=fnt,
            fill=text_c,
        )
        cx += pill_w + gap


def _draw_carousel_box(
    draw: ImageDraw.ImageDraw,
    hitboxes: HitboxRegistry,
    snap: DashboardSnapshot,
    carousel_idx: int,
    x: int,
    y: int,
    w: int,
    h: int,
) -> None:
    titles = ["LIVE: THREADS", "LIVE: DAEMONS", "LIVE: VITALS"]
    idx = carousel_idx % 3
    draw.rectangle([x, y, x + w, y + h], fill=255, outline=0, width=3)
    draw.rectangle([x, y, x + w, y + 62], fill=0)
    draw.text((x + 16, y + 15), titles[idx], font=load_font("sans_bold", 27), fill=255)

    # Interactive [< 1/3 ●○○ >] Pager Button
    bw0, bh0 = 248, 46
    bx0, by0 = x + w - bw0 - 10, y + 8
    draw.rectangle([bx0, by0, bx0 + bw0, by0 + bh0], fill=255, outline=255, width=1)
    draw.text((bx0 + 12, by0 + 9), f"< {idx + 1}/3", font=load_font("mono_bold", 24), fill=0)
    for di in range(3):
        dx = bx0 + 122 + di * 28
        dy = by0 + 23
        draw.ellipse([dx - 8, dy - 8, dx + 8, dy + 8], fill=0 if di == idx else 255, outline=0, width=2)
    draw.text((bx0 + bw0 - 28, by0 + 9), ">", font=load_font("mono_bold", 24), fill=0)

    # Register left half of header as carousel_prev / right pill, or clean prev + next zones:
    # Left 60 px of white pill = carousel_prev; rest of pill + title header = carousel_next!
    hitboxes.add("carousel_prev", bx0, y, 68, 62, pad_x=4, pad_y=6)
    hitboxes.add("carousel_next", bx0 + 78, y, bw0 - 78 + 10, 62, pad_x=4, pad_y=6)
    hitboxes.add("carousel_next", x, y, bx0 - x - 8, 62, pad_x=2, pad_y=6)

    avail_h = h - 76
    row_step = avail_h // 3
    row_h = min(90, row_step - 8)
    ty = y + 72

    if idx == 0:
        rows_t = snap.threads[:3]
        for t in rows_t:
            draw.rectangle(
                [x + 12, ty, x + w - 12, ty + row_h],
                fill=246 if t.is_running else 255,
                outline=0 if t.is_running else 155,
                width=2 if t.is_running else 1,
            )
            draw.text(
                (x + 22, ty + 10),
                fit_text(draw, t.title, load_font("sans_bold", 27), w - 154),
                font=load_font("sans_bold", 27),
                fill=0,
            )
            draw_button(
                draw, x + w - 22 - 102, ty + 8, 102, 38, t.badge,
                load_font("mono_bold", 24), inverted=t.is_running,
            )
            sub = f"{t.workspace} · {t.steps}s"
            draw.text(
                (x + 22, ty + 48),
                fit_text(draw, sub, load_font("mono_reg", 24), w - 44),
                font=load_font("mono_reg", 24),
                fill=45,
            )
            ty += row_step
    elif idx == 1:
        link_title = snap.daemons.get("link_title", "USB RNDIS & AGY")
        kv_rows = [
            ("Telegram Bridge", snap.daemons.get("telegram", "?"), "systemd / bot"),
            ("Tailscale Mesh", snap.daemons.get("tailscale", "?"), "tailscale0 link"),
            (link_title, snap.daemons.get("usb_ssh", "?"), snap.daemons.get("agy_daemons", "")),
        ]
        for title, badge, sub in kv_rows:
            is_ok = badge.startswith(("UP", "OK"))
            draw.rectangle([x + 12, ty, x + w - 12, ty + row_h], fill=248 if is_ok else 255, outline=0, width=2)
            draw.text((x + 22, ty + 10), title, font=load_font("sans_bold", 27), fill=0)
            right_text(draw, x + w - 22, ty + 11, badge, font=load_font("mono_bold", 24), fill=0)
            draw.text((x + 22, ty + 48), sub, font=load_font("mono_reg", 24), fill=50)
            ty += row_step
    else:
        kv_rows = [
            ("Host CPU & Temp", snap.vitals.get("host_cpu", "?"), "Host compute thermal"),
            ("Host Memory", snap.vitals.get("host_ram", "?"), "Active host RAM"),
            (
                "Kindle PW3 Power",
                snap.vitals.get("pw3_batt", "?"),
                snap.vitals.get("pw3_batt_sub", "MAX77696 USB 5V"),
            ),
        ]
        for title, val, sub in kv_rows:
            draw.rectangle([x + 12, ty, x + w - 12, ty + row_h], fill=248, outline=0, width=2)
            draw.text((x + 22, ty + 10), title, font=load_font("sans_bold", 27), fill=0)
            right_text(draw, x + w - 22, ty + 11, val, font=load_font("mono_bold", 24), fill=0)
            draw.text((x + 22, ty + 48), sub, font=load_font("mono_reg", 24), fill=50)
            ty += row_step


def _draw_repo_card(
    draw: ImageDraw.ImageDraw,
    repo: RepoCardData,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    highlight: bool,
) -> None:
    draw.rectangle(
        [x, y, x + w, y + h],
        fill=248 if highlight else 255,
        outline=0,
        width=3 if highlight else 2,
    )
    if highlight:
        draw.rectangle([x, y, x + 12, y + h], fill=0)

    draw.text(
        (x + 28, y + 18),
        fit_text(draw, repo.name, load_font("sans_bold", 42), w - 190),
        font=load_font("sans_bold", 42),
        fill=0,
    )
    draw_button(
        draw, x + w - 150, y + 18, 128, 46, repo.day_badge,
        load_font("mono_bold", 25), inverted=highlight,
    )

    _draw_stage_pills(draw, x + 28, y + 84, repo.pills, max_w=w - 150)
    right_text(
        draw, x + w - 24, y + 94,
        f"{repo.done_count}/{repo.total_count}",
        font=load_font("mono_bold", 28),
        fill=0,
    )

    draw.text(
        (x + 28, y + 154),
        fit_text(draw, repo.focus_line, load_font("sans_bold", 30), w - 52),
        font=load_font("sans_bold", 30),
        fill=0,
    )

    max_lines = 3 if h >= 390 else 2
    wrapped = wrap_lines(draw, repo.summary_text, load_font("sans_reg", 26), w - 52, max_lines=max_lines)
    wy = y + 202
    for wl in wrapped:
        draw.text((x + 28, wy), wl, font=load_font("sans_reg", 26), fill=40)
        wy += 35

    draw.line([x + 28, y + h - 54, x + w - 28, y + h - 54], fill=175, width=1)
    draw.text(
        (x + 28, y + h - 41),
        fit_text(draw, repo.git_line, load_font("mono_bold", 24), w - 52),
        font=load_font("mono_bold", 24),
        fill=15,
    )


def render_dashboard(
    snap: DashboardSnapshot,
    state: UIState,
) -> tuple[Image.Image, Image.Image, HitboxRegistry]:
    """Render logical XL-1 image, framebuffer-rotated (1072x1448) image, and touch HitboxRegistry."""
    state.clamp(len(snap.repos))
    orient = state.orientation
    W, H = logical_dimensions(orient)
    img = Image.new("L", (W, H), 255)
    draw = ImageDraw.Draw(img)
    hitboxes = HitboxRegistry()

    # 1. Top Header Bar (74 px) with [RDR] exit, [SYNC] live refresh, & [<> SIDE] orientation buttons
    draw.rectangle([0, 0, W, 74], fill=0)
    rdr_x, rdr_y, rdr_w, rdr_h = 18, 10, 114, 54
    draw_button(draw, rdr_x, rdr_y, rdr_w, rdr_h, "RDR", load_font("mono_bold", 25), inverted=False)
    hitboxes.add("reader_exit", rdr_x, rdr_y, rdr_w, rdr_h, pad_x=6, pad_y=10)

    sync_x, sync_y, sync_w, sync_h = rdr_x + rdr_w + 14, 10, 128, 54
    draw_button(draw, sync_x, sync_y, sync_w, sync_h, "SYNC", load_font("mono_bold", 25), inverted=False)
    hitboxes.add("force_refresh", sync_x, sync_y, sync_w, sync_h, pad_x=6, pad_y=10)

    side_lbl = ORIENT_BADGE[orient]
    side_w, side_h = (224 if orient != "portrait" else 168), 54
    side_x, side_y = W - 18 - side_w, 10
    draw_button(draw, side_x, side_y, side_w, side_h, side_lbl, load_font("mono_bold", 25), inverted=False)
    hitboxes.add("side_flip", side_x, side_y, side_w, side_h, pad_x=8, pad_y=10)

    title_x = sync_x + sync_w + 18
    if orient != "portrait":
        draw.text((title_x, 19), "HOST // AI HUB", font=load_font("sans_bold", 32), fill=255)
        batt_short = snap.vitals.get("pw3_batt", "100%").split()[0]
        mode_badge = snap.vitals.get("hdr_mode", f"FL {state.fl_intensity}")
        hdr_info = f"{snap.captured_at_local} | {batt_short} | {mode_badge}"
        right_text(draw, side_x - 18, 22, hdr_info, font=load_font("mono_bold", 24), fill=245)
    else:
        draw.text((title_x, 20), "AI HUB", font=load_font("sans_bold", 30), fill=255)
        batt_short = snap.vitals.get("pw3_batt", "100%").split()[0]
        right_text(
            draw, side_x - 16, 22,
            f"{snap.captured_at_local} | {batt_short}",
            font=load_font("mono_bold", 24),
            fill=245,
        )

    cpp = state.cards_per_page()
    tot_pages = state.total_repo_pages(len(snap.repos))
    pg = state.repo_page
    visible_repos = snap.repos[pg * cpp : (pg + 1) * cpp]

    if orient in ("land_r", "land_l"):
        left_x, left_w = 24, 578
        right_x, right_w = 640, W - 640 - 24
        draw.line([620, 88, 620, H - 20], fill=160, width=2)

        # Left Reset Hero Box (y=88..252)
        draw.rectangle([left_x, 88, left_x + left_w, 252], fill=244, outline=0, width=3)
        draw.text((left_x + 16, 102), "RESET IN", font=load_font("sans_bold", 26), fill=55)
        draw_button(
            draw, left_x + left_w - 190, 98, 174, 40,
            f"5H {_fmt_tok(snap.tokens_5h)}",
            load_font("mono_bold", 24),
            inverted=True,
        )
        draw.text((left_x + 14, 146), snap.reset_in_str, font=load_font("sans_bold", 76), fill=0)
        right_text(draw, left_x + left_w - 16, 168, f"24h: {_fmt_tok(snap.tokens_24h)}", font=load_font("mono_bold", 24), fill=15)
        right_text(draw, left_x + left_w - 16, 206, f"All: {_fmt_tok(snap.tokens_all)}", font=load_font("mono_reg", 24), fill=55)

        # 4 Model Segmented Bars (y=268..652)
        cy = 268
        for m in snap.models[:4]:
            draw.text((left_x, cy), m.display_name, font=load_font("sans_bold", 29), fill=0)
            right_text(draw, left_x + left_w, cy + 3, m.right_label, font=load_font("mono_bold", 24), fill=0)
            draw_segmented_bar(draw, left_x, cy + 41, left_w, 36, m.fraction_5h, segments=8, gap=8)
            cy += 96

        # Bottom-Left 3-Card Tap Carousel (y=666..1052)
        _draw_carousel_box(draw, hitboxes, snap, state.carousel_idx, left_x, 666, left_w, H - 20 - 666)

        # Right Paginated Projects Header (y=88..158)
        draw.text((right_x, 98), "PROJECTS", font=load_font("sans_bold", 34), fill=0)
        nx_x, nx_y, btn_w, btn_h = right_x + right_w - 156, 90, 156, 54
        pv_x = nx_x - 108 - btn_w
        draw_button(draw, nx_x, nx_y, btn_w, btn_h, "NEXT >", load_font("mono_bold", 25), inverted=True)
        center_text(draw, nx_x - 54, 102, f"{pg + 1}/{tot_pages}", font=load_font("mono_bold", 28), fill=0)
        draw_button(draw, pv_x, nx_y, btn_w, btn_h, "< PREV", load_font("mono_bold", 25), inverted=False)
        hitboxes.add("repo_prev", pv_x, nx_y, btn_w, btn_h, pad_x=10, pad_y=10)
        hitboxes.add("repo_next", nx_x, nx_y, btn_w, btn_h, pad_x=10, pad_y=10)
        draw.line([right_x, 158, right_x + right_w, 158], fill=0, width=3)

        # 2 Business-Card-Sized Repo Cards
        rc_y = 174
        card_h = 426
        for i, repo in enumerate(visible_repos):
            _draw_repo_card(
                draw, repo, right_x, rc_y, right_w, card_h,
                highlight=(pg == 0 and i == 0),
            )
            rc_y += card_h + 26
    else:
        # PORTRAIT (1072 x 1448): Vertical XL-1 Stack (Zero < 24 px text, 1 Giant Repo Card/Page PG 1/7)
        M = 24
        UW = W - 2 * M

        # Top Quota + 2x2 Model Gauges (y=90..480)
        b1w = 390
        draw.rectangle([M, 90, M + b1w, 270], fill=244, outline=0, width=3)
        draw.text((M + 16, 104), "RESET IN", font=load_font("sans_bold", 26), fill=55)
        draw.text((M + 14, 144), snap.reset_in_str, font=load_font("sans_bold", 68), fill=0)
        draw.text((M + 16, 224), f"5h {_fmt_tok(snap.tokens_5h)} | 24h {_fmt_tok(snap.tokens_24h)}", font=load_font("mono_bold", 24), fill=15)

        gx = M + b1w + 18
        gw = UW - b1w - 18
        # Stack first 2 models right of Hero, next 2 models full width below
        cy = 90
        for m in snap.models[:2]:
            draw.text((gx, cy), m.display_name, font=load_font("sans_bold", 28), fill=0)
            right_text(draw, M + UW, cy + 3, m.right_label, font=load_font("mono_bold", 24), fill=0)
            draw_segmented_bar(draw, gx, cy + 40, gw, 34, m.fraction_5h, segments=8, gap=7)
            cy += 94

        cy2 = 286
        half_w = (UW - 20) // 2
        for idx_m, m in enumerate(snap.models[2:4]):
            mx = M + idx_m * (half_w + 20)
            draw.text((mx, cy2), m.display_name, font=load_font("sans_bold", 28), fill=0)
            right_text(draw, mx + half_w, cy2 + 3, m.right_label, font=load_font("mono_bold", 24), fill=0)
            draw_segmented_bar(draw, mx, cy2 + 40, half_w, 34, m.fraction_5h, segments=6, gap=7)

        # Middle Carousel (y=386..760, h=374 px)
        _draw_carousel_box(draw, hitboxes, snap, state.carousel_idx, M, 386, UW, 374)

        # Bottom Projects Pager + 1 Giant Card (y=780..1424)
        py = 782
        draw.text((M, py + 10), "PROJECTS", font=load_font("sans_bold", 34), fill=0)
        nx_x, btn_w, btn_h = M + UW - 160, 160, 56
        pv_x = nx_x - 116 - btn_w
        draw_button(draw, nx_x, py, btn_w, btn_h, "NEXT >", load_font("mono_bold", 25), inverted=True)
        center_text(draw, nx_x - 58, py + 13, f"{pg + 1}/{tot_pages}", font=load_font("mono_bold", 28), fill=0)
        draw_button(draw, pv_x, py, btn_w, btn_h, "< PREV", load_font("mono_bold", 25), inverted=False)
        hitboxes.add("repo_prev", pv_x, py, btn_w, btn_h, pad_x=10, pad_y=10)
        hitboxes.add("repo_next", nx_x, py, btn_w, btn_h, pad_x=10, pad_y=10)
        draw.line([M, py + 68, M + UW, py + 68], fill=0, width=3)

        if visible_repos:
            _draw_repo_card(
                draw, visible_repos[0], M, py + 86, UW, H - 24 - (py + 86),
                highlight=(pg == 0),
            )

    fb_img = rotate_for_framebuffer(img, orient)
    return img, fb_img, hitboxes


def run_self_test() -> int:
    HW_OUT_DIR.mkdir(parents=True, exist_ok=True)
    snap = build_demo_snapshot()
    saved_files: list[str] = []
    roundtrip_checks = 0

    for orient in ("land_r", "land_l", "portrait"):
        for c_idx in range(3):
            st = UIState(orientation=orient, repo_page=0, carousel_idx=c_idx, fl_intensity=0)
            logical_img, fb_img, reg = render_dashboard(snap, st)
            assert fb_img.size == (1072, 1448), fb_img.size
            assert fb_img.mode == "L"

            # Verify every registered button center round-trips through logical -> FB -> logical hit_test
            expected_actions = {
                "reader_exit",
                "force_refresh",
                "side_flip",
                "repo_prev",
                "repo_next",
                "carousel_prev",
                "carousel_next",
            }
            found_actions = {hb.action_id for hb in reg.boxes}
            assert expected_actions.issubset(found_actions), (expected_actions, found_actions)

            # Assert distinct actions never overlap in logical coordinates
            for idx_a, hb_a in enumerate(reg.boxes):
                for hb_b in reg.boxes[idx_a + 1 :]:
                    if hb_a.action_id == hb_b.action_id:
                        continue
                    overlap_x = max(hb_a.x0, hb_b.x0) <= min(hb_a.x1, hb_b.x1)
                    overlap_y = max(hb_a.y0, hb_b.y0) <= min(hb_a.y1, hb_b.y1)
                    assert not (overlap_x and overlap_y), f"Overlapping hitboxes on {orient}: {hb_a} vs {hb_b}"

            fb_boxes = reg.to_fb_boxes(orient)
            assert len(fb_boxes) == len(reg.boxes)
            for hb, fbb in zip(reg.boxes, fb_boxes):
                cx_l, cy_l = hb.center
                x_fb, y_fb = logical_to_fb(cx_l, cy_l, orient)
                assert 0 <= x_fb <= 1071 and 0 <= y_fb <= 1447, (orient, hb, x_fb, y_fb)
                assert int(fbb["x0"]) <= x_fb <= int(fbb["x1"]) and int(fbb["y0"]) <= y_fb <= int(fbb["y1"])
                back_l = fb_to_logical(x_fb, y_fb, orient)
                assert back_l == (cx_l, cy_l), (back_l, (cx_l, cy_l))
                hit = reg.hit_test_fb(x_fb, y_fb, orient)
                assert hit == hb.action_id, f"Hitbox mismatch on {orient}: {hit} != {hb.action_id}"
                roundtrip_checks += 1

            if c_idx == 0 and orient in ("land_r", "portrait"):
                out_logical = HW_OUT_DIR / f"xl1_{orient}_verified.png"
                logical_img.save(out_logical, optimize=True)
                saved_files.append(str(out_logical.relative_to(REPO_ROOT)))

    print(
        json.dumps(
            {
                "status": "VERIFIED PASS",
                "roundtrip_hitbox_assertions": roundtrip_checks,
                "saved_samples": saved_files,
            },
            indent=2,
        )
    )
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2 XL-1 adaptive e-ink renderer.")
    parser.add_argument("--self-test", action="store_true", help="Run Step 2.3 verification & export PNGs.")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(run_self_test())


if __name__ == "__main__":
    main()
