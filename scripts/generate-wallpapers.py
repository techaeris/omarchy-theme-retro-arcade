#!/usr/bin/env python3
"""Generate all 23 native 2880x1800 (16:10) WebP wallpapers for
"Retro Arcade — 1981 Vector Noir" (`retro-arcade`) Omarchy 4.6+ theme.

Architecture:
  - Strict aspect-ratio containment: zero stretching, squishing, or cropping of
    any source Unsplash photograph.
  - Phosphor Black (#0a0b10) canvas with subtle CRT scanline texture and deep
    cobalt-cyan dark-room vignette, smoothly settling to exact #0a0b10 along the
    outer 48px perimeter for seamless multi-monitor edge extension (16:9, 21:9,
    32:9, portrait) via scripts/adapt-wallpapers.sh.
  - Double hairline borders in Electric CRT Cyan (#00d4ff) and Arcade Amber
    Yellow (#ffc83d) with crisp pixel-bracket corner ticks.
  - 17 Offset Vector Noir Plates (ra_01..17, Odd = Art Left, Even = Art Right)
    covering every curated Unsplash photograph.
  - 6 Full-Width Centered Showcase Variants (ra_18..23) for landscape hero shots.
  - Output: crisp WebP (-quality 82, stripped EXIF/ICC metadata) plus optional
    README preview thumbnails and hero banner in assets/.

Usage:
  uv run --with pillow --with numpy python3 scripts/generate-wallpapers.py \
      --source-dir source-art \
      --output-dir backgrounds
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import math
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 2880
HEIGHT = 1800
WEBP_QUALITY = 82

# Phosphor Black & Vector Noir Palette
PHOSPHOR_BLACK = (10, 11, 16)       # #0a0b10 — Canvas base
CRT_VOID = (5, 6, 10)               # #05060a — Deep recessed bezel mat
CABINET_SHADOW = (17, 20, 32)       # #111420 — Dark surface molding
CRT_BEZEL = (26, 31, 51)            # #1a1f33 — Raised bezel
COBALT_GLOW = (29, 42, 68)          # #1d2a44 — Deep Cobalt Glow
PHOSPHOR_WHITE = (230, 237, 247)    # #e6edf7 — Primary foreground
VECTOR_WHITE = (247, 250, 255)      # #f7faff — Bright title white
SCANLINE_GRAY = (110, 123, 153)     # #6e7b99 — Muted text
MUTED_SLATE = (142, 155, 184)       # #8e9bb8 — Plate telemetry label
CRT_CYAN = (0, 212, 255)            # #00d4ff — Electric CRT Cyan primary
BRIGHT_CYAN = (94, 230, 255)        # #5ee6ff — Specular cyan
ARCADE_AMBER = (255, 200, 61)       # #ffc83d — Arcade Amber Yellow secondary
BRIGHT_AMBER = (255, 217, 112)      # #ffd970 — Bright amber
LASER_RED = (255, 42, 85)           # #ff2a55 — Laser Red
NEON_MAGENTA = (217, 38, 169)       # #d926a9 — Neon Coin-Op Magenta
PHOSPHOR_GREEN = (34, 229, 139)     # #22e58b — Phosphor Green

HEX_BG = "#0a0b10"
HEX_VOID = "#05060a"
HEX_SURFACE = "#111420"
HEX_BEZEL = "#1a1f33"
HEX_CYAN = "#00d4ff"
HEX_BRIGHT_CYAN = "#5ee6ff"
HEX_AMBER = "#ffc83d"
HEX_BRIGHT_AMBER = "#ffd970"
HEX_RED = "#ff2a55"
HEX_MAGENTA = "#d926a9"
HEX_GREEN = "#22e58b"
HEX_WHITE = "#f7faff"
HEX_FG = "#e6edf7"
HEX_MUTED = "#6e7b99"
HEX_SLATE = "#8e9bb8"

TITLE_LINE_1 = "RETRO"
TITLE_LINE_2 = "ARCADE"
TITLE_SINGLE = "RETRO ARCADE"
SUBTITLE_TEXT = "1981 VECTOR NOIR • PHOSPHOR BLACK"
BUILT_BY_TEXT = "built by TECHAERIS"


@dataclass(frozen=True)
class PlateSpec:
    plate_num: int
    slug: str
    filename: str
    layout: str  # "offset_left", "offset_right", "showcase"
    stage_label: str
    credit: str


PLATES: list[PlateSpec] = [
    # --- 17 Offset Vector Noir Plates (Odd = Art Left, Even = Art Right) ---
    PlateSpec(1,  "arcade_cabinet_row_left",     "branden-skeli-SwMvGB_5nk4-unsplash.jpg",       "offset_left",  "ARCADE CABINET ROW",        "Branden Skeli"),
    PlateSpec(2,  "neon_crt_workstation_right",  "lorenzo-herrera-p0j-mE6mGo4-unsplash.jpg",     "offset_right", "NEON CRT WORKSTATION",      "Lorenzo Herrera"),
    PlateSpec(3,  "frogger_midnight_arcade_left","ben-neale-zpxKdH_xNSI-unsplash.jpg",           "offset_left",  "MIDNIGHT COIN-OP HALL",     "Ben Neale"),
    PlateSpec(4,  "galaga_cabinet_glow_right",   "george-flowers-PjcIWKTopCE-unsplash.jpg",      "offset_right", "GALAGA PHOSPHOR CABINET",   "George Flowers"),
    PlateSpec(5,  "vector_terminal_glow_left",   "lorenzo-herrera-VFiQvZPlm2k-unsplash.jpg",     "offset_left",  "DUAL-TONE CRT TERMINAL",    "Lorenzo Herrera"),
    PlateSpec(6,  "gameboy_noir_silhouette_right","guillaume-coupy-Zdkn765eMZs-unsplash.jpg",    "offset_right", "HANDHELD NOIR SILHOUETTE",  "Guillaume Coupy"),
    PlateSpec(7,  "commodore_64_midnight_left",  "alexander-grigoryev-YSEp8dLK8K8-unsplash.jpg", "offset_left",  "COMMODORE 64 DESK",         "Alexander Grigoryev"),
    PlateSpec(8,  "sega_crt_stack_right",        "ivan-rudoy-H1CzGhDhSAY-unsplash.jpg",          "offset_right", "SEGA NEON CRT STACK",       "Ivan Rudoy"),
    PlateSpec(9,  "atari_cx40_joystick_left",    "phil-strahl-Cv0E78BiCvc-unsplash.jpg",         "offset_left",  "ATARI CX40 JOYSTICK",       "Phil Strahl"),
    PlateSpec(10, "sega_master_pad_right",       "nik-ViFOxRiPT7Q-unsplash.jpg",                 "offset_right", "MASTER SYSTEM CONTROL PAD", "Nik"),
    PlateSpec(11, "neon_crt_lounge_left",        "olena-bohovyk-U4Mpfqrt-_k-unsplash.jpg",       "offset_left",  "NEON CRT LOUNGE",           "Olena Bohovyk"),
    PlateSpec(12, "crt_platformer_row_right",    "ivan-rudoy-cJjkxNyCnPE-unsplash.jpg",          "offset_right", "16-BIT CRT LINEUP",         "Ivan Rudoy"),
    PlateSpec(13, "arcade_nook_cabinet_left",    "grigorii-shcheglov-1kN3iOMaE7E-unsplash.jpg",  "offset_left",  "HORIZON CABINET NOOK",      "Grigorii Shcheglov"),
    PlateSpec(14, "sega_battletoads_stack_right","tasha-kostyuk-wPoDpsEEWdc-unsplash.jpg",       "offset_right", "BATTLETOADS CRT WALL",      "Tasha Kostyuk"),
    PlateSpec(15, "handheld_pixel_desk_left",    "branden-skeli-ssVt_BoJV2U-unsplash.jpg",       "offset_left",  "PIXEL DESK GLOW",           "Branden Skeli"),
    PlateSpec(16, "neon_alley_crt_right",        "ciaran-o-brien-Xvxu4Temztk-unsplash.jpg",      "offset_right", "MIDNIGHT ALLEY ARCADE",     "Ciaran O'Brien"),
    PlateSpec(17, "n64_crt_kiosk_left",          "aaron-douglas-EJWVxOpVgc8-unsplash.jpg",       "offset_left",  "RETRO CRT KIOSK",           "Aaron Douglas"),

    # --- 6 Full-Width Centered "Showcase" Variants (Landscape Hero Shots) ---
    PlateSpec(18, "showcase_arcade_cabinet_row",     "branden-skeli-SwMvGB_5nk4-unsplash.jpg",       "showcase", "ARCADE CABINET ROW",     "Branden Skeli"),
    PlateSpec(19, "showcase_neon_crt_workstation",   "lorenzo-herrera-p0j-mE6mGo4-unsplash.jpg",     "showcase", "NEON CRT WORKSTATION",   "Lorenzo Herrera"),
    PlateSpec(20, "showcase_frogger_midnight_arcade","ben-neale-zpxKdH_xNSI-unsplash.jpg",           "showcase", "MIDNIGHT COIN-OP HALL",  "Ben Neale"),
    PlateSpec(21, "showcase_vector_terminal_glow",   "lorenzo-herrera-VFiQvZPlm2k-unsplash.jpg",     "showcase", "DUAL-TONE CRT TERMINAL", "Lorenzo Herrera"),
    PlateSpec(22, "showcase_commodore_64_midnight",  "alexander-grigoryev-YSEp8dLK8K8-unsplash.jpg", "showcase", "COMMODORE 64 DESK",      "Alexander Grigoryev"),
    PlateSpec(23, "showcase_neon_crt_lounge",        "olena-bohovyk-U4Mpfqrt-_k-unsplash.jpg",       "showcase", "NEON CRT LOUNGE",        "Olena Bohovyk"),
]


def resolve_font_path(candidates: list[str], fallback_pattern: str) -> str:
    for name in candidates:
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}\n%{family}", name],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip().splitlines()
            if len(out) >= 2 and Path(out[0]).is_file():
                base = name.split(":")[0].lower()
                if base in out[1].lower():
                    return out[0]
        except Exception:
            continue
    out = subprocess.check_output(
        ["fc-match", "-f", "%{file}", fallback_pattern],
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()
    if out and Path(out).is_file():
        return out
    raise RuntimeError(f"Could not resolve font for {candidates}")


class FontBank:
    def __init__(self) -> None:
        self.display_bold = resolve_font_path(
            [
                "JetBrainsMono Nerd Font:style=ExtraBold",
                "JetBrainsMono Nerd Font:style=Bold",
                "Adwaita Mono:weight=bold",
                "DejaVu Sans Mono:style=Bold",
                "Liberation Mono:style=Bold",
            ],
            "monospace:bold",
        )
        self.sub_sans = resolve_font_path(
            [
                "JetBrainsMono Nerd Font:style=SemiBold",
                "JetBrainsMono Nerd Font:style=Medium",
                "Adwaita Sans:weight=medium",
                "Liberation Sans:style=Bold",
            ],
            "sans:bold",
        )
        self.mono_med = resolve_font_path(
            [
                "JetBrainsMono Nerd Font:style=Regular",
                "Adwaita Mono:weight=regular",
                "Liberation Mono",
            ],
            "monospace",
        )
        self.mono_bold = resolve_font_path(
            [
                "JetBrainsMono Nerd Font:style=Bold",
                "Adwaita Mono:weight=bold",
                "Liberation Mono:style=Bold",
            ],
            "monospace:bold",
        )
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def get(self, kind: str, size: int) -> ImageFont.FreeTypeFont:
        key = (kind, size)
        if key not in self._cache:
            self._cache[key] = ImageFont.truetype(getattr(self, kind), size)
        return self._cache[key]


def measure_tracked(font: ImageFont.FreeTypeFont, text: str, tracking: float) -> tuple[float, float]:
    if not text:
        return 0.0, 0.0
    total_w = 0.0
    max_h = 0.0
    for i, ch in enumerate(text):
        bbox = font.getbbox(ch)
        total_w += font.getlength(ch) + (tracking if i < len(text) - 1 else 0.0)
        max_h = max(max_h, bbox[3] - bbox[1])
    return total_w, max_h


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
    tracking: float = 0.0,
    align: str = "left",
) -> float:
    total_w, _ = measure_tracked(font, text, tracking)
    x, y = pos
    if align == "center":
        x -= total_w / 2.0
    elif align == "right":
        x -= total_w
    cur_x = x
    for i, ch in enumerate(text):
        draw.text((cur_x, y), ch, font=font, fill=fill)
        cur_x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0.0)
    return total_w


def render_svg_image(svg_markup: str, width: int, height: int) -> Image.Image:
    """Rasterize crisp vector SVG markup at exact pixel dimensions via rsvg-convert."""
    proc = subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height)],
        input=svg_markup.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return Image.open(io.BytesIO(proc.stdout)).convert("RGBA")


# ---------------------------------------------------------------------------
# 1. Phosphor Black (#0a0b10) CRT Canvas with Subtle Scanline Texture
# ---------------------------------------------------------------------------

def make_crt_canvas(seed: int, layout: str) -> Image.Image:
    """Create a Phosphor Black (#0a0b10) dark-room CRT canvas with subtle
    horizontal scanlines and a restrained cobalt-cyan phosphor glow behind the
    framed artwork plate.

    Outer 48px perimeter smoothly settles to exact #0a0b10 so external monitor
    edge extension (16:9, 21:9, 32:9, portrait) is 100% seamless and borderless.
    """
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)

    # Smooth edge fade -> exact #0a0b10 along outer 48px perimeter
    edge_x = np.minimum(xx, WIDTH - 1 - xx)
    edge_y = np.minimum(yy, HEIGHT - 1 - yy)
    edge_mask = np.clip(np.minimum(edge_x, edge_y) / 48.0, 0.0, 1.0)

    # Subtle CRT phosphor bloom behind artwork focal zone
    cx = 0.34 if layout == "offset_left" else (0.66 if layout == "offset_right" else 0.50)
    cy = 0.49 if layout != "showcase" else 0.43
    nx = (xx / WIDTH) - cx
    ny = (yy / HEIGHT) - cy
    dist = np.sqrt((nx * 1.05) ** 2 + (ny * 1.25) ** 2)
    cyan_glow = (np.clip(1.0 - dist / 0.80, 0.0, 1.0) ** 2.3) * edge_mask

    # Secondary faint warm amber counterweight behind the typography/crest column
    if layout == "offset_left":
        tx, ty = 0.78, 0.48
    elif layout == "offset_right":
        tx, ty = 0.22, 0.48
    else:
        tx, ty = 0.50, 0.84
    tdist = np.sqrt((((xx / WIDTH) - tx) * 1.35) ** 2 + (((yy / HEIGHT) - ty) * 1.35) ** 2)
    amber_glow = (np.clip(1.0 - tdist / 0.55, 0.0, 1.0) ** 2.5) * edge_mask

    # Outer dark-room CRT vignette inside the border
    dist_center = np.sqrt(((xx / WIDTH) - 0.5) ** 2 + ((yy / HEIGHT) - 0.5) ** 2)
    vignette_dark = np.clip((dist_center - 0.34) / 0.42, 0.0, 1.0) * edge_mask

    # Crisp 4px CRT scanline cadence (subtle dark-room texture, zero moire)
    scanline = np.where((yy.astype(np.int32) % 4) < 2, 1.0, -1.0).astype(np.float32) * 1.45 * edge_mask

    # Ultra-fine dark phosphor aperture grain
    fine_grain = rng.normal(0.0, 0.75, size=(HEIGHT, WIDTH)).astype(np.float32) * edge_mask

    r = PHOSPHOR_BLACK[0] + cyan_glow * 3.0 + amber_glow * 4.2 - vignette_dark * 3.0 + scanline * 0.75 + fine_grain * 0.7
    g = PHOSPHOR_BLACK[1] + cyan_glow * 8.5 + amber_glow * 3.2 - vignette_dark * 3.2 + scanline * 0.90 + fine_grain * 0.75
    b = PHOSPHOR_BLACK[2] + cyan_glow * 14.5 + amber_glow * 1.6 - vignette_dark * 4.5 + scanline * 1.15 + fine_grain * 0.85

    arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


# ---------------------------------------------------------------------------
# 2. Artwork Preparation (Zero-Distortion Aspect Containment)
# ---------------------------------------------------------------------------

def prepare_artwork(
    src_path: Path,
    max_w: int,
    max_h: int,
    seed: int,
) -> tuple[Image.Image, float, float]:
    """Load source Unsplash photograph and scale strictly preserving native aspect ratio.

    Returns (prepared_rgb_image, native_aspect_ratio, rendered_aspect_ratio).
    Zero stretching, zero squishing, zero cropping.
    """
    with Image.open(src_path) as raw:
        rgb = raw.convert("RGB")
        src_w, src_h = rgb.size

    native_ar = src_w / src_h
    scale = min(max_w / src_w, max_h / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))

    if new_w > max_w:
        new_w = max_w
        new_h = max(1, int(round(new_w / native_ar)))
    if new_h > max_h:
        new_h = max_h
        new_w = max(1, int(round(new_h * native_ar)))

    resized = rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)
    rendered_ar = new_w / new_h

    # Subtle micro-grain for dark-room photographic cohesion
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, 0.0025, size=(new_h, new_w, 1)).astype(np.float32)
    arr = np.clip(arr + grain, 0.0, 1.0)
    return Image.fromarray((arr * 255.0).astype(np.uint8), mode="RGB"), native_ar, rendered_ar


# ---------------------------------------------------------------------------
# 3. Vector Noir SVG Emblems: Corner Ship Badge, 1981 Crest & CRT HUD Strip
# ---------------------------------------------------------------------------

def make_corner_ship_svg() -> str:
    """Small crisp vector pixel-ship / reticle badge for upper corner of artwork panel."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="84" height="84" viewBox="0 0 84 84">
  <defs>
    <linearGradient id="shipCyan" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{HEX_WHITE}"/>
      <stop offset="45%" stop-color="{HEX_BRIGHT_CYAN}"/>
      <stop offset="100%" stop-color="{HEX_CYAN}"/>
    </linearGradient>
  </defs>
  <!-- Crisp pixel corner brackets -->
  <path d="M 10 22 L 10 10 L 22 10 M 62 10 L 74 10 L 74 22 M 10 62 L 10 74 L 22 74 M 62 74 L 74 74 L 74 62"
        fill="none" stroke="{HEX_AMBER}" stroke-width="2.2" stroke-linecap="square"/>
  <!-- Vector delta starfighter -->
  <polygon points="42,16 62,56 49,49 42,58 35,49 22,56" fill="{HEX_BG}" fill-opacity="0.88" stroke="url(#shipCyan)" stroke-width="2.4" stroke-linejoin="miter"/>
  <polygon points="42,24 51,45 42,41 33,45" fill="{HEX_CYAN}" fill-opacity="0.28"/>
  <line x1="42" y1="22" x2="42" y2="48" stroke="{HEX_WHITE}" stroke-width="1.6"/>
  <rect x="39" y="59" width="6" height="6" fill="{HEX_AMBER}"/>
  <rect x="40" y="13" width="4" height="4" fill="{HEX_RED}"/>
</svg>"""


def make_arcade_crest_svg(size: int = 320) -> str:
    """Octagonal 1981 Vector Noir CRT targeting crest with wireframe delta ship,
    cyan/amber registration rings, pixel ticks, and 1981 coin-op telemetry.
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 340 340">
  <defs>
    <linearGradient id="crestCyan" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{HEX_WHITE}"/>
      <stop offset="35%" stop-color="{HEX_BRIGHT_CYAN}"/>
      <stop offset="100%" stop-color="{HEX_CYAN}"/>
    </linearGradient>
    <linearGradient id="crestAmber" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{HEX_BRIGHT_AMBER}"/>
      <stop offset="100%" stop-color="{HEX_AMBER}"/>
    </linearGradient>
    <radialGradient id="crtCore" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="#17243d" stop-opacity="0.90"/>
      <stop offset="100%" stop-color="{HEX_BG}" stop-opacity="0.96"/>
    </radialGradient>
  </defs>

  <!-- Outer octagonal vector CRT housing -->
  <polygon points="112,24 228,24 316,112 316,228 228,316 112,316 24,228 24,112"
           fill="url(#crtCore)" stroke="{HEX_CYAN}" stroke-width="2.4"/>
  <polygon points="118,34 222,34 306,118 306,222 222,306 118,306 34,222 34,118"
           fill="none" stroke="{HEX_AMBER}" stroke-width="1.2" opacity="0.78"/>

  <!-- Subtle internal CRT radar grid & targeting ring -->
  <circle cx="170" cy="170" r="106" fill="none" stroke="{HEX_CYAN}" stroke-width="1.1" stroke-dasharray="6 5" opacity="0.52"/>
  <circle cx="170" cy="170" r="76" fill="none" stroke="{HEX_MUTED}" stroke-width="0.9" opacity="0.45"/>
  <line x1="56" y1="170" x2="100" y2="170" stroke="{HEX_CYAN}" stroke-width="1.4" opacity="0.75"/>
  <line x1="240" y1="170" x2="284" y2="170" stroke="{HEX_CYAN}" stroke-width="1.4" opacity="0.75"/>
  <line x1="170" y1="54" x2="170" y2="86" stroke="{HEX_AMBER}" stroke-width="1.4" opacity="0.80"/>
  <line x1="170" y1="254" x2="170" y2="286" stroke="{HEX_AMBER}" stroke-width="1.4" opacity="0.80"/>

  <!-- Pixel registration squares on cardinal points -->
  <rect x="167" y="18" width="6" height="6" fill="{HEX_AMBER}"/>
  <rect x="167" y="316" width="6" height="6" fill="{HEX_AMBER}"/>
  <rect x="18" y="167" width="6" height="6" fill="{HEX_CYAN}"/>
  <rect x="316" y="167" width="6" height="6" fill="{HEX_CYAN}"/>

  <!-- Upper & lower telemetry text inside octagon -->
  <text x="170" y="70" text-anchor="middle" dominant-baseline="central"
        font-family="JetBrainsMono Nerd Font, Adwaita Mono, monospace"
        font-size="14" font-weight="700" letter-spacing="4" fill="{HEX_AMBER}">1981 // VECTOR</text>
  <text x="170" y="272" text-anchor="middle" dominant-baseline="central"
        font-family="JetBrainsMono Nerd Font, Adwaita Mono, monospace"
        font-size="12.5" font-weight="600" letter-spacing="3.5" fill="{HEX_SLATE}">INSERT COIN</text>

  <!-- Central Vector Delta Starfighter -->
  <!-- Laser pulse -->
  <rect x="168" y="92" width="4" height="14" fill="{HEX_RED}"/>
  <rect x="168" y="110" width="4" height="6" fill="{HEX_BRIGHT_AMBER}"/>
  <!-- Outer hull -->
  <polygon points="170,118 228,214 194,200 170,224 146,200 112,214"
           fill="{HEX_SURFACE}" stroke="url(#crestCyan)" stroke-width="3.0" stroke-linejoin="miter"/>
  <!-- Inner vector facets -->
  <polygon points="170,132 204,194 170,182 136,194"
           fill="{HEX_CYAN}" fill-opacity="0.18" stroke="{HEX_CYAN}" stroke-width="1.3"/>
  <polygon points="170,148 184,180 170,174 156,180"
           fill="url(#crestAmber)" fill-opacity="0.92"/>
  <line x1="170" y1="122" x2="170" y2="220" stroke="{HEX_WHITE}" stroke-width="1.4" opacity="0.88"/>
  <!-- Wingtip pixel blasters -->
  <rect x="108" y="196" width="6" height="14" fill="{HEX_AMBER}"/>
  <rect x="226" y="196" width="6" height="14" fill="{HEX_AMBER}"/>
  <!-- Twin vector thruster pips -->
  <rect x="155" y="226" width="8" height="8" fill="{HEX_AMBER}"/>
  <rect x="177" y="226" width="8" height="8" fill="{HEX_AMBER}"/>
  <rect x="166" y="234" width="8" height="8" fill="{HEX_MAGENTA}"/>
</svg>"""


def make_vector_hud_svg(width: int = 840, height: int = 128) -> str:
    """Horizontal 1981 Vector Noir CRT HUD strip featuring wireframe horizon grid,
    arcade score telemetry, and 3 pixel-ship life indicators.
    """
    vb_w = 840
    vb_h = 128
    els: list[str] = []

    # Outer recessed CRT telemetry bar
    els.append(
        f'<rect x="14" y="18" width="812" height="92" fill="{HEX_SURFACE}" fill-opacity="0.68" '
        f'stroke="{HEX_CYAN}" stroke-opacity="0.52" stroke-width="1.4"/>'
    )
    els.append(
        f'<rect x="19" y="23" width="802" height="82" fill="none" '
        f'stroke="{HEX_AMBER}" stroke-opacity="0.34" stroke-width="0.9"/>'
    )

    # Pixel-bracket corner ticks on HUD box
    for (cx, cy, sx, sy) in [(14, 18, 1, 1), (826, 18, -1, 1), (14, 110, 1, -1), (826, 110, -1, -1)]:
        els.append(
            f'<path d="M {cx} {cy + sy * 14} L {cx} {cy} L {cx + sx * 14} {cy}" '
            f'fill="none" stroke="{HEX_AMBER}" stroke-width="2.2"/>'
        )

    # Left section: 3 mini vector starfighter life icons
    for idx in range(3):
        sx = 54 + idx * 36
        sy = 64
        col = HEX_CYAN if idx < 2 else HEX_AMBER
        els.append(
            f'<polygon points="{sx},{sy-14} {sx+11},{sy+10} {sx},{sy+4} {sx-11},{sy+10}" '
            f'fill="{HEX_BG}" stroke="{col}" stroke-width="1.6"/>'
        )
        els.append(f'<rect x="{sx-1.5}" y="{sy+9}" width="3" height="3" fill="{HEX_AMBER}"/>')

    # Center section: subtle perspective vector horizon wireframe grid
    gx0, gx1 = 196, 624
    gy_top, gy_bot = 36, 94
    # Horizontal perspective lines
    for frac in (0.0, 0.25, 0.55, 0.80, 1.0):
        y = gy_top + (gy_bot - gy_top) * frac
        op = 0.24 + frac * 0.34
        els.append(
            f'<line x1="{gx0}" y1="{y:.1f}" x2="{gx1}" y2="{y:.1f}" '
            f'stroke="{HEX_CYAN}" stroke-opacity="{op:.2f}" stroke-width="1.0"/>'
        )
    # Converging radial grid rays from center vanishing point
    vp_x, vp_y = (gx0 + gx1) / 2.0, gy_top - 32.0
    for i in range(9):
        bx = gx0 + (gx1 - gx0) * (i / 8.0)
        # Clip ray from (vp_x, vp_y) to (bx, gy_bot) at y = gy_top
        t = (gy_top - vp_y) / (gy_bot - vp_y)
        tx = vp_x + (bx - vp_x) * t
        els.append(
            f'<line x1="{tx:.1f}" y1="{gy_top}" x2="{bx:.1f}" y2="{gy_bot}" '
            f'stroke="{HEX_CYAN}" stroke-opacity="0.34" stroke-width="1.0"/>'
        )
    # Amber oscilloscope vector peak line riding above the horizon
    els.append(
        f'<polyline points="204,54 252,54 276,41 304,54 364,54 392,37 410,58 428,35 456,54 522,54 548,43 572,54 616,54" '
        f'fill="none" stroke="{HEX_AMBER}" stroke-width="1.8" stroke-opacity="0.90"/>'
    )

    # Right section: crisp 1981 coin-op telemetry readout
    els.append(
        f'<text x="652" y="54" font-family="JetBrainsMono Nerd Font, Adwaita Mono, monospace" '
        f'font-size="13.5" font-weight="700" letter-spacing="2" fill="{HEX_AMBER}">HI 198100</text>'
    )
    els.append(
        f'<text x="652" y="78" font-family="JetBrainsMono Nerd Font, Adwaita Mono, monospace" '
        f'font-size="12" font-weight="600" letter-spacing="2" fill="{HEX_BRIGHT_CYAN}">1UP // CR 01</text>'
    )
    # Tiny phosphor status dots
    els.append(f'<rect x="786" y="45" width="7" height="7" fill="{HEX_GREEN}"/>')
    els.append(f'<rect x="786" y="59" width="7" height="7" fill="{HEX_CYAN}"/>')
    els.append(f'<rect x="786" y="73" width="7" height="7" fill="{HEX_RED}"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {vb_w} {vb_h}">
  {''.join(els)}
</svg>"""


# ---------------------------------------------------------------------------
# 4. Outer Double Cyan/Amber Hairline Frame with Pixel-Bracket Corner Ticks
# ---------------------------------------------------------------------------

def draw_outer_vector_frame(canvas: Image.Image) -> Image.Image:
    """Draw double hairline borders in #00d4ff (Electric CRT Cyan) and #ffc83d
    (Arcade Amber Yellow) with crisp pixel-bracket corner ticks inset past the
    48px seamless #0a0b10 perimeter.
    """
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Keeps outer 48px exact #0a0b10 for seamless multi-monitor extension
    o0, o1 = 58, 68
    bx0, by0, bx1, by1 = o0, o0, WIDTH - 1 - o0, HEIGHT - 1 - o0
    ix0, iy0, ix1, iy1 = o1, o1, WIDTH - 1 - o1, HEIGHT - 1 - o1

    d.rectangle([bx0, by0, bx1, by1], outline=(*CRT_CYAN, 175), width=1)
    d.rectangle([ix0, iy0, ix1, iy1], outline=(*ARCADE_AMBER, 115), width=1)

    # Pixel-bracket corner ticks & micro registration pips at all four corners
    tick_outer = 28
    tick_inner = 14
    cyan_hi = (*BRIGHT_CYAN, 240)
    amber_hi = (*ARCADE_AMBER, 235)

    for (cx, cy, sx, sy) in [
        (bx0, by0, 1, 1),
        (bx1, by0, -1, 1),
        (bx0, by1, 1, -1),
        (bx1, by1, -1, -1),
    ]:
        # Outer Electric CRT Cyan pixel L-bracket
        d.line([(cx, cy), (cx + sx * tick_outer, cy)], fill=cyan_hi, width=2)
        d.line([(cx, cy), (cx, cy + sy * tick_outer)], fill=cyan_hi, width=2)
        # Stepped inner pixel-bracket in Arcade Amber Yellow
        ax, ay = cx + sx * 10, cy + sy * 10
        d.line([(ax, ay), (ax + sx * tick_inner, ay)], fill=amber_hi, width=2)
        d.line([(ax, ay), (ax, ay + sy * tick_inner)], fill=amber_hi, width=2)
        # 4x4 pixel registration block tucked between the two brackets
        px = cx + sx * 4
        py = cy + sy * 4
        x_lo, x_hi = min(px, px + sx * 3), max(px, px + sx * 3)
        y_lo, y_hi = min(py, py + sy * 3), max(py, py + sy * 3)
        d.rectangle([x_lo, y_lo, x_hi, y_hi], fill=amber_hi)

    return Image.alpha_composite(canvas, ov)


def add_drop_shadow(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    blur: int = 38,
    alpha: int = 220,
    offset: tuple[int, int] = (0, 16),
) -> Image.Image:
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    x0, y0, x1, y1 = box
    ox, oy = offset
    sd.rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], fill=(2, 3, 6, alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(canvas, shadow)


def mount_vector_panel(
    canvas: Image.Image,
    panel_box: tuple[int, int, int, int],
    art_img: Image.Image,
    badge_img: Image.Image,
    double_border: bool = False,
    badge_corner: str = "top_right",
) -> Image.Image:
    """Mount uncropped Unsplash photograph inside a dark CRT bezel mat framed by
    double hairline #00d4ff / #ffc83d borders and pixel-bracket corner ticks.
    """
    px0, py0, px1, py1 = panel_box
    canvas = add_drop_shadow(canvas, panel_box, blur=42, alpha=230, offset=(0, 16))

    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Extra outer bezel double hairline for centered Showcase hero variants
    if double_border:
        d.rectangle([px0 - 14, py0 - 14, px1 + 14, py1 + 14], outline=(*CRT_CYAN, 185), width=1)
        d.rectangle([px0 - 8, py0 - 8, px1 + 8, py1 + 8], outline=(*CABINET_SHADOW, 255), width=5)
        d.rectangle([px0 - 8, py0 - 8, px1 + 8, py1 + 8], outline=(*ARCADE_AMBER, 155), width=1)

    # Cabinet Shadow outer bezel molding + Electric CRT Cyan outer hairline
    d.rectangle([px0, py0, px1, py1], fill=(*CABINET_SHADOW, 255))
    d.rectangle([px0, py0, px1, py1], outline=(*CRT_CYAN, 185), width=1)

    molding_w = 16
    mat_x0, mat_y0 = px0 + molding_w, py0 + molding_w
    mat_x1, mat_y1 = px1 - molding_w, py1 - molding_w

    # Recessed CRT void mat + Arcade Amber hairline border
    d.rectangle([mat_x0, mat_y0, mat_x1, mat_y1], fill=(*CRT_VOID, 255))
    d.rectangle([mat_x0, mat_y0, mat_x1, mat_y1], outline=(*ARCADE_AMBER, 210), width=1)

    # Pixel-bracket registration ticks around the panel frame
    tick_len = 18
    gap = 10
    reg_pad = 16 if double_border else 0
    rx0, ry0, rx1, ry1 = px0 - reg_pad, py0 - reg_pad, px1 + reg_pad, py1 + reg_pad
    tick_cyan = (*CRT_CYAN, 185)
    tick_amber = (*ARCADE_AMBER, 210)
    for (cx, cy, sx, sy) in [
        (rx0, ry0, -1, -1),
        (rx1, ry0, 1, -1),
        (rx0, ry1, -1, 1),
        (rx1, ry1, 1, 1),
    ]:
        # Outer detached pixel-bracket L-tick
        ox, oy = cx + sx * gap, cy + sy * gap
        d.line([(ox, oy), (ox + sx * tick_len, oy)], fill=tick_cyan, width=2)
        d.line([(ox, oy), (ox, oy + sy * tick_len)], fill=tick_cyan, width=2)
        d.rectangle(
            [min(ox, ox - sx * 3), min(oy, oy - sy * 3), max(ox, ox - sx * 3), max(oy, oy - sy * 3)],
            fill=tick_amber,
        )

    canvas = Image.alpha_composite(canvas, ov)

    # Center strictly aspect-ratio-preserved photograph inside the recessed mat
    aw, ah = art_img.size
    inner_w = mat_x1 - mat_x0
    inner_h = mat_y1 - mat_y0
    ax = mat_x0 + (inner_w - aw) // 2
    ay = mat_y0 + (inner_h - ah) // 2

    canvas.paste(art_img.convert("RGBA"), (ax, ay))

    # Crisp double hairline directly hugging the photograph (#00d4ff + #ffc83d corner ticks)
    art_edge = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ad = ImageDraw.Draw(art_edge)
    ad.rectangle([ax - 2, ay - 2, ax + aw + 1, ay + ah + 1], outline=(*CRT_CYAN, 235), width=2)
    ad.rectangle([mat_x0, mat_y0, mat_x1, mat_y1], outline=(*ARCADE_AMBER, 195), width=1)

    # Subtle pixel-ship badge positioned in upper corner of the photograph
    bw, bh = badge_img.size
    if badge_corner == "top_right":
        bx = ax + aw - bw - 14
    else:
        bx = ax + 14
    by = ay + 14

    halo = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.rectangle([bx - 6, by - 6, bx + bw + 6, by + bh + 6], fill=(10, 11, 16, 145))
    halo = halo.filter(ImageFilter.GaussianBlur(8))
    canvas = Image.alpha_composite(canvas, halo)
    canvas = Image.alpha_composite(canvas, art_edge)
    canvas.alpha_composite(badge_img, (bx, by))
    return canvas


# ---------------------------------------------------------------------------
# 5. Layout A: Offset Vector Noir (~59% Framed Artwork / ~41% Telemetry Column)
# ---------------------------------------------------------------------------

def render_offset_plate(
    spec: PlateSpec,
    src_path: Path,
    fonts: FontBank,
    crest_img: Image.Image,
    hud_img: Image.Image,
    badge_img: Image.Image,
) -> tuple[Image.Image, float, float]:
    canvas = make_crt_canvas(seed=198100 + spec.plate_num * 53, layout=spec.layout)
    canvas = draw_outer_vector_frame(canvas)

    margin_x = 132
    margin_y = 122
    gutter = 86

    usable_w = WIDTH - margin_x * 2 - gutter
    panel_w = int(round(usable_w * 0.59))
    typo_w = usable_w - panel_w
    panel_h = HEIGHT - margin_y * 2

    if spec.layout == "offset_left":
        panel_x0 = margin_x
        typo_x0 = panel_x0 + panel_w + gutter
        badge_corner = "top_right"
    else:
        typo_x0 = margin_x
        panel_x0 = typo_x0 + typo_w + gutter
        badge_corner = "top_left"

    zone_box = (panel_x0, margin_y, panel_x0 + panel_w, margin_y + panel_h)

    frame_pad = 34
    max_art_w = panel_w - frame_pad * 2
    max_art_h = panel_h - frame_pad * 2

    art_img, native_ar, rendered_ar = prepare_artwork(
        src_path=src_path,
        max_w=max_art_w,
        max_h=max_art_h,
        seed=1981 + spec.plate_num * 23,
    )

    aw, ah = art_img.size
    fitted_w = aw + frame_pad * 2
    fitted_h = ah + frame_pad * 2
    zx0, zy0, zx1, zy1 = zone_box
    fx0 = zx0 + ((zx1 - zx0) - fitted_w) // 2
    fy0 = zy0 + ((zy1 - zy0) - fitted_h) // 2
    panel_box = (fx0, fy0, fx0 + fitted_w, fy0 + fitted_h)

    canvas = mount_vector_panel(
        canvas,
        panel_box,
        art_img,
        badge_img=badge_img,
        double_border=False,
        badge_corner=badge_corner,
    )

    # --- ~41% Vector Noir Typography & HUD Column ---
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    typo_cx = typo_x0 + typo_w / 2.0

    f_title = fonts.get("display_bold", 104)
    f_sub = fonts.get("sub_sans", 24)
    f_plate = fonts.get("mono_bold", 21)
    f_sig = fonts.get("mono_med", 20)

    title_tracking = 16.0
    for line in (TITLE_LINE_1, TITLE_LINE_2):
        tw, _ = measure_tracked(f_title, line, title_tracking)
        if tw > typo_w - 48:
            sc = (typo_w - 48) / tw
            f_title = fonts.get("display_bold", int(104 * sc))
            title_tracking *= sc

    sub_tracking = 4.2
    sw, _ = measure_tracked(f_sub, SUBTITLE_TEXT, sub_tracking)
    if sw > typo_w - 36:
        sc = (typo_w - 36) / sw
        f_sub = fonts.get("sub_sans", int(24 * sc))
        sub_tracking *= sc

    plate_label = f"STAGE {spec.plate_num:02d} // {spec.stage_label}"
    plate_tracking = 3.0
    pw, _ = measure_tracked(f_plate, plate_label, plate_tracking)
    if pw > typo_w - 36:
        sc = (typo_w - 36) / pw
        f_plate = fonts.get("mono_bold", int(21 * sc))
        plate_tracking *= sc

    crest_w, crest_h = crest_img.size
    hud_w, hud_h = hud_img.size

    line1_h = f_title.getbbox(TITLE_LINE_1)[3]
    line2_h = f_title.getbbox(TITLE_LINE_2)[3]
    gap_crest_title = 44
    gap_title_lines = 16
    gap_title_sub = 36
    sub_h = 30
    gap_sub_rule = 34
    gap_rule_plate = 34
    plate_h = 26
    gap_plate_hud = 62

    total_h = (
        crest_h
        + gap_crest_title
        + line1_h
        + gap_title_lines
        + line2_h
        + gap_title_sub
        + sub_h
        + gap_sub_rule
        + 2
        + gap_rule_plate
        + plate_h
        + gap_plate_hud
        + hud_h
    )
    cur_y = (HEIGHT - total_h) / 2.0 - 14.0

    # 1. Octagonal 1981 Vector Noir Starfighter Crest
    ov.alpha_composite(crest_img, (int(round(typo_cx - crest_w / 2.0)), int(round(cur_y))))
    cur_y += crest_h + gap_crest_title

    # 2. Title: "RETRO / ARCADE" in Vector White (#f7faff) with crisp cyan phosphor offset
    draw_tracked_text(
        d, (typo_cx + 2, cur_y + 2), TITLE_LINE_1, f_title, (*CRT_CYAN, 75),
        tracking=title_tracking, align="center",
    )
    draw_tracked_text(
        d, (typo_cx, cur_y), TITLE_LINE_1, f_title, (*VECTOR_WHITE, 255),
        tracking=title_tracking, align="center",
    )
    cur_y += line1_h + gap_title_lines
    draw_tracked_text(
        d, (typo_cx + 2, cur_y + 2), TITLE_LINE_2, f_title, (*ARCADE_AMBER, 70),
        tracking=title_tracking, align="center",
    )
    draw_tracked_text(
        d, (typo_cx, cur_y), TITLE_LINE_2, f_title, (*VECTOR_WHITE, 255),
        tracking=title_tracking, align="center",
    )
    cur_y += line2_h + gap_title_sub

    # 3. Subtitle: "1981 VECTOR NOIR • PHOSPHOR BLACK" in Electric CRT Cyan
    draw_tracked_text(
        d, (typo_cx, cur_y), SUBTITLE_TEXT, f_sub, (*CRT_CYAN, 250),
        tracking=sub_tracking, align="center",
    )
    cur_y += sub_h + gap_sub_rule

    # 4. Thin horizontal cyan/amber divider with centered pixel diamond reticle
    rule_w = min(typo_w - 110, 680)
    d.line([(typo_cx - rule_w / 2.0, cur_y), (typo_cx + rule_w / 2.0, cur_y)], fill=(*CRT_CYAN, 225), width=1)
    d.rectangle([typo_cx - rule_w / 2.0, cur_y - 2, typo_cx - rule_w / 2.0 + 4, cur_y + 2], fill=(*ARCADE_AMBER, 240))
    d.rectangle([typo_cx + rule_w / 2.0 - 4, cur_y - 2, typo_cx + rule_w / 2.0, cur_y + 2], fill=(*ARCADE_AMBER, 240))
    d.polygon([
        (typo_cx, cur_y - 5), (typo_cx + 6, cur_y),
        (typo_cx, cur_y + 5), (typo_cx - 6, cur_y),
    ], fill=(*ARCADE_AMBER, 255))
    cur_y += 2 + gap_rule_plate

    # 5. Stage plate label in muted slate (#8e9bb8)
    draw_tracked_text(
        d, (typo_cx, cur_y), plate_label, f_plate, (*MUTED_SLATE, 255),
        tracking=plate_tracking, align="center",
    )
    cur_y += plate_h + gap_plate_hud

    # 6. Horizontal CRT Vector HUD Strip
    hud_x = int(round(typo_cx - hud_w / 2.0))
    hud_y = int(round(cur_y))
    ov.alpha_composite(hud_img, (hud_x, hud_y))

    # 7. Bottom signature: "built by TECHAERIS"
    sig_y = HEIGHT - margin_y - 10
    if spec.layout == "offset_left":
        draw_tracked_text(
            d, (WIDTH - margin_x, sig_y), BUILT_BY_TEXT, f_sig,
            (*SCANLINE_GRAY, 235), tracking=2.4, align="right",
        )
    else:
        draw_tracked_text(
            d, (margin_x, sig_y), BUILT_BY_TEXT, f_sig,
            (*SCANLINE_GRAY, 235), tracking=2.4, align="left",
        )

    canvas = Image.alpha_composite(canvas, ov)
    return canvas.convert("RGB"), native_ar, rendered_ar


# ---------------------------------------------------------------------------
# 6. Layout B: Full-Width Centered "Showcase" Variants (Plates 18-23)
# ---------------------------------------------------------------------------

def render_showcase_plate(
    spec: PlateSpec,
    src_path: Path,
    fonts: FontBank,
    small_crest_img: Image.Image,
    small_hud_img: Image.Image,
    badge_img: Image.Image,
) -> tuple[Image.Image, float, float]:
    canvas = make_crt_canvas(seed=198100 + spec.plate_num * 53, layout="showcase")
    canvas = draw_outer_vector_frame(canvas)

    margin_x = 180
    top_y = 104
    zone_w = WIDTH - margin_x * 2
    zone_h = 1150

    frame_pad = 34
    max_art_w = zone_w - frame_pad * 2
    max_art_h = zone_h - frame_pad * 2

    art_img, native_ar, rendered_ar = prepare_artwork(
        src_path=src_path,
        max_w=max_art_w,
        max_h=max_art_h,
        seed=1981 + spec.plate_num * 23,
    )

    aw, ah = art_img.size
    fitted_w = aw + frame_pad * 2
    fitted_h = ah + frame_pad * 2
    fx0 = margin_x + (zone_w - fitted_w) // 2
    fy0 = top_y + (zone_h - fitted_h) // 2
    panel_box = (fx0, fy0, fx0 + fitted_w, fy0 + fitted_h)

    canvas = mount_vector_panel(
        canvas,
        panel_box,
        art_img,
        badge_img=badge_img,
        double_border=True,
        badge_corner="top_right",
    )

    # --- Lower Centered Showcase Title Block ---
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    cx = WIDTH / 2.0
    base_y = top_y + zone_h + 28

    f_title = fonts.get("display_bold", 76)
    f_sub = fonts.get("sub_sans", 24)
    f_plate = fonts.get("mono_bold", 20)
    f_sig = fonts.get("mono_med", 19)

    # Compact octagonal crest centered above title block
    cw, ch = small_crest_img.size
    ov.alpha_composite(small_crest_img, (int(round(cx - cw / 2.0)), int(round(base_y))))

    # Wide "RETRO ARCADE" title
    title_y = base_y + ch + 14
    draw_tracked_text(
        d, (cx + 2, title_y + 2), TITLE_SINGLE, f_title, (*CRT_CYAN, 75),
        tracking=16.0, align="center",
    )
    draw_tracked_text(
        d, (cx, title_y), TITLE_SINGLE, f_title, (*VECTOR_WHITE, 255),
        tracking=16.0, align="center",
    )

    # Subtitle in Electric CRT Cyan
    sub_y = title_y + f_title.getbbox(TITLE_SINGLE)[3] + 18
    draw_tracked_text(
        d, (cx, sub_y), SUBTITLE_TEXT, f_sub, (*CRT_CYAN, 250),
        tracking=5.5, align="center",
    )

    # Thin horizontal cyan/amber divider rule
    rule_y = sub_y + 38
    rule_w = 820
    d.line([(cx - rule_w / 2.0, rule_y), (cx + rule_w / 2.0, rule_y)], fill=(*CRT_CYAN, 230), width=1)
    d.polygon([
        (cx, rule_y - 5), (cx + 6, rule_y),
        (cx, rule_y + 5), (cx - 6, rule_y),
    ], fill=(*ARCADE_AMBER, 255))

    # Stage index
    plate_y = rule_y + 18
    plate_label = f"STAGE {spec.plate_num:02d} // {spec.stage_label}  ·  SHOWCASE"
    draw_tracked_text(
        d, (cx, plate_y), plate_label, f_plate, (*MUTED_SLATE, 250),
        tracking=3.4, align="center",
    )

    # Compact vector HUD accent along bottom-left balance
    ov.alpha_composite(small_hud_img, (margin_x, HEIGHT - 138))

    # Bottom right signature
    draw_tracked_text(
        d, (WIDTH - margin_x, HEIGHT - 110), BUILT_BY_TEXT, f_sig,
        (*SCANLINE_GRAY, 235), tracking=2.4, align="right",
    )

    canvas = Image.alpha_composite(canvas, ov)
    return canvas.convert("RGB"), native_ar, rendered_ar


# ---------------------------------------------------------------------------
# 7. README Hero Banner & Preview Thumbnail Generator
# ---------------------------------------------------------------------------

def render_readme_banner(src_dir: Path, assets_dir: Path, fonts: FontBank) -> None:
    """Create a sleek 16:9 (1920x1080) hero banner for README.md featuring two
    hero arcade photos flanking the 1981 Vector Noir crest and title.
    """
    bw, bh = 1920, 1080
    rng = np.random.default_rng(198199)
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)

    dist = np.sqrt((((xx / bw) - 0.5) * 1.1) ** 2 + (((yy / bh) - 0.5) * 1.3) ** 2)
    glow = np.clip(1.0 - dist / 0.72, 0.0, 1.0) ** 2.2
    scan = np.where((yy.astype(np.int32) % 4) < 2, 1.0, -1.0).astype(np.float32) * 1.3
    noise = rng.normal(0.0, 0.7, size=(bh, bw)).astype(np.float32)

    r = PHOSPHOR_BLACK[0] + glow * 3.5 + scan * 0.7 + noise * 0.6
    g = PHOSPHOR_BLACK[1] + glow * 9.5 + scan * 0.9 + noise * 0.7
    b = PHOSPHOR_BLACK[2] + glow * 16.0 + scan * 1.1 + noise * 0.8
    arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    canvas = Image.fromarray(arr, mode="RGB").convert("RGBA")

    ov = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Outer double border + pixel brackets
    d.rectangle([28, 28, bw - 29, bh - 29], outline=(*CRT_CYAN, 185), width=1)
    d.rectangle([36, 36, bw - 37, bh - 37], outline=(*ARCADE_AMBER, 120), width=1)
    for (cx, cy, sx, sy) in [(28, 28, 1, 1), (bw - 29, 28, -1, 1), (28, bh - 29, 1, -1), (bw - 29, bh - 29, -1, -1)]:
        d.line([(cx, cy), (cx + sx * 24, cy)], fill=(*BRIGHT_CYAN, 240), width=2)
        d.line([(cx, cy), (cx, cy + sy * 24)], fill=(*BRIGHT_CYAN, 240), width=2)
        d.rectangle([min(cx + sx * 4, cx + sx * 7), min(cy + sy * 4, cy + sy * 7),
                     max(cx + sx * 4, cx + sx * 7), max(cy + sy * 4, cy + sy * 7)], fill=(*ARCADE_AMBER, 240))

    # Flanking framed hero plates (aspect-contained, zero cropping)
    left_src = src_dir / "george-flowers-PjcIWKTopCE-unsplash.jpg"
    right_src = src_dir / "ivan-rudoy-H1CzGhDhSAY-unsplash.jpg"
    for side, pth in (("left", left_src), ("right", right_src)):
        if not pth.is_file():
            continue
        art, _, _ = prepare_artwork(pth, 430, 560, seed=1981)
        aw, ah = art.size
        px = 94 + (430 - aw) // 2 if side == "left" else bw - 94 - 430 + (430 - aw) // 2
        py = (bh - ah) // 2
        d.rectangle([px - 14, py - 14, px + aw + 14, py + ah + 14], fill=(*CABINET_SHADOW, 255), outline=(*CRT_CYAN, 200), width=1)
        d.rectangle([px - 6, py - 6, px + aw + 6, py + ah + 6], fill=(*CRT_VOID, 255), outline=(*ARCADE_AMBER, 200), width=1)
        ov.paste(art.convert("RGBA"), (px, py))
        d.rectangle([px - 1, py - 1, px + aw, py + ah], outline=(*CRT_CYAN, 230), width=1)

    # Center crest, title, subtitle, HUD strip
    crest = render_svg_image(make_arcade_crest_svg(260), 260, 260)
    hud = render_svg_image(make_vector_hud_svg(680, 104), 680, 104)
    cx = bw / 2.0

    ov.alpha_composite(crest, (int(cx - 130), 130))

    f_t = fonts.get("display_bold", 78)
    f_s = fonts.get("sub_sans", 22)
    f_m = fonts.get("mono_med", 17)

    draw_tracked_text(d, (cx + 2, 434), TITLE_SINGLE, f_t, (*CRT_CYAN, 80), tracking=12.0, align="center")
    draw_tracked_text(d, (cx, 432), TITLE_SINGLE, f_t, (*VECTOR_WHITE, 255), tracking=12.0, align="center")

    d.line([(cx - 260, 540), (cx + 260, 540)], fill=(*CRT_CYAN, 220), width=1)
    d.polygon([(cx, 535), (cx + 6, 540), (cx, 545), (cx - 6, 540)], fill=(*ARCADE_AMBER, 255))

    draw_tracked_text(d, (cx, 566), SUBTITLE_TEXT, f_s, (*CRT_CYAN, 250), tracking=4.5, align="center")
    draw_tracked_text(
        d, (cx, 616), "OMARCHY 4.6+ THEME  //  PHOSPHOR BLACK & VECTOR NOIR",
        f_m, (*MUTED_SLATE, 240), tracking=2.6, align="center",
    )

    ov.alpha_composite(hud, (int(cx - 340), 700))
    draw_tracked_text(d, (bw - 72, bh - 76), BUILT_BY_TEXT, f_m, (*SCANLINE_GRAY, 235), tracking=2.2, align="right")

    final = Image.alpha_composite(canvas, ov).convert("RGB")
    assets_dir.mkdir(parents=True, exist_ok=True)
    final.save(assets_dir / "retro-arcade-banner.jpg", format="JPEG", quality=88, optimize=True)


# ---------------------------------------------------------------------------
# 8. Parallel Generation Driver & Strict Verification
# ---------------------------------------------------------------------------

def render_one(args: tuple[PlateSpec, Path, Path]) -> tuple[str, tuple[int, int], float, float, int]:
    spec, src_dir, out_dir = args
    fonts = FontBank()
    src_path = src_dir / spec.filename
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing source artwork: {src_path}")

    badge = render_svg_image(make_corner_ship_svg(), 68, 68)

    if spec.layout == "showcase":
        small_crest = render_svg_image(make_arcade_crest_svg(152), 152, 152)
        small_hud = render_svg_image(make_vector_hud_svg(440, 68), 440, 68)
        img, native_ar, rendered_ar = render_showcase_plate(
            spec, src_path, fonts, small_crest, small_hud, badge,
        )
    else:
        crest = render_svg_image(make_arcade_crest_svg(310), 310, 310)
        hud = render_svg_image(make_vector_hud_svg(820, 124), 820, 124)
        img, native_ar, rendered_ar = render_offset_plate(
            spec, src_path, fonts, crest, hud, badge,
        )

    out_name = f"ra_{spec.plate_num:02d}_{spec.slug}.webp"
    out_path = out_dir / out_name
    # Save crisp WebP at quality 82 with stripped metadata (no exif/icc_profile passed)
    img.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)
    return out_name, img.size, native_ar, rendered_ar, out_path.stat().st_size


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Retro Arcade — 1981 Vector Noir 2880x1800 WebP wallpapers"
    )
    parser.add_argument("--source-dir", type=Path, default=Path("source-art"), help="Directory containing source Unsplash photography")
    parser.add_argument("--output-dir", type=Path, default=Path("backgrounds"), help="Output directory for master wallpapers")
    parser.add_argument("--assets-dir", type=Path, default=Path("assets"), help="Output directory for README previews and banner")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker processes")
    args = parser.parse_args()

    src_dir = args.source_dir.resolve()
    out_dir = args.output_dir.resolve()
    assets_dir = args.assets_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    jobs = [(spec, src_dir, out_dir) for spec in PLATES]
    print(f"Generating {len(jobs)} Retro Arcade — 1981 Vector Noir wallpapers ({WIDTH}x{HEIGHT} WebP q={WEBP_QUALITY})...")

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for out_name, size, native_ar, rendered_ar, fsize in pool.map(render_one, jobs):
            delta = abs(native_ar - rendered_ar)
            assert size == (WIDTH, HEIGHT), f"{out_name} wrong size: {size}"
            assert delta < 0.005, f"{out_name} aspect distortion detected: {native_ar:.4f} vs {rendered_ar:.4f}"
            print(f"  [OK] {out_name:48s} {size[0]}x{size[1]}  {fsize/1024:6.1f} KB  AR {native_ar:.3f}->{rendered_ar:.3f} (Δ={delta:.4f})")

    # Generate README preview thumbnails (1200x750 WebP q=82) for featured plates
    featured = [
        ("ra_01_arcade_cabinet_row_left.webp", "preview-offset-01.webp"),
        ("ra_02_neon_crt_workstation_right.webp", "preview-offset-02.webp"),
        ("ra_04_galaga_cabinet_glow_right.webp", "preview-offset-04.webp"),
        ("ra_19_showcase_neon_crt_workstation.webp", "preview-showcase-19.webp"),
    ]
    for src_name, dst_name in featured:
        with Image.open(out_dir / src_name) as im:
            thumb = im.resize((1200, 750), Image.Resampling.LANCZOS)
            thumb.save(assets_dir / dst_name, format="WEBP", quality=82, method=6)
    print(f"Generated {len(featured)} README preview thumbnails in {assets_dir}")

    # Generate README hero banner
    render_readme_banner(src_dir, assets_dir, FontBank())
    print(f"Generated README hero banner in {assets_dir / 'retro-arcade-banner.jpg'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
