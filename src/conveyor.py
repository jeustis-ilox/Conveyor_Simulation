"""Conveyor — all pygame rendering logic."""

from __future__ import annotations

import math
import pygame

from . import config
from .package import Package


# ---------------------------------------------------------------------------
# Font constants (initialised lazily after pygame.init())
# ---------------------------------------------------------------------------
_font_pkg: pygame.font.Font | None = None
_font_icon: pygame.font.Font | None = None
_font_hud: pygame.font.Font | None = None


def _init_fonts() -> None:
    global _font_pkg, _font_icon, _font_hud
    if _font_pkg is None:
        _font_pkg = pygame.font.SysFont("Arial", 11, bold=True)
        _font_icon = pygame.font.SysFont("Segoe UI Emoji", 18)
        _font_hud = pygame.font.SysFont("Consolas", 14)


# ---------------------------------------------------------------------------
# Main draw entry point
# ---------------------------------------------------------------------------

def draw(
    surface: pygame.Surface,
    packages: list[Package],
    source_name: str,
    total_inducted: int,
    total_damaged: int,
    total_plastic: int,
) -> None:
    """Render the entire scene onto *surface*."""
    _init_fonts()

    w, h = surface.get_size()
    belt_top = int(h * config.BELT_Y_OFFSET)
    belt_bottom = belt_top + config.BELT_HEIGHT

    # Background
    surface.fill(config.COLOUR_BG)

    _draw_belt(surface, w, belt_top, belt_bottom)

    for pkg in packages:
        _draw_package(surface, pkg, belt_top, belt_bottom)

    _draw_hud(surface, w, source_name, total_inducted, total_damaged, total_plastic)


# ---------------------------------------------------------------------------
# Belt
# ---------------------------------------------------------------------------

def _draw_belt(
    surface: pygame.Surface,
    w: int,
    belt_top: int,
    belt_bottom: int,
) -> None:
    # Solid belt surface
    pygame.draw.rect(
        surface,
        config.COLOUR_BELT,
        pygame.Rect(0, belt_top, w, config.BELT_HEIGHT),
    )

    # Top and bottom edges
    pygame.draw.line(surface, (50, 50, 50), (0, belt_top), (w, belt_top), 3)
    pygame.draw.line(surface, (50, 50, 50), (0, belt_bottom), (w, belt_bottom), 3)


# ---------------------------------------------------------------------------
# Package
# ---------------------------------------------------------------------------

def _draw_package(
    surface: pygame.Surface,
    pkg: Package,
    belt_top: int,
    belt_bottom: int,
) -> None:
    scale = config.SCALE
    pix_l = pkg.length * scale
    pix_w = pkg.width * scale

    # Compute the package centre Y from its cross-belt position, clamped to belt
    pkg_centre_y = belt_top + int(pkg.cross_belt_pos * scale)
    pkg_centre_y = max(belt_top + int(pix_w / 2), min(belt_bottom - int(pix_w / 2), pkg_centre_y))

    render_w = pix_w

    # Choose fill colour
    fill = config.COLOUR_PACKAGE_PLASTIC if pkg.plastic else config.COLOUR_PACKAGE
    border = (
        config.COLOUR_PACKAGE_DAMAGED_BORDER if pkg.damaged
        else config.COLOUR_PACKAGE_BORDER
    )
    border_width = 3 if pkg.damaged else 2

    # Build a surface large enough to hold the rotated rectangle
    diag = int(math.hypot(pix_l, render_w)) + 4
    pkg_surf = pygame.Surface((diag, diag), pygame.SRCALPHA)

    # Draw the rectangle centred on pkg_surf
    cx, cy_local = diag // 2, diag // 2
    rect = pygame.Rect(cx - pix_l / 2, cy_local - render_w / 2, pix_l, render_w)
    pygame.draw.rect(pkg_surf, fill, rect, border_radius=3)
    pygame.draw.rect(pkg_surf, border, rect, border_width, border_radius=3)

    # Draw package ID label
    if _font_pkg:
        lbl = _font_pkg.render(f"#{pkg.id}", True, config.COLOUR_LABEL_ID)
        lbl_rect = lbl.get_rect(center=(cx, cy_local))
        pkg_surf.blit(lbl, lbl_rect)

    # Rotate
    rotated = pygame.transform.rotate(pkg_surf, -pkg.orientation)  # pygame rotates CCW
    rot_rect = rotated.get_rect(center=(int(pkg.x), pkg_centre_y))

    surface.blit(rotated, rot_rect)

    # Overlay icons AFTER blitting the package (screen-space, unrotated)
    _draw_icons(surface, pkg, rot_rect)


def _draw_icons(
    surface: pygame.Surface,
    pkg: Package,
    pkg_screen_rect: pygame.Rect,
) -> None:
    """Draw damage / plastic icons in the top-right corner of the package bounding box."""
    if not _font_icon:
        return

    icon_x = pkg_screen_rect.right - 4
    icon_y = pkg_screen_rect.top + 2

    icons: list[tuple[str, tuple[int, int, int]]] = []
    if pkg.damaged:
        icons.append(("⚠", (220, 60, 60)))
    if pkg.plastic:
        icons.append(("♻", (60, 200, 120)))

    for symbol, colour in icons:
        glyph = _font_icon.render(symbol, True, colour)
        glyph_rect = glyph.get_rect(topright=(icon_x, icon_y))
        surface.blit(glyph, glyph_rect)
        icon_y += glyph_rect.height + 1


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

def _draw_hud(
    surface: pygame.Surface,
    w: int,
    source_name: str,
    total_inducted: int,
    total_damaged: int,
    total_plastic: int,
) -> None:
    if not _font_hud:
        return

    lines = [
        f"Source : {source_name}",
        f"Inducted: {total_inducted}",
        f"Damaged: {total_damaged}",
        f"Plastic: {total_plastic}",
    ]

    padding = 8
    line_h = _font_hud.get_linesize()
    box_w = 180
    box_h = len(lines) * line_h + padding * 2

    hud_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    hud_surf.fill(config.COLOUR_HUD_BG)
    surface.blit(hud_surf, (10, 10))

    for i, line in enumerate(lines):
        txt = _font_hud.render(line, True, config.COLOUR_HUD_TEXT)
        surface.blit(txt, (10 + padding, 10 + padding + i * line_h))
