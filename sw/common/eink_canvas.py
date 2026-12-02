#!/usr/bin/env python3
"""Shared 300 PPI e-ink Pillow drawing primitives, hitbox registry, and orientation transforms."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Literal
from PIL import Image, ImageDraw, ImageFont

FB_WIDTH = 1072
FB_HEIGHT = 1448
Orientation = Literal["land_r", "land_l", "portrait"]

FONT_PATHS = {
    "sans_bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "sans_reg": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "mono_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "mono_reg": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def load_font(style: str, size: int) -> ImageFont.FreeTypeFont:
    if size < 24:
        raise ValueError(f"300 PPI legibility violation: font size {size}px < 24px minimum")
    key = (style, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(FONT_PATHS[style], size)
    return _FONT_CACHE[key]


def logical_dimensions(orient: Orientation) -> tuple[int, int]:
    if orient in ("land_r", "land_l"):
        return (FB_HEIGHT, FB_WIDTH)  # (1448, 1072)
    return (FB_WIDTH, FB_HEIGHT)  # (1072, 1448)


def logical_to_fb(x_l: int, y_l: int, orient: Orientation) -> tuple[int, int]:
    """Forward map logical UI coordinate (x_l, y_l) to PW3 physical framebuffer (0..1071, 0..1447)."""
    if orient == "portrait":
        return (x_l, y_l)
    if orient == "land_r":
        return (FB_WIDTH - 1 - y_l, x_l)
    if orient == "land_l":
        return (y_l, FB_HEIGHT - 1 - x_l)
    raise ValueError(f"Unknown orientation: {orient}")


def fb_to_logical(x_fb: int, y_fb: int, orient: Orientation) -> tuple[int, int]:
    """Inverse map PW3 cyttsp4_mt touch coordinate (0..1071, 0..1447) to logical UI canvas."""
    if orient == "portrait":
        return (x_fb, y_fb)
    if orient == "land_r":
        return (y_fb, FB_WIDTH - 1 - x_fb)
    if orient == "land_l":
        return (FB_HEIGHT - 1 - y_fb, x_fb)
    raise ValueError(f"Unknown orientation: {orient}")


def rotate_for_framebuffer(img: Image.Image, orient: Orientation) -> Image.Image:
    if orient == "portrait":
        out = img
    elif orient == "land_r":
        out = img.transpose(Image.Transpose.ROTATE_270)
    elif orient == "land_l":
        out = img.transpose(Image.Transpose.ROTATE_90)
    else:
        raise ValueError(f"Unknown orientation: {orient}")
    if out.size != (FB_WIDTH, FB_HEIGHT):
        raise AssertionError(f"Expected ({FB_WIDTH}, {FB_HEIGHT}), got {out.size}")
    return out


def encode_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


@dataclass(frozen=True)
class Hitbox:
    action_id: str
    x0: int
    y0: int
    x1: int
    y1: int

    def contains(self, x: int, y: int) -> bool:
        return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1

    @property
    def center(self) -> tuple[int, int]:
        return ((self.x0 + self.x1) // 2, (self.y0 + self.y1) // 2)


class HitboxRegistry:
    """Stores non-overlapping logical touch target rectangles for a rendered frame."""

    def __init__(self) -> None:
        self.boxes: list[Hitbox] = []

    def add(
        self,
        action_id: str,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        pad_x: int = 8,
        pad_y: int = 8,
    ) -> Hitbox:
        hb = Hitbox(action_id, x - pad_x, y - pad_y, x + w + pad_x, y + h + pad_y)
        self.boxes.append(hb)
        return hb

    def hit_test_logical(self, x_l: int, y_l: int) -> str | None:
        for hb in self.boxes:
            if hb.contains(x_l, y_l):
                return hb.action_id
        return None

    def hit_test_fb(self, x_fb: int, y_fb: int, orient: Orientation) -> str | None:
        x_l, y_l = fb_to_logical(x_fb, y_fb, orient)
        return self.hit_test_logical(x_l, y_l)

    def to_fb_boxes(self, orient: Orientation) -> list[dict[str, int | str]]:
        """Export hitboxes mapped into physical PW3 framebuffer coordinates (0..1071, 0..1447)."""
        out: list[dict[str, int | str]] = []
        for hb in self.boxes:
            p0 = logical_to_fb(hb.x0, hb.y0, orient)
            p1 = logical_to_fb(hb.x1, hb.y1, orient)
            out.append(
                {
                    "action": hb.action_id,
                    "x0": max(0, min(p0[0], p1[0])),
                    "y0": max(0, min(p0[1], p1[1])),
                    "x1": min(FB_WIDTH - 1, max(p0[0], p1[0])),
                    "y1": min(FB_HEIGHT - 1, max(p0[1], p1[1])),
                }
            )
        return out


def tw(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def th(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[3] - box[1]


def fit_text(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int
) -> str:
    if tw(draw, text, font) <= max_w:
        return text
    ell = "..."
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if tw(draw, text[:mid] + ell, font) <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return (text[:lo] + ell) if lo > 0 else ell


def wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_w: int,
    max_lines: int = 3,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if tw(draw, cand, font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    elif cur and len(lines) == max_lines:
        lines[-1] = fit_text(draw, lines[-1] + " " + cur, font, max_w)
    return lines


def right_text(
    draw: ImageDraw.ImageDraw,
    right_x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: int = 0,
) -> None:
    w = tw(draw, text, font)
    draw.text((right_x - w, y), text, font=font, fill=fill)


def center_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: int = 0,
) -> None:
    w = tw(draw, text, font)
    draw.text((cx - w // 2, y), text, font=font, fill=fill)


def draw_button(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    label: str,
    font: ImageFont.FreeTypeFont,
    *,
    inverted: bool = False,
    border: int = 2,
) -> None:
    fill = 0 if inverted else 255
    outline = 255 if (inverted and border > 0) else 0
    text_c = 255 if inverted else 0
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=border)
    tw_v = tw(draw, label, font)
    th_v = th(draw, label, font)
    draw.text(
        (x + (w - tw_v) // 2, y + (h - th_v) // 2 - 2),
        label,
        font=font,
        fill=text_c,
    )


def draw_segmented_bar(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    frac: float,
    segments: int = 8,
    gap: int = 8,
) -> None:
    seg_w = (w - gap * (segments - 1)) / segments
    filled = round(max(0.0, min(1.0, frac)) * segments)
    for i in range(segments):
        sx0 = int(round(x + i * (seg_w + gap)))
        sx1 = int(round(sx0 + seg_w))
        if i < filled:
            draw.rectangle([sx0, y, sx1, y + h], fill=0, outline=0, width=2)
        else:
            draw.rectangle([sx0, y, sx1, y + h], fill=242, outline=96, width=2)
