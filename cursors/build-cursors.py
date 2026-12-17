#!/usr/bin/env python3
"""Build the Retro-Vector-81 XCursor (24/32/48px) & native SVG Hyprcursor (.hlc) pack.

Crisp 1981 vector pixel-ship / crosshair pointer in Phosphor Black (#0a0b10) with
Electric CRT Cyan (#00d4ff / #5ee6ff) and Arcade Amber (#ffc83d / #ffd970) bevels,
Vector White (#f7faff) nose apex, and an 8-frame rotating arcade coin / CRT radar /
pixel-invader wait spinner for `wait` and `progress`.

Requirements:
  - rsvg-convert (librsvg)
  - Pillow (`uv run --with pillow python3 cursors/build-cursors.py`)
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

THEME_NAME = "Retro-Vector-81"
THEME_COMMENT = "Retro Arcade — 1981 Vector Noir — Electric CRT Cyan & Arcade Amber cursor theme for Omarchy"

PHOSPHOR_BLACK = "#0a0b10"
CRT_VOID = "#05060a"
CABINET_SHADOW = "#111420"
CRT_BEZEL = "#1a1f33"
COBALT_GLOW = "#1d2a44"
CRT_CYAN = "#00d4ff"
BRIGHT_CYAN = "#5ee6ff"
ARCADE_AMBER = "#ffc83d"
BRIGHT_AMBER = "#ffd970"
LASER_RED = "#ff2a55"
BRIGHT_RED = "#ff5c7c"
PHOSPHOR_GREEN = "#22e58b"
COBALT_BLUE = "#3b82f6"
NEON_MAGENTA = "#d926a9"
PHOSPHOR_WHITE = "#e6edf7"
VECTOR_WHITE = "#f7faff"

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 85

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "move", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def svg_wrap(body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">\n'
        '      <feDropShadow dx="0" dy="1" stdDeviation="0.9" flood-color="#020308" flood-opacity="0.92"/>\n'
        "    </filter>\n"
        '    <linearGradient id="cyanAmberBevel" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{VECTOR_WHITE}"/>\n'
        f'      <stop offset="28%" stop-color="{BRIGHT_CYAN}"/>\n'
        f'      <stop offset="72%" stop-color="{CRT_CYAN}"/>\n'
        f'      <stop offset="100%" stop-color="{ARCADE_AMBER}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="amberCoin" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{VECTOR_WHITE}"/>\n'
        f'      <stop offset="35%" stop-color="{BRIGHT_AMBER}"/>\n'
        f'      <stop offset="100%" stop-color="{ARCADE_AMBER}"/>\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f'  <g filter="url(#shadow)">\n{body}\n  </g>\n'
        "</svg>\n"
    )


def vector_ship_pointer(scale: float = 1.0) -> str:
    """Crisp 1981 vector pixel-ship / delta-starfighter pointer in Phosphor Black
    (#0a0b10) with Electric CRT Cyan (#00d4ff) hull edge, Arcade Amber (#ffc83d)
    cockpit & thruster pips, and Vector White (#f7faff) targeting nose apex.
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    return (
        f'    <g{tf}>\n'
        # Angular delta pixel-ship arrow body
        f'      <polygon points="3.0,2.5 5.2,24.8 10.6,19.4 14.4,28.0 17.4,26.6 13.8,18.2 22.0,16.8"'
        f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.6" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Inner CRT cockpit wing facet
        f'      <polygon points="5.6,6.4 6.8,19.6 10.4,16.0 17.8,14.8"'
        f' fill="{CABINET_SHADOW}" stroke="{CRT_CYAN}" stroke-width="0.75"/>\n'
        # Center vector fuselage spine + amber cockpit diamond
        f'      <line x1="4.8" y1="4.6" x2="14.2" y2="14.0" stroke="{BRIGHT_CYAN}" stroke-width="0.95" stroke-linecap="square"/>\n'
        f'      <polygon points="9.2,9.2 12.2,10.6 10.6,12.2" fill="{ARCADE_AMBER}"/>\n'
        # Vector White nose apex & tiny amber engine pixel at tail
        f'      <polygon points="3.0,2.5 5.5,4.9 4.2,5.8" fill="{VECTOR_WHITE}"/>\n'
        f'      <rect x="14.6" y="25.2" width="1.8" height="1.8" fill="{ARCADE_AMBER}"/>\n'
        "    </g>"
    )


def radar_invader_spinner_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating 1981 CRT radar / arcade coin / pixel-invader
    wait spinner.

    Combines an octagonal CRT radar bezel ringed in Electric CRT Cyan, a rotating
    45-degree phosphor radar sweep arc with an orbiting Arcade Amber coin pip,
    and an alternating 2-phase pixel-invader / vector coin core in the center.
    """
    angle = frame_idx * 45.0
    r_orb = r * 0.86

    a0 = math.radians(-72.0)
    a1 = math.radians(58.0)
    ax0, ay0 = cx + r_orb * math.cos(a0), cy + r_orb * math.sin(a0)
    ax1, ay1 = cx + r_orb * math.cos(a1), cy + r_orb * math.sin(a1)

    # Subtle 2-phase pixel invader / coin pulse (arms up on even frames, arms down on odd)
    u = r / 10.0  # pixel unit scale (~1.0 for wait, ~0.58 for progress)
    arm_dy = -1.1 * u if (frame_idx % 2 == 0) else 1.2 * u
    # Compact crisp 5-block pixel invader core in Arcade Amber / Bright Cyan
    invader_core = (
        # Body block
        f'    <rect x="{cx - 2.6 * u:.2f}" y="{cy - 1.5 * u:.2f}" width="{5.2 * u:.2f}" height="{3.0 * u:.2f}" fill="{ARCADE_AMBER}"/>\n'
        # Antennae
        f'    <rect x="{cx - 2.4 * u:.2f}" y="{cy - 2.8 * u:.2f}" width="{1.2 * u:.2f}" height="{1.3 * u:.2f}" fill="{BRIGHT_AMBER}"/>\n'
        f'    <rect x="{cx + 1.2 * u:.2f}" y="{cy - 2.8 * u:.2f}" width="{1.2 * u:.2f}" height="{1.3 * u:.2f}" fill="{BRIGHT_AMBER}"/>\n'
        # Animated pixel arms
        f'    <rect x="{cx - 3.8 * u:.2f}" y="{cy + arm_dy - 0.5 * u:.2f}" width="{1.2 * u:.2f}" height="{1.6 * u:.2f}" fill="{CRT_CYAN}"/>\n'
        f'    <rect x="{cx + 2.6 * u:.2f}" y="{cy + arm_dy - 0.5 * u:.2f}" width="{1.2 * u:.2f}" height="{1.6 * u:.2f}" fill="{CRT_CYAN}"/>\n'
        # Dark CRT eyes
        f'    <rect x="{cx - 1.6 * u:.2f}" y="{cy - 0.6 * u:.2f}" width="{1.0 * u:.2f}" height="{1.0 * u:.2f}" fill="{PHOSPHOR_BLACK}"/>\n'
        f'    <rect x="{cx + 0.6 * u:.2f}" y="{cy - 0.6 * u:.2f}" width="{1.0 * u:.2f}" height="{1.0 * u:.2f}" fill="{PHOSPHOR_BLACK}"/>\n'
    )

    return (
        # Outer Phosphor Black radar housing with cyan rim & subtle cobalt inner track
        f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 1.1:.1f}" fill="{CRT_VOID}" stroke="{CRT_CYAN}" stroke-width="1.2"/>\n'
        f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_orb:.2f}" fill="{PHOSPHOR_BLACK}" stroke="{COBALT_GLOW}" stroke-width="1.0"/>\n'
        # Subtle static CRT crosshair hairlines
        f'    <line x1="{cx - r * 0.72:.2f}" y1="{cy:.2f}" x2="{cx + r * 0.72:.2f}" y2="{cy:.2f}" stroke="{CRT_BEZEL}" stroke-width="0.7"/>\n'
        f'    <line x1="{cx:.2f}" y1="{cy - r * 0.72:.2f}" x2="{cx:.2f}" y2="{cy + r * 0.72:.2f}" stroke="{CRT_BEZEL}" stroke-width="0.7"/>\n'
        # Center animated pixel-invader core
        + invader_core +
        # Rotating radar sweep arc + orbiting arcade coin pip
        f'    <g transform="rotate({angle:.1f} {cx:.1f} {cy:.1f})">\n'
        f'      <path d="M {ax0:.2f} {ay0:.2f} A {r_orb:.2f} {r_orb:.2f} 0 0 1 {ax1:.2f} {ay1:.2f}" fill="none" stroke="{BRIGHT_CYAN}" stroke-width="1.8" stroke-linecap="square"/>\n'
        # Leading amber arcade coin pip
        f'      <circle cx="{ax1:.2f}" cy="{ay1:.2f}" r="{max(1.3, r * 0.17):.2f}" fill="url(#amberCoin)" stroke="{CRT_VOID}" stroke-width="0.45"/>\n'
        # Trailing laser-red blip opposite the coin
        f'      <rect x="{cx - r_orb - 0.9:.2f}" y="{cy - 0.9:.2f}" width="1.8" height="1.8" fill="{LASER_RED}"/>\n'
        "    </g>"
    )


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    # 1. default (vector pixel-ship pointer)
    svgs["default"] = [svg_wrap(vector_ship_pointer())]

    # 2. pointer (angular arcade hand with Electric CRT Cyan bevel & amber pixel knuckle ticks)
    svgs["pointer"] = [svg_wrap(
        f'    <path d="M 11 3 L 13.4 4.2 L 13.4 12.2 L 16.0 11.2 L 18.2 12.6 L 20.6 12.2 L 22.8 14.0 L 25.0 14.2 L 26.2 16.4 L 25.4 23.0 L 21.8 27.6 L 13.8 27.6 L 9.2 24.4 L 5.2 17.8 L 6.6 15.0 L 9.2 16.2 L 9.2 4.2 Z"'
        f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.55" stroke-linejoin="miter"/>\n'
        f'    <line x1="14.5" y1="16" x2="14.5" y2="23.2" stroke="{CRT_CYAN}" stroke-width="1.15" stroke-linecap="square"/>\n'
        f'    <line x1="18.2" y1="16.5" x2="18.2" y2="23.2" stroke="{ARCADE_AMBER}" stroke-width="1.15" stroke-linecap="square"/>\n'
        f'    <line x1="21.8" y1="17.5" x2="21.8" y2="22.8" stroke="{CRT_CYAN}" stroke-width="1.15" stroke-linecap="square"/>\n'
        f'    <rect x="10.4" y="4.6" width="1.8" height="1.8" fill="{ARCADE_AMBER}"/>'
    )]

    # 3. text (CRT cyan phosphor I-beam with amber midpoint reticle)
    svgs["text"] = [svg_wrap(
        f'    <path d="M 11 5 L 21 5 M 11 27 L 21 27 M 16 5 L 16 27"'
        f' stroke="{CRT_VOID}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'    <path d="M 11.5 5 L 20.5 5 M 11.5 27 L 20.5 27 M 16 5 L 16 27"'
        f' stroke="{CRT_CYAN}" stroke-width="1.8" stroke-linecap="square"/>\n'
        f'    <line x1="13.5" y1="16" x2="18.5" y2="16" stroke="{ARCADE_AMBER}" stroke-width="1.6" stroke-linecap="square"/>'
    )]

    # 4. vertical-text
    svgs["vertical-text"] = [svg_wrap(
        f'    <path d="M 5 11 L 5 21 M 27 11 L 27 21 M 5 16 L 27 16"'
        f' stroke="{CRT_VOID}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'    <path d="M 5 11.5 L 5 20.5 M 27 11.5 L 27 20.5 M 5 16 L 27 16"'
        f' stroke="{CRT_CYAN}" stroke-width="1.8" stroke-linecap="square"/>\n'
        f'    <line x1="16" y1="13.5" x2="16" y2="18.5" stroke="{ARCADE_AMBER}" stroke-width="1.6" stroke-linecap="square"/>'
    )]

    # 5. crosshair (1981 vector targeting reticle with pixel-bracket corners)
    svgs["crosshair"] = [svg_wrap(
        f'    <rect x="7" y="7" width="18" height="18" fill="none" stroke="{CRT_VOID}" stroke-width="3.6"/>\n'
        f'    <path d="M 16 2.5 L 16 11 M 16 21 L 16 29.5 M 2.5 16 L 11 16 M 21 16 L 29.5 16"'
        f' stroke="{CRT_VOID}" stroke-width="3.8" stroke-linecap="square"/>\n'
        f'    <path d="M 7.5 11.5 L 7.5 7.5 L 11.5 7.5 M 20.5 7.5 L 24.5 7.5 L 24.5 11.5 M 7.5 20.5 L 7.5 24.5 L 11.5 24.5 M 20.5 24.5 L 24.5 24.5 L 24.5 20.5"'
        f' fill="none" stroke="{ARCADE_AMBER}" stroke-width="1.5" stroke-linecap="square"/>\n'
        f'    <path d="M 16 3 L 16 11.2 M 16 20.8 L 16 29 M 3 16 L 11.2 16 M 20.8 16 L 29 16"'
        f' stroke="{CRT_CYAN}" stroke-width="1.65" stroke-linecap="square"/>\n'
        f'    <rect x="14.7" y="14.7" width="2.6" height="2.6" fill="{VECTOR_WHITE}"/>'
    )]

    # 6. cell
    svgs["cell"] = [svg_wrap(
        f'    <path d="M 13 5 L 19 5 L 19 13 L 27 13 L 27 19 L 19 19 L 19 27 L 13 27 L 13 19 L 5 19 L 5 13 L 13 13 Z"'
        f' fill="{PHOSPHOR_BLACK}" stroke="{CRT_CYAN}" stroke-width="1.6" stroke-linejoin="miter"/>\n'
        f'    <rect x="14.8" y="14.8" width="2.4" height="2.4" fill="{ARCADE_AMBER}"/>'
    )]

    # 7. grab
    svgs["grab"] = [svg_wrap(
        f'    <path d="M 11.5 13 L 11.5 7.2 L 13.5 7.2 L 13.5 12.2 L 15 12.2 L 15 5.8 L 17 5.8 L 17 12.2 L 18.5 12.2 L 18.5 6.8 L 20.5 6.8 L 20.5 12.8 L 22 12.8 L 22 9.0 L 24 9.0 L 24 19.8 L 20.6 26.5 L 12.6 26.5 L 8.2 22.8 L 5.6 16.6 L 7.4 14.6 L 9.8 16.4 L 9.8 12.6 Z"'
        f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.5" stroke-linejoin="miter"/>'
    )]

    # 8. grabbing
    svgs["grabbing"] = [svg_wrap(
        f'    <path d="M 9.0 13.6 L 12.4 12.4 L 16.0 11.8 L 19.6 12.4 L 23.0 13.8 L 23.2 21.0 L 19.6 26.5 L 12.8 26.5 L 8.4 22.6 L 7.4 16.4 Z"'
        f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.55" stroke-linejoin="miter"/>\n'
        f'    <line x1="12.6" y1="15.0" x2="12.6" y2="20.0" stroke="{CRT_CYAN}" stroke-width="1.15" stroke-linecap="square"/>\n'
        f'    <line x1="16.2" y1="14.6" x2="16.2" y2="20.0" stroke="{ARCADE_AMBER}" stroke-width="1.15" stroke-linecap="square"/>\n'
        f'    <line x1="19.7" y1="15.0" x2="19.7" y2="20.0" stroke="{CRT_CYAN}" stroke-width="1.15" stroke-linecap="square"/>'
    )]

    # 9. all-resize (4-way joystick compass)
    svgs["all-resize"] = [svg_wrap(
        f'    <path d="M 16 2.8 L 20.8 8.8 L 17.8 8.8 L 17.8 14.2 L 23.2 14.2 L 23.2 11.2 L 29.2 16 L 23.2 20.8 L 23.2 17.8 L 17.8 17.8 L 17.8 23.2 L 20.8 23.2 L 16 29.2 L 11.2 23.2 L 14.2 23.2 L 14.2 17.8 L 8.8 17.8 L 8.8 20.8 L 2.8 16 L 8.8 11.2 L 8.8 14.2 L 14.2 14.2 L 14.2 8.8 L 11.2 8.8 Z"'
        f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.45" stroke-linejoin="miter"/>\n'
        f'    <polygon points="16,13.6 18.4,16 16,18.4 13.6,16" fill="{ARCADE_AMBER}"/>'
    )]

    # 10-13. Directional double arrows
    def double_arrow(rot: int) -> str:
        return svg_wrap(
            f'    <g transform="rotate({rot} 16 16)">\n'
            f'      <path d="M 3.0 16 L 10.6 10.2 L 9.8 13.8 L 22.2 13.8 L 21.4 10.2 L 29.0 16 L 21.4 21.8 L 22.2 18.2 L 9.8 18.2 L 10.6 21.8 Z"'
            f' fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.5" stroke-linejoin="miter"/>\n'
            f'      <rect x="14.6" y="14.6" width="2.8" height="2.8" fill="{ARCADE_AMBER}"/>\n'
            "    </g>"
        )

    svgs["ew-resize"] = [double_arrow(0)]
    svgs["ns-resize"] = [double_arrow(90)]
    svgs["nwse-resize"] = [double_arrow(45)]
    svgs["nesw-resize"] = [double_arrow(-45)]

    # 14. col-resize & 15. row-resize
    def split_resize(rot: int) -> str:
        return svg_wrap(
            f'    <g transform="rotate({rot} 16 16)">\n'
            f'      <rect x="14.5" y="4.2" width="3" height="23.6" fill="{PHOSPHOR_BLACK}" stroke="{ARCADE_AMBER}" stroke-width="1.35"/>\n'
            f'      <path d="M 3.2 16 L 10.2 10.6 L 9.6 14 L 13 14 L 13 18 L 9.6 18 L 10.2 21.4 Z"'
            f' fill="{PHOSPHOR_BLACK}" stroke="{CRT_CYAN}" stroke-width="1.4" stroke-linejoin="miter"/>\n'
            f'      <path d="M 28.8 16 L 21.8 10.6 L 22.4 14 L 19 14 L 19 18 L 22.4 18 L 21.8 21.4 Z"'
            f' fill="{PHOSPHOR_BLACK}" stroke="{CRT_CYAN}" stroke-width="1.4" stroke-linejoin="miter"/>\n'
            "    </g>"
        )

    svgs["col-resize"] = [split_resize(0)]
    svgs["row-resize"] = [split_resize(90)]

    # 16. not-allowed (Laser Red #ff2a55 / Bright Red #ff5c7c)
    svgs["not-allowed"] = [svg_wrap(
        f'    <circle cx="16" cy="16" r="10.2" fill="{PHOSPHOR_BLACK}" stroke="{LASER_RED}" stroke-width="2.6"/>\n'
        f'    <circle cx="16" cy="16" r="8.1" fill="none" stroke="{ARCADE_AMBER}" stroke-width="0.7" opacity="0.62"/>\n'
        f'    <line x1="9.2" y1="9.2" x2="22.8" y2="22.8" stroke="{BRIGHT_RED}" stroke-width="2.6" stroke-linecap="square"/>\n'
        f'    <line x1="9.8" y1="9.8" x2="22.2" y2="22.2" stroke="{VECTOR_WHITE}" stroke-width="0.65" stroke-linecap="square" opacity="0.45"/>'
    )]

    # 17. help
    svgs["help"] = [svg_wrap(
        vector_ship_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="6.2" fill="{PHOSPHOR_BLACK}" stroke="{ARCADE_AMBER}" stroke-width="1.5"/>\n'
        f'    <path d="M 21.5 21.6 C 21.5 20.1 22.5 19.4 23.6 19.4 C 24.8 19.4 25.5 20.2 25.5 21.2 C 25.5 22.1 24.8 22.6 23.9 23.1 C 23.5 23.4 23.4 23.8 23.4 24.4" fill="none" stroke="{VECTOR_WHITE}" stroke-width="1.6" stroke-linecap="square"/>\n'
        f'    <rect x="22.5" y="25.8" width="2.0" height="2.0" fill="{CRT_CYAN}"/>'
    )]

    # 18. context-menu
    svgs["context-menu"] = [svg_wrap(
        vector_ship_pointer(0.84) + "\n"
        f'    <rect x="17.8" y="18.2" width="11.4" height="10.8" fill="{PHOSPHOR_BLACK}" stroke="{CRT_CYAN}" stroke-width="1.4"/>\n'
        f'    <line x1="20.2" y1="21.2" x2="26.8" y2="21.2" stroke="{VECTOR_WHITE}" stroke-width="1.3" stroke-linecap="square"/>\n'
        f'    <line x1="20.2" y1="23.6" x2="26.8" y2="23.6" stroke="{ARCADE_AMBER}" stroke-width="1.3" stroke-linecap="square"/>\n'
        f'    <line x1="20.2" y1="26.0" x2="24.8" y2="26.0" stroke="{BRIGHT_CYAN}" stroke-width="1.3" stroke-linecap="square"/>'
    )]

    # 19. copy
    svgs["copy"] = [svg_wrap(
        vector_ship_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="6.2" fill="{PHOSPHOR_BLACK}" stroke="{PHOSPHOR_GREEN}" stroke-width="1.6"/>\n'
        f'    <path d="M 23.5 20.2 L 23.5 26.8 M 20.2 23.5 L 26.8 23.5" stroke="{VECTOR_WHITE}" stroke-width="1.8" stroke-linecap="square"/>'
    )]

    # 20. alias
    svgs["alias"] = [svg_wrap(
        vector_ship_pointer(0.84) + "\n"
        f'    <circle cx="23.5" cy="23.5" r="6.2" fill="{PHOSPHOR_BLACK}" stroke="{NEON_MAGENTA}" stroke-width="1.6"/>\n'
        f'    <path d="M 20.6 26.0 C 20.6 22.8 22.4 21.5 25.8 21.5 M 23.8 19.4 L 26.2 21.5 L 23.8 23.6" fill="none" stroke="{VECTOR_WHITE}" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter"/>'
    )]

    # 21. zoom-in & 22. zoom-out
    def zoom_svg(plus: bool) -> str:
        inner = (
            f'    <path d="M 13.5 10.2 L 13.5 16.8 M 10.2 13.5 L 16.8 13.5" stroke="{VECTOR_WHITE}" stroke-width="1.7" stroke-linecap="square"/>'
            if plus
            else f'    <path d="M 10.2 13.5 L 16.8 13.5" stroke="{VECTOR_WHITE}" stroke-width="1.7" stroke-linecap="square"/>'
        )
        return svg_wrap(
            f'    <line x1="20.2" y1="20.2" x2="27.2" y2="27.2" stroke="{CRT_VOID}" stroke-width="5.0" stroke-linecap="square"/>\n'
            f'    <line x1="20.2" y1="20.2" x2="27.2" y2="27.2" stroke="{ARCADE_AMBER}" stroke-width="2.4" stroke-linecap="square"/>\n'
            f'    <circle cx="13.5" cy="13.5" r="8.4" fill="{PHOSPHOR_BLACK}" stroke="url(#cyanAmberBevel)" stroke-width="1.8"/>\n'
            + inner
        )

    svgs["zoom-in"] = [zoom_svg(True)]
    svgs["zoom-out"] = [zoom_svg(False)]

    # 23. wait (8-frame rotating radar / coin / pixel-invader spinner)
    svgs["wait"] = [svg_wrap(radar_invader_spinner_svg(16.0, 16.0, 10.2, i)) for i in range(8)]

    # 24. progress (vector pixel-ship pointer + 8-frame rotating radar / coin / invader spinner)
    svgs["progress"] = [
        svg_wrap(vector_ship_pointer(0.84) + "\n" + radar_invader_spinner_svg(23.0, 23.0, 5.8, i))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_content: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_file = tmp_dir / "cursor.svg"
    png_file = tmp_dir / f"cursor_{size}.png"
    svg_file.write_text(svg_content, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_file), "-o", str(png_file)],
        check=True,
    )
    return Image.open(png_file).convert("RGBA")


def write_xcursor(out_path: Path, frames_by_size: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write a standard XCursor binary file (magic Xcur, 32-bit premultiplied ARGB chunks)."""
    ntoc = len(frames_by_size)
    toc_offset = 16
    data_offset = toc_offset + ntoc * 12

    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = data_offset

    for nominal_size, hx, hy, delay, img in frames_by_size:
        w, h = img.size
        raw = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(raw), 4):
            r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
            if a == 0:
                pr = pg = pb = 0
            elif a == 255:
                pr, pg, pb = r, g, b
            else:
                pr = (r * a + 127) // 255
                pg = (g * a + 127) // 255
                pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, nominal_size, cursor_pos)
        chunk_hdr = struct.pack(
            "<IIIIIIIII",
            36,
            0xFFFD0002,
            nominal_size,
            1,
            w,
            h,
            hx,
            hy,
            delay,
        )
        chunks += chunk_hdr + pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def main() -> int:
    base_dir = Path(__file__).resolve().parent / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

    print(f"Built {len(svg_map)} XCursor binaries (24/32/48px) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
