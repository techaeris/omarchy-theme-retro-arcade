<div align="center">

<img src="assets/retro-arcade-banner.jpg" alt="Retro Arcade — 1981 Vector Noir Theme for Omarchy 4.6+ Banner" width="100%" />

# Retro Arcade — 1981 Vector Noir for Omarchy

**A Phosphor Black, Electric CRT Cyan & Arcade Amber dark-room vector theme for Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-00d4ff?style=for-the-badge&labelColor=0a0b10)](https://omarchy.org/)
[![Arch Linux](https://img.shields.io/badge/Arch%20Linux-blue?style=for-the-badge&logo=archlinux&logoColor=00d4ff&color=1d2a44&labelColor=0a0b10)](https://archlinux.org/)
[![Hyprland](https://img.shields.io/badge/Hyprland-Wayland-ffc83d?style=for-the-badge&labelColor=0a0b10)](https://hyprland.org/)
[![Strata](https://img.shields.io/badge/Strata%20%26%20Flea-Quattro%20Sync-d926a9?style=for-the-badge&labelColor=0a0b10)](#what-is-themed)
[![License: MIT](https://img.shields.io/badge/Config%20License-MIT-ff2a55?style=for-the-badge&labelColor=0a0b10)](LICENSE)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-retro-arcade
```

</div>

---

## Overview

**Retro Arcade — 1981 Vector Noir** (`retro-arcade`) captures the hushed, high-contrast glow of a dark-room 1981 vector CRT cabinet for **Omarchy 4.6+**—prioritizing restrained dark surfaces and razor-sharp phosphor legibility over loud cyberpunk clutter. Every color in [`colors.toml`](colors.toml) is validated via `omarchy agent look theme` for strong WCAG readability—anchoring the desktop in **Phosphor Black** (`#0a0b10`), **Cabinet Shadow** (`#111420`), **CRT Bezel** (`#1a1f33`), **Deep Cobalt Glow** (`#1d2a44`), **Phosphor White** (`#e6edf7`), **Vector White** (`#f7faff`), **Electric CRT Cyan** (`#00d4ff`), **Arcade Amber Yellow** (`#ffc83d`), **Laser Red** (`#ff2a55`), **Neon Coin-Op Magenta** (`#d926a9`), **Phosphor Green** (`#22e58b`), and **Cobalt Grid Blue** (`#3b82f6`).

Built natively on Omarchy 4.6's `colors.toml` template engine—shipping **zero `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Themed

- **Omarchy 4.6 Native Palette ([`colors.toml`](colors.toml)):** Drives Hyprland `45deg` active border gradients (`Electric CRT Cyan → Arcade Amber Yellow → Phosphor White`), inactive borders, **Ghostty**, **Alacritty**, **Foot**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and RGB keyboard backlighting directly via Omarchy's template engine.
- **Omarchy 4.6 Shell & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** Skins the top bar, app launcher, Omarchy menu, notifications, OSD, polkit dialogs, background picker, and lockscreen with Phosphor Black & Cabinet Shadow surfaces, Deep Cobalt Glow selections, and Electric CRT Cyan focus rings.
- **System Monitors, Browsers & Icons ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme)):** Dedicated Phosphor Black & Vector Noir graphs for `btop`, matching Chromium/Helium browser chrome (`10,11,16`), and `Yaru-blue` icon tinting.
- **GTK 3 & GTK 4 ([`gtk.css`](gtk.css) + [`hooks/60-gtk-css-sync`](hooks/60-gtk-css-sync)):** Cohesive Phosphor Black views, Cabinet Shadow sidebars, CRT Bezel cards, Deep Cobalt Glow selections, and Electric CRT Cyan accents across GTK 3 & GTK 4 apps.
- **File Managers (Strata & Flea):** Live **Omarchy Quattro** theme sync out of the box for both **Strata** and **Flea**, plus a standalone [`strata.toml`](strata.toml) custom palette for Strata's theme library.
- **23 Native `2880x1800` WebP Wallpapers (0% Distortion, Stripped Metadata):** 17 alternating Offset Vector Noir plates (`ra_01`–`ra_17`) + 6 full-width centered Showcase hero variants (`ra_18`–`ra_23`), plus [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh) for seamless `#0a0b10` edge extension on 16:9, 21:9, 32:9, and portrait external monitors.
- **Custom Cursor Pack ([`cursors/Retro-Vector-81/`](cursors/Retro-Vector-81/)):** Dual multi-size XCursor (`24`, `32`, `48` px, 94 symlinks/aliases) + native SVG Hyprcursor (`24` `.hlc` archives) featuring a crisp **pixel-ship / crosshair vector pointer** in Electric CRT Cyan & Arcade Amber and an **8-frame rotating CRT radar / arcade coin / pixel-invader** wait spinner.
- **Fastfetch Layout ([`fastfetch/`](fastfetch/)):** Custom minimal 1981 vector starfighter & arcade joystick ASCII emblem ([`fastfetch/retro-arcade.txt`](fastfetch/retro-arcade.txt)) and themed [`fastfetch/config.jsonc`](fastfetch/config.jsonc).
- **2 Lockscreen Explorer QML Presets ([`lock-designs/RetroArcadeCabinet.qml`](lock-designs/RetroArcadeCabinet.qml) & [`lock-designs/RetroArcadeHUD.qml`](lock-designs/RetroArcadeHUD.qml)):** Centered phosphor-cyan & amber clock with pixel-bracket framing (`RetroArcadeCabinet.qml`) and asymmetric side-aligned 1981 high-score / `INSERT COIN` HUD display (`RetroArcadeHUD.qml`).

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Retro Arcade — 1981 Vector Noir Desktop Showcase — Stage 01, Fastfetch & Neovim" width="100%" />
  <br />
  <em>Omarchy 4.6 desktop featuring Stage 01 (Arcade Cabinet Row), Ghostty with custom 1981 Vector Fastfetch, and Neovim displaying colors.toml inside Electric CRT Cyan → Arcade Amber → Phosphor White active borders</em>
</div>

---

## Wallpaper Collection (`2880x1800` WebP • Zero Distortion)

All **23 master wallpapers** in [`backgrounds/`](backgrounds/) are rendered at native `2880x1800` (16:10) as crisp WebP (`-quality 82`, stripped metadata) with strict aspect-ratio containment (zero cropping or stretching), a Phosphor Black (`#0a0b10`) canvas with subtle 4px CRT scanline texture, double hairline Electric CRT Cyan (`#00d4ff`) & Arcade Amber (`#ffc83d`) framing with pixel-bracket corner ticks, and exact `#0a0b10` outer 48px margins for seamless multi-monitor edge extension.

| Stage 01 — Arcade Cabinet Row (Left) | Stage 02 — Neon CRT Workstation (Right) |
| :---: | :---: |
| [![Stage 01 Arcade Cabinet Row](assets/preview-offset-01.webp)](backgrounds/ra_01_arcade_cabinet_row_left.webp) | [![Stage 02 Neon CRT Workstation](assets/preview-offset-02.webp)](backgrounds/ra_02_neon_crt_workstation_right.webp) |

| Stage 04 — Galaga Phosphor Cabinet (Right) | Stage 19 — Neon CRT Workstation Showcase (Centered) |
| :---: | :---: |
| [![Stage 04 Galaga Phosphor Cabinet](assets/preview-offset-04.webp)](backgrounds/ra_04_galaga_cabinet_glow_right.webp) | [![Stage 19 Neon CRT Workstation Showcase](assets/preview-showcase-19.webp)](backgrounds/ra_19_showcase_neon_crt_workstation.webp) |

<details>
<summary><strong>View All 23 Wallpaper Plates & Unsplash Photographer Credits (17 Offset Vector Noir + 6 Centered Showcase)</strong></summary>

#### Offset Vector Noir Plates (`ra_01`–`ra_17`, Alternating Left / Right)

1. [`ra_01_arcade_cabinet_row_left.webp`](backgrounds/ra_01_arcade_cabinet_row_left.webp) — Arcade Cabinet Row (Offset Left) — Photo by **Branden Skeli** (`branden-skeli-SwMvGB_5nk4-unsplash.jpg`)
2. [`ra_02_neon_crt_workstation_right.webp`](backgrounds/ra_02_neon_crt_workstation_right.webp) — Neon CRT Workstation (Offset Right) — Photo by **Lorenzo Herrera** (`lorenzo-herrera-p0j-mE6mGo4-unsplash.jpg`)
3. [`ra_03_frogger_midnight_arcade_left.webp`](backgrounds/ra_03_frogger_midnight_arcade_left.webp) — Midnight Coin-Op Hall (Offset Left) — Photo by **Ben Neale** (`ben-neale-zpxKdH_xNSI-unsplash.jpg`)
4. [`ra_04_galaga_cabinet_glow_right.webp`](backgrounds/ra_04_galaga_cabinet_glow_right.webp) — Galaga Phosphor Cabinet (Offset Right) — Photo by **George Flowers** (`george-flowers-PjcIWKTopCE-unsplash.jpg`)
5. [`ra_05_vector_terminal_glow_left.webp`](backgrounds/ra_05_vector_terminal_glow_left.webp) — Dual-Tone CRT Terminal (Offset Left) — Photo by **Lorenzo Herrera** (`lorenzo-herrera-VFiQvZPlm2k-unsplash.jpg`)
6. [`ra_06_gameboy_noir_silhouette_right.webp`](backgrounds/ra_06_gameboy_noir_silhouette_right.webp) — Handheld Noir Silhouette (Offset Right) — Photo by **Guillaume Coupy** (`guillaume-coupy-Zdkn765eMZs-unsplash.jpg`)
7. [`ra_07_commodore_64_midnight_left.webp`](backgrounds/ra_07_commodore_64_midnight_left.webp) — Commodore 64 Desk (Offset Left) — Photo by **Alexander Grigoryev** (`alexander-grigoryev-YSEp8dLK8K8-unsplash.jpg`)
8. [`ra_08_sega_crt_stack_right.webp`](backgrounds/ra_08_sega_crt_stack_right.webp) — SEGA Neon CRT Stack (Offset Right) — Photo by **Ivan Rudoy** (`ivan-rudoy-H1CzGhDhSAY-unsplash.jpg`)
9. [`ra_09_atari_cx40_joystick_left.webp`](backgrounds/ra_09_atari_cx40_joystick_left.webp) — Atari CX40 Joystick (Offset Left) — Photo by **Phil Strahl** (`phil-strahl-Cv0E78BiCvc-unsplash.jpg`)
10. [`ra_10_sega_master_pad_right.webp`](backgrounds/ra_10_sega_master_pad_right.webp) — Master System Control Pad (Offset Right) — Photo by **Nik** (`nik-ViFOxRiPT7Q-unsplash.jpg`)
11. [`ra_11_neon_crt_lounge_left.webp`](backgrounds/ra_11_neon_crt_lounge_left.webp) — Neon CRT Lounge (Offset Left) — Photo by **Olena Bohovyk** (`olena-bohovyk-U4Mpfqrt-_k-unsplash.jpg`)
12. [`ra_12_crt_platformer_row_right.webp`](backgrounds/ra_12_crt_platformer_row_right.webp) — 16-Bit CRT Lineup (Offset Right) — Photo by **Ivan Rudoy** (`ivan-rudoy-cJjkxNyCnPE-unsplash.jpg`)
13. [`ra_13_arcade_nook_cabinet_left.webp`](backgrounds/ra_13_arcade_nook_cabinet_left.webp) — Horizon Cabinet Nook (Offset Left) — Photo by **Grigorii Shcheglov** (`grigorii-shcheglov-1kN3iOMaE7E-unsplash.jpg`)
14. [`ra_14_sega_battletoads_stack_right.webp`](backgrounds/ra_14_sega_battletoads_stack_right.webp) — Battletoads CRT Wall (Offset Right) — Photo by **Tasha Kostyuk** (`tasha-kostyuk-wPoDpsEEWdc-unsplash.jpg`)
15. [`ra_15_handheld_pixel_desk_left.webp`](backgrounds/ra_15_handheld_pixel_desk_left.webp) — Pixel Desk Glow (Offset Left) — Photo by **Branden Skeli** (`branden-skeli-ssVt_BoJV2U-unsplash.jpg`)
16. [`ra_16_neon_alley_crt_right.webp`](backgrounds/ra_16_neon_alley_crt_right.webp) — Midnight Alley Arcade (Offset Right) — Photo by **Ciaran O'Brien** (`ciaran-o-brien-Xvxu4Temztk-unsplash.jpg`)
17. [`ra_17_n64_crt_kiosk_left.webp`](backgrounds/ra_17_n64_crt_kiosk_left.webp) — Retro CRT Kiosk (Offset Left) — Photo by **Aaron Douglas** (`aaron-douglas-EJWVxOpVgc8-unsplash.jpg`)

#### Centered Showcase Variants (`ra_18`–`ra_23`, Landscape Hero Shots)

18. [`ra_18_showcase_arcade_cabinet_row.webp`](backgrounds/ra_18_showcase_arcade_cabinet_row.webp) — Showcase: Arcade Cabinet Row — Photo by **Branden Skeli** (`branden-skeli-SwMvGB_5nk4-unsplash.jpg`)
19. [`ra_19_showcase_neon_crt_workstation.webp`](backgrounds/ra_19_showcase_neon_crt_workstation.webp) — Showcase: Neon CRT Workstation — Photo by **Lorenzo Herrera** (`lorenzo-herrera-p0j-mE6mGo4-unsplash.jpg`)
20. [`ra_20_showcase_frogger_midnight_arcade.webp`](backgrounds/ra_20_showcase_frogger_midnight_arcade.webp) — Showcase: Midnight Coin-Op Hall — Photo by **Ben Neale** (`ben-neale-zpxKdH_xNSI-unsplash.jpg`)
21. [`ra_21_showcase_vector_terminal_glow.webp`](backgrounds/ra_21_showcase_vector_terminal_glow.webp) — Showcase: Dual-Tone CRT Terminal — Photo by **Lorenzo Herrera** (`lorenzo-herrera-VFiQvZPlm2k-unsplash.jpg`)
22. [`ra_22_showcase_commodore_64_midnight.webp`](backgrounds/ra_22_showcase_commodore_64_midnight.webp) — Showcase: Commodore 64 Desk — Photo by **Alexander Grigoryev** (`alexander-grigoryev-YSEp8dLK8K8-unsplash.jpg`)
23. [`ra_23_showcase_neon_crt_lounge.webp`](backgrounds/ra_23_showcase_neon_crt_lounge.webp) — Showcase: Neon CRT Lounge — Photo by **Olena Bohovyk** (`olena-bohovyk-U4Mpfqrt-_k-unsplash.jpg`)

</details>

---

## Color Palette — "Phosphor Black & Vector Noir"

| Role | Name | Hex | Contrast on `#0a0b10` |
| :--- | :--- | :---: | :---: |
| Background | Phosphor Black | `#0a0b10` | — |
| Dark Surface | Cabinet Shadow | `#111420` | — |
| Raised Surface (`color8`) | CRT Bezel | `#1a1f33` | — |
| Selection Background | Deep Cobalt Glow | `#1d2a44` | — |
| Foreground (`color7`) | Phosphor White | `#e6edf7` | `16.68:1` (AAA) |
| Bright Foreground (`color15`) | Vector White | `#f7faff` | `18.79:1` (AAA) |
| Muted | Dim Scanline Gray | `#6e7b99` | `4.64:1` (AA) |
| Primary Accent (`color6` / `color14`) | Electric CRT Cyan | `#00d4ff` / `#5ee6ff` | `11.10:1` / `13.33:1` (AAA) |
| Secondary Accent (`color3` / `color11`) | Arcade Amber Yellow | `#ffc83d` / `#ffd970` | `12.71:1` / `14.43:1` (AAA) |
| Red Accent (`color1` / `color9`) | Laser Red | `#ff2a55` / `#ff5c7c` | `5.35:1` / `6.62:1` (AA) |
| Magenta Accent (`color5` / `color13`) | Neon Coin-Op Magenta | `#d926a9` / `#f059c8` | `4.49:1` / `6.52:1` (AA) |
| Green Accent (`color2` / `color10`) | Phosphor Green | `#22e58b` / `#5cf2ab` | `11.84:1` / `13.80:1` (AAA) |
| Blue Accent (`color4` / `color12`) | Cobalt Grid Blue | `#3b82f6` / `#60a5fa` | `5.34:1` / `7.73:1` (AA/AAA) |

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-retro-arcade
```

### Option 2: Manual / Full Local Install (Includes Multi-Monitor Adapter, GTK Hook & Strata Palette)

```bash
git clone https://github.com/techaeris/omarchy-theme-retro-arcade.git
cd omarchy-theme-retro-arcade
./install.sh
omarchy-theme-set retro-arcade
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

### Bundled Companion Extras

#### 1. `Retro-Vector-81` Custom Cursor Pack (XCursor + Hyprcursor)

<div align="center">
  <img src="assets/cursor-preview.png" alt="Retro-Vector-81 Custom Cursor Pack Preview — Vector Ship Pointer, Text, Grab, Resize & 8-Frame Rotating CRT Radar Wait Spinner" width="100%" />
  <br />
  <em>Dual multi-size XCursor (24/32/48px) &amp; native SVG Hyprcursor (<code>.hlc</code>) pack rendered on Phosphor Black (<code>#0a0b10</code>)</em>
</div>

<br />

```bash
mkdir -p ~/.local/share/icons
cp -a cursors/Retro-Vector-81 ~/.local/share/icons/
hyprctl setcursor Retro-Vector-81 24
```

#### 2. Custom 1981 Vector Arcade Fastfetch Layout

```bash
mkdir -p ~/.config/fastfetch
cp fastfetch/retro-arcade.txt fastfetch/config.jsonc ~/.config/fastfetch/
```

#### 3. Lockscreen Explorer QML Designs (`RetroArcadeCabinet.qml` & `RetroArcadeHUD.qml`)

| Centered Cabinet (`RetroArcadeCabinet.qml`) | Asymmetric Vector HUD (`RetroArcadeHUD.qml`) |
| :---: | :---: |
| ![RetroArcadeCabinet Lockscreen](assets/lockscreen-retro-arcade-cabinet.webp) | ![RetroArcadeHUD Lockscreen](assets/lockscreen-retro-arcade-hud.webp) |

<div align="center">
  <em>Two optional Lockscreen Explorer presets: Centered Phosphor-Cyan &amp; Amber Cabinet over Stage 18 &amp; Asymmetric Bottom-Left 1981 High-Score / <code>INSERT COIN</code> Vector HUD over Stage 02</em>
</div>

<br />

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/RetroArcadeCabinet.qml lock-designs/RetroArcadeHUD.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

#### 4. Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="1980s Retro Arcade — 1981 Vector Noir Custom ASCII Screensaver Preview" width="100%" />
  <br />
  <em>Custom Omarchy 4.6+ UTF-8 block-art screensaver (<code>screensaver/screensaver.txt</code>) featuring a classic 1981 coin-op HUD, twin-cannon Galaga/Gyruss-style pixel starship, and chunky <code>INSERT COIN</code> arcade block typography</em>
</div>

<br />

```bash
mkdir -p ~/.config/omarchy/branding
cp screensaver/screensaver.txt ~/.config/omarchy/branding/screensaver.txt
omarchy launch screensaver force
```

#### 5. Discord / Vencord Theme

A self-contained [`vencord.theme.css`](vencord.theme.css) theme file (compatible with **Vencord**, **Vesktop**, and **BetterDiscord**, with zero external `@import` dependencies) is included at the repository root to match **Retro Arcade**'s phosphor black surfaces and electric CRT cyan accents.

1. Drop [`vencord.theme.css`](vencord.theme.css) into your Discord client's `themes/` folder (for example `~/.config/vesktop/themes/`, `~/.config/Vencord/themes/`, or `~/.config/BetterDiscord/themes/`):
   ```bash
   # Example for Vesktop (adjust path for Vencord or BetterDiscord)
   mkdir -p ~/.config/vesktop/themes
   cp vencord.theme.css ~/.config/vesktop/themes/retro-arcade.theme.css
   ```
2. Open Discord/Vesktop → **Settings → Themes** (or **Vencord → Themes**) and enable **Retro Arcade — 1981 Vector Noir**.

---

## License & Attribution

All theme configuration files, color palette definitions (`colors.toml`, `shell.toml`, `btop.theme`, `strata.toml`, `waybar.css`, `gtk.css`, `chromium.theme`, `icons.theme`), installation hooks (`hooks/`), wallpaper generator and multi-monitor adaptation scripts (`scripts/`), custom `Retro-Vector-81` cursor builder and pack (`cursors/`), Lockscreen Explorer QML presets (`lock-designs/`), `fastfetch` ASCII emblem and configuration (`fastfetch/`), and original branding artwork & Vector Noir graphic overlays are released under the **[MIT License](LICENSE)**.

> **Photography Attribution (Unsplash License):** All 17 underlying retro arcade, CRT, and vintage console photographs framed inside `backgrounds/` and `assets/` are sourced from [Unsplash](https://unsplash.com/) and used under the [Unsplash License](https://unsplash.com/license). Photographer credits and original Unsplash filenames are preserved in the Wallpaper Collection section above: Aaron Douglas, Alexander Grigoryev, Ben Neale, Branden Skeli, Ciaran O'Brien, George Flowers, Grigorii Shcheglov, Guillaume Coupy, Ivan Rudoy, Lorenzo Herrera, Nik, Olena Bohovyk, Phil Strahl, and Tasha Kostyuk.

---

<div align="center">
  <em>built by TECHAERIS</em>
</div>
