"""Two Worlds — Colliding Sapphire & Rose-Gold Galaxies in Python.

4,400 vectorized 3D spiral stars split into two separate galaxies—His
Sapphire-Silver spiral and Her Rose-Gold spiral—connected by a glowing
gravitational starlight bridge as they spiral closer (2.55-7.20s), then
collide at 7.20s into one tilted dual-color galaxy wrapped in a 3D infinity ring.

Run live interactive window:
    python two_worlds_galaxy.py [--size WxH]

Export verification snapshots:
    python two_worlds_galaxy.py --snapshot ./check_frames

Controls:
    Space   Pause / Resume
    R       Restart timeline from 0.0s
    C       Cycle cosmic romantic themes
    Esc/Q   Quit
"""

from __future__ import annotations

import argparse
import math
import os
import time
from pathlib import Path

import numpy as np
import pygame
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 540, 960
FPS = 60
DURATION = 14.00

HOOK_END = 0.55
IDE_START = 0.55
IDE_END = 2.55
ORBIT_START = 2.55
DROP_T = 7.20
MERGE_END = 8.45
QUOTE_START = 7.70
TITLE_START = 8.15

N_STARS = 4400

FONT_CONSOLA = r"C:\Windows\Fonts\consola.ttf"
FONT_CONSOLAB = r"C:\Windows\Fonts\consolab.ttf"
FONT_GEORGIAI = r"C:\Windows\Fonts\georgiai.ttf"
FONT_GEORGIAB = r"C:\Windows\Fonts\georgiab.ttf"

THEMES = [
    {
        "name": "Sapphire & Rose-Gold Collision",
        "bg": (4, 5, 12),
        "boy_core": (146, 224, 255),
        "boy_arm": (62, 138, 248),
        "girl_core": (255, 212, 178),
        "girl_arm": (245, 76, 138),
        "inf": (255, 214, 132),
        "title_fg": (255, 228, 198),
        "title_glow": (182, 102, 255),
        "quote_glow": (96, 186, 255),
    },
    {
        "name": "Obsidian Gold & Violet",
        "bg": (5, 4, 11),
        "boy_core": (255, 226, 138),
        "boy_arm": (248, 148, 42),
        "girl_core": (232, 182, 255),
        "girl_arm": (162, 62, 255),
        "inf": (255, 232, 168),
        "title_fg": (255, 232, 164),
        "title_glow": (212, 92, 255),
        "quote_glow": (255, 168, 62),
    },
    {
        "name": "Emerald & Ruby Cosmos",
        "bg": (3, 7, 11),
        "boy_core": (162, 255, 222),
        "boy_arm": (48, 212, 168),
        "girl_core": (255, 194, 206),
        "girl_arm": (245, 58, 98),
        "inf": (255, 228, 152),
        "title_fg": (236, 255, 244),
        "title_glow": (245, 72, 118),
        "quote_glow": (62, 224, 178),
    },
]

CODE_LINES = [
    ("# two_worlds_galaxy.py — Orbit Merge", (122, 134, 162)),
    ("from cosmos3d import Galaxy, Infinity", (196, 148, 255)),
    ("", (200, 200, 200)),
    ("his = Galaxy(stars=2200, tint='sapphire')", (128, 224, 248)),
    ("hers = Galaxy(stars=2200, tint='rose_gold')", (255, 164, 196)),
    ("bridge = his.pull_gravity(hers)", (162, 232, 172)),
    ("Infinity.collide(his, hers, at=7.2)", (255, 206, 112)),
]


def clamp01(val: float) -> float:
    return 0.0 if val < 0.0 else (1.0 if val > 1.0 else val)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    u = clamp01((x - edge0) / max(1e-6, edge1 - edge0))
    return u * u * (3.0 - 2.0 * u)


def ease_out_cubic(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = clamp01(u)
    return 4.0 * u ** 3 if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0


def lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    u = clamp01(u)
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * u)),
        int(round(c0[1] + (c1[1] - c0[1]) * u)),
        int(round(c0[2] + (c1[2] - c0[2]) * u)),
    )


def load_pil_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    sz = max(10, int(round(size)))
    if Path(path).exists():
        return ImageFont.truetype(path, sz)
    return ImageFont.load_default()


def pil_to_rgb_surface(img: Image.Image) -> pygame.Surface:
    rgb = img.convert("RGB")
    return pygame.image.frombytes(rgb.tobytes(), rgb.size, "RGB")


def render_glow_text_surface(
    text: str,
    font_path: str,
    size: int,
    fg_rgb: tuple[int, int, int],
    glow_rgb: tuple[int, int, int],
    blur_radius: float = 8.5,
) -> pygame.Surface:
    font = load_pil_font(font_path, size)
    pad = max(14, int(round(blur_radius * 2.5)))
    dummy = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    bbox = ImageDraw.Draw(dummy).textbbox((0, 0), text, font=font)
    tw, th = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
    cw, ch = tw + pad * 2, th + pad * 2
    tx, ty = pad - bbox[0], pad - bbox[1]

    glow_l = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(glow_l).text((tx, ty), text, font=font, fill=(*glow_rgb, 240))
    glow_l = glow_l.filter(ImageFilter.GaussianBlur(blur_radius))

    fg_l = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(fg_l).text((tx, ty), text, font=font, fill=(*fg_rgb, 255))

    base = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
    comp = Image.alpha_composite(base, glow_l)
    comp = Image.alpha_composite(comp, fg_l)
    return pil_to_rgb_surface(comp)


def build_core_glow(sz: int, col: tuple[int, int, int]) -> pygame.Surface:
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = sz * 0.5
    d.ellipse((c - sz * 0.42, c - sz * 0.42, c + sz * 0.42, c + sz * 0.42), fill=(*col, 72))
    d.ellipse((c - sz * 0.20, c - sz * 0.20, c + sz * 0.20, c + sz * 0.20), fill=(255, 248, 242, 165))
    im = im.filter(ImageFilter.GaussianBlur(max(4, sz * 0.14)))
    base = Image.new("RGBA", (sz, sz), (0, 0, 0, 255))
    return pil_to_rgb_surface(Image.alpha_composite(base, im))


def build_ide_card_surface(scale: float) -> pygame.Surface:
    cw = int(round(472 * scale))
    ch = int(round(360 * scale))
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle(
        (2, 2, cw - 3, ch - 3),
        radius=max(10, int(round(18 * scale))),
        fill=(12, 14, 26, 255),
        outline=(118, 128, 212, 255),
        width=max(2, int(round(1.6 * scale))),
    )
    hdr_h = int(round(44 * scale))
    draw.rounded_rectangle(
        (4, 4, cw - 5, hdr_h + int(round(10 * scale))),
        radius=max(8, int(round(16 * scale))),
        fill=(18, 21, 36, 255),
    )
    draw.rectangle((4, hdr_h - 4, cw - 5, hdr_h + int(round(10 * scale))), fill=(18, 21, 36, 255))
    draw.line((6, hdr_h + 4, cw - 7, hdr_h + 4), fill=(48, 56, 86, 255), width=max(1, int(round(scale))))

    dot_r = max(3, int(round(5.5 * scale)))
    dot_y = hdr_h // 2 + 1
    for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        dx = int(round((22 + i * 19) * scale))
        draw.ellipse((dx - dot_r, dot_y - dot_r, dx + dot_r, dot_y + dot_r), fill=col)

    f_tab = load_pil_font(FONT_CONSOLA, max(10, int(round(12 * scale))))
    draw.text((int(round(88 * scale)), int(round(15 * scale))), "two_worlds_galaxy.py", font=f_tab, fill=(198, 212, 238))

    bw = int(round(98 * scale))
    bh = int(round(26 * scale))
    bx = cw - bw - int(round(16 * scale))
    by = (hdr_h - bh) // 2 + 2
    draw.rounded_rectangle(
        (bx, by, bx + bw, by + bh),
        radius=bh // 2,
        fill=(24, 28, 52, 255),
        outline=(168, 138, 255, 255),
        width=max(1, int(round(1.5 * scale))),
    )
    f_btn = load_pil_font(FONT_CONSOLAB, max(10, int(round(11.5 * scale))))
    bbox = draw.textbbox((0, 0), "▶ Collide", font=f_btn)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((bx + (bw - tw) * 0.5 - bbox[0], by + (bh - th) * 0.5 - bbox[1]), "▶ Collide", font=f_btn, fill=(224, 214, 255))

    f_stat = load_pil_font(FONT_CONSOLA, max(9, int(round(10.5 * scale))))
    draw.text(
        (int(round(20 * scale)), ch - int(round(32 * scale))),
        "> Ready  ·  4,400 spiral stars · Eternity ring",
        font=f_stat,
        fill=(148, 162, 198),
    )
    return pil_to_rgb_surface(canvas)


class TwoWorldsGalaxyEngine:
    """4,400 3D stars forming colliding His & Hers spiral galaxies + ∞ ring."""

    def __init__(self, width: int = W, height: int = H, theme_idx: int = 0) -> None:
        self.w = int(width)
        self.h = int(height)
        self.scale = self.w / 540.0
        self.cx = self.w * 0.5
        self.cy = self.h * 0.44
        self.theme_idx = theme_idx % len(THEMES)

        pygame.font.init()
        self.mono_font = pygame.font.Font(
            FONT_CONSOLAB if Path(FONT_CONSOLAB).exists() else None,
            max(12, int(round(14 * self.scale))),
        )

        self._init_stars()
        self._init_theme_assets()
        self.ide_card = build_ide_card_surface(self.scale)
        self.ide_pos = ((self.w - self.ide_card.get_width()) // 2, int(round(self.h * 0.255)))

    def _init_stars(self) -> None:
        rng = np.random.default_rng(707)
        half = N_STARS // 2
        self.is_girl = np.zeros(N_STARS, dtype=bool)
        self.is_girl[half:] = True

        # Spiral arm radius, angle & local vertical thickness for both separated & merged poses
        self.s_rad = np.power(rng.uniform(0.02, 1.0, N_STARS), 0.72).astype(np.float32)
        arm = rng.integers(0, 3, N_STARS)
        self.s_ang = ((arm / 3.0) * math.tau + self.s_rad * 4.2 + rng.normal(0.0, 0.34, N_STARS)).astype(np.float32)
        self.s_y = (rng.normal(0.0, 1.0, N_STARS) * 9.0 * self.scale * (1.15 - 0.8 * self.s_rad)).astype(np.float32)
        self.s_sz = rng.choice([1, 1, 1, 2], N_STARS).astype(np.int32)
        self.s_phase = rng.uniform(0.0, math.tau, N_STARS).astype(np.float32)

        # 160 golden gravitational tidal bridge stars between the two cores
        self.bridge_u = np.linspace(0.0, 1.0, 160, dtype=np.float32)
        self.bridge_jit = rng.normal(0.0, 7.5 * self.scale, (160, 2)).astype(np.float32)

    def _init_theme_assets(self) -> None:
        th = THEMES[self.theme_idx]
        gsz = max(48, int(round(120 * self.scale)))
        self.boy_core_surf = build_core_glow(gsz, th["boy_core"])
        self.girl_core_surf = build_core_glow(gsz, th["girl_core"])
        self.merged_core_surf = build_core_glow(int(round(180 * self.scale)), th["inf"])

        self.badge_surf = render_glow_text_surface(
            "O N E   U N I V E R S E",
            FONT_GEORGIAB,
            int(round(15.5 * self.scale)),
            th["title_fg"],
            th["title_glow"],
            blur_radius=7.5 * self.scale,
        )
        self.quote_l1 = render_glow_text_surface(
            '"Meri duniya alag thi, teri alag..."',
            FONT_GEORGIAI,
            int(round(15.5 * self.scale)),
            (242, 246, 255),
            th["quote_glow"],
            blur_radius=5.0 * self.scale,
        )
        self.quote_l2 = render_glow_text_surface(
            '"...phir ek din dono takra gayi."',
            FONT_GEORGIAI,
            int(round(15.5 * self.scale)),
            (255, 224, 232),
            th["title_glow"],
            blur_radius=5.0 * self.scale,
        )
        self.title_surf = render_glow_text_surface(
            "T W O   W O R L D S",
            FONT_GEORGIAB,
            int(round(23 * self.scale)),
            th["title_fg"],
            th["title_glow"],
            blur_radius=10.0 * self.scale,
        )

    def set_theme(self, idx: int) -> None:
        self.theme_idx = idx % len(THEMES)
        self._init_theme_assets()

    def _draw_cosmos(self, surf: pygame.Surface, cur_t: float, alpha_u: float) -> None:
        th = THEMES[self.theme_idx]
        orbit_u = clamp01((cur_t - ORBIT_START) / max(1e-6, DROP_T - ORBIT_START)) if cur_t < DROP_T else 1.0
        merge_u = ease_in_out_cubic(clamp01((cur_t - DROP_T) / max(1e-6, MERGE_END - DROP_T))) if cur_t >= DROP_T else 0.0

        # Spiral orbital decay: two cores orbit closer until colliding smoothly at 7.20s!
        sep = 115.0 * self.scale * (1.0 - ease_in_out_cubic(orbit_u)) * (1.0 - merge_u)
        orb_ang = 0.58 + orbit_u * 2.15 + merge_u * 0.85
        c1x = -sep * math.cos(orb_ang)
        c1y = -sep * math.sin(orb_ang) * 0.62
        c2x = sep * math.cos(orb_ang)
        c2y = sep * math.sin(orb_ang) * 0.62

        # Glowing cores
        if merge_u < 0.95:
            ca = int(round(alpha_u * (1.0 - merge_u) * 235))
            for cx_o, cy_o, sp in ((c1x, c1y, self.boy_core_surf), (c2x, c2y, self.girl_core_surf)):
                sp.set_alpha(ca)
                surf.blit(
                    sp,
                    (int(round(self.cx + cx_o - sp.get_width() * 0.5)), int(round(self.cy + cy_o - sp.get_height() * 0.5))),
                    special_flags=pygame.BLEND_RGB_ADD,
                )
                sp.set_alpha(None)

        if merge_u > 0.05:
            ma = int(round(alpha_u * merge_u * 235))
            self.merged_core_surf.set_alpha(ma)
            surf.blit(
                self.merged_core_surf,
                (int(round(self.cx - self.merged_core_surf.get_width() * 0.5)), int(round(self.cy - self.merged_core_surf.get_height() * 0.5))),
                special_flags=pygame.BLEND_RGB_ADD,
            )
            self.merged_core_surf.set_alpha(None)

        # Glowing tidal bridge connecting the two galaxies while separate (2.55s -> 7.20s)
        if 0.02 < sep / max(1.0, self.scale) and cur_t < DROP_T + 0.35:
            ba = alpha_u * (1.0 - merge_u) * smoothstep(2.55, 3.20, cur_t)
            for i in range(len(self.bridge_u)):
                u = float(self.bridge_u[i])
                arch = math.sin(u * math.pi) * 24.0 * self.scale
                bx = self.cx + c1x + (c2x - c1x) * u + self.bridge_jit[i, 0] * 0.4
                by = self.cy + c1y + (c2y - c1y) * u + math.sin(u * 4.0 - cur_t * 3.0) * 6.0 * self.scale - arch * 0.35 + self.bridge_jit[i, 1] * 0.4
                col_b = lerp_rgb(th["boy_core"], th["girl_core"], u)
                pygame.draw.circle(surf, tuple(int(c * 0.72 * ba) for c in col_b), (int(round(bx)), int(round(by))), 1)

        # Vectorized 3D Spiral Projection of all 4,400 Stars
        g_r = self.s_rad * (102.0 + 108.0 * merge_u) * self.scale
        spin = cur_t * (0.95 + 0.65 * merge_u) - self.s_rad * (1.2 + 0.8 * merge_u)
        ang = self.s_ang + np.where(self.is_girl, -spin if merge_u < 0.5 else spin, spin)

        lx = g_r * np.cos(ang)
        lz = g_r * np.sin(ang)
        ly = self.s_y

        # Separate local tilts before merging -> Grand tilted 3D spiral galaxy after drop
        pitch = 0.72 - 0.14 * merge_u
        cp, sp_v = math.cos(pitch), math.sin(pitch)
        y_tilted = ly * cp - lz * sp_v
        z_tilted = ly * sp_v + lz * cp

        ox_arr = np.where(self.is_girl, c2x, c1x)
        oy_arr = np.where(self.is_girl, c2y, c1y)

        fov = 720.0 * self.scale
        persp = fov / np.maximum(150.0 * self.scale, fov + z_tilted)
        sx = (self.cx + ox_arr + lx * persp).astype(np.int32)
        sy = (self.cy + oy_arr + y_tilted * persp).astype(np.int32)

        boy_c = tuple(int(c * alpha_u) for c in th["boy_core"])
        boy_a = tuple(int(c * alpha_u) for c in th["boy_arm"])
        girl_c = tuple(int(c * alpha_u) for c in th["girl_core"])
        girl_a = tuple(int(c * alpha_u) for c in th["girl_arm"])

        for i in range(0, N_STARS, 2):  # Step 2 gives crisp 2,200 star density at < 4ms
            px_i, py_i = int(sx[i]), int(sy[i])
            if 0 <= px_i < self.w and 0 <= py_i < self.h:
                is_core = self.s_rad[i] < 0.38
                col = (girl_c if is_core else girl_a) if self.is_girl[i] else (boy_c if is_core else boy_a)
                r_dot = 1 if self.s_sz[i] == 1 else max(1, int(round(1.6 * self.scale)))
                pygame.draw.circle(surf, col, (px_i, py_i), r_dot)

        # 3D Infinite Eternity Ring (∞ Lemniscate) gracefully cradling merged galaxy after 7.20s!
        if cur_t >= DROP_T:
            ia = smoothstep(DROP_T + 0.15, DROP_T + 0.95, cur_t) * alpha_u
            if ia > 0.03:
                yaw_i = (cur_t - DROP_T) * 0.42
                cy_i, sy_i = math.cos(yaw_i), math.sin(yaw_i)
                inf_pts = []
                r_inf = 158.0 * self.scale
                for k in range(120):
                    u = (k / 119.0) * math.tau
                    den = 1.0 + math.sin(u) ** 2
                    ix0 = r_inf * math.cos(u) / den
                    iy0 = r_inf * 0.72 * math.sin(u) * math.cos(u) / den
                    iz0 = 42.0 * self.scale * math.sin(u)
                    x1 = ix0 * cy_i + iz0 * sy_i
                    z1 = -ix0 * sy_i + iz0 * cy_i
                    p = fov / max(150.0 * self.scale, fov + z1)
                    inf_pts.append((self.cx + x1 * p, self.cy + iy0 * p))
                pygame.draw.lines(surf, tuple(int(c * 0.28 * ia) for c in th["inf"]), True, inf_pts, max(3, int(round(6.0 * self.scale))))
                pygame.draw.lines(surf, tuple(int(c * 0.92 * ia) for c in th["inf"]), True, inf_pts, max(2, int(round(2.0 * self.scale))))

    def _render_ide_phase(self, surf: pygame.Surface, cur_t: float) -> None:
        ix, iy = self.ide_pos
        card = self.ide_card.copy()

        type_u = clamp01((cur_t - IDE_START) / 1.45)
        total_chars = sum(max(1, len(line)) for line, _ in CODE_LINES)
        chars_left = int(round(type_u * total_chars))

        y_off = int(round(68 * self.scale))
        x_pad = int(round(22 * self.scale))
        lh = int(round(32 * self.scale))
        code_pf = pygame.font.Font(FONT_CONSOLA if Path(FONT_CONSOLA).exists() else None, max(11, int(round(12.2 * self.scale))))

        for idx, (text, col) in enumerate(CODE_LINES):
            if chars_left <= 0:
                break
            take = min(len(text), chars_left)
            chars_left -= max(1, len(text))
            sub = text[:take]
            if sub:
                card.blit(code_pf.render(sub, True, col), (x_pad, y_off + idx * lh))
            if take < len(text) and int(cur_t * 6) % 2 == 0:
                tw = code_pf.size(sub)[0]
                pygame.draw.rect(card, (168, 138, 255), (x_pad + tw + 2, y_off + idx * lh + 2, max(2, int(round(2 * self.scale))), int(round(15 * self.scale))))
                break

        if cur_t >= 1.75:
            cu = ease_out_cubic(clamp01((cur_t - 1.75) / 0.45))
            cx0, cy0 = 210 * self.scale, 260 * self.scale
            cx1, cy1 = card.get_width() - 62 * self.scale, 24 * self.scale
            mx, my = cx0 + (cx1 - cx0) * cu, cy0 + (cy1 - cy0) * cu
            cs = 0.82 if 2.20 <= cur_t <= 2.34 else 1.0
            pts = [
                (mx, my),
                (mx, my + int(round(16 * self.scale * cs))),
                (mx + int(round(4.5 * self.scale * cs)), my + int(round(12.5 * self.scale * cs))),
                (mx + int(round(11 * self.scale * cs)), my + int(round(11.5 * self.scale * cs))),
            ]
            pygame.draw.polygon(card, (248, 244, 236), pts)
            pygame.draw.polygon(card, (18, 18, 28), pts, max(1, int(round(self.scale))))
            if cur_t >= 2.22:
                pr = int(round((cur_t - 2.22) * 160 * self.scale))
                if 2 < pr < int(round(46 * self.scale)):
                    pygame.draw.circle(card, (168, 138, 255), (int(cx1), int(cy1)), pr, max(1, int(round(1.5 * self.scale))))

        alpha_u = 1.0 - smoothstep(2.28, IDE_END, cur_t)
        if alpha_u > 0.02:
            card.set_alpha(int(round(alpha_u * 255)))
            surf.blit(card, (ix, iy))

    def render_frame(self, surf: pygame.Surface, cur_t: float) -> None:
        t = cur_t % DURATION
        th = THEMES[self.theme_idx]
        surf.fill(th["bg"])

        if t < HOOK_END:
            fade = 1.0 - smoothstep(0.32, HOOK_END, t)
            self._draw_cosmos(surf, 10.2 + t, fade)
            tp = self.title_surf.copy()
            tp.set_alpha(int(round(fade * 240)))
            surf.blit(tp, ((self.w - tp.get_width()) // 2, int(round(self.h * 0.83))), special_flags=pygame.BLEND_RGB_ADD)

        if IDE_START <= t <= IDE_END:
            self._render_ide_phase(surf, t)

        if t >= 2.35:
            ca = smoothstep(2.35, 2.75, t)
            self._draw_cosmos(surf, t, ca)

            if DROP_T <= t <= DROP_T + 0.90:
                su = (t - DROP_T) / 0.90
                sr = int(round(self.w * (0.04 + 0.58 * ease_out_cubic(su))))
                sca = (1.0 - su) ** 1.3
                scol = tuple(int(c * sca) for c in th["inf"])
                pygame.draw.circle(surf, scol, (int(self.cx), int(self.cy)), sr, max(1, int(round(2.6 * self.scale * sca))))

            hdr_y = int(round(self.h * 0.10))
            if t < DROP_T + 0.15:
                hf = ca * (1.0 - smoothstep(DROP_T - 0.10, DROP_T + 0.15, t))
                if hf > 0.03:
                    lbl = "GRAVITY PULL  ·  4,400 STARS"
                    ts = self.mono_font.render(lbl, True, tuple(int(c * hf) for c in th["boy_core"]))
                    surf.blit(ts, ((self.w - ts.get_width()) // 2, hdr_y - ts.get_height() // 2))

            if t >= DROP_T - 0.05:
                ba = smoothstep(DROP_T - 0.05, DROP_T + 0.40, t)
                bs = self.badge_surf.copy()
                bs.set_alpha(int(round(ba * 245)))
                surf.blit(bs, ((self.w - bs.get_width()) // 2, hdr_y - bs.get_height() // 2), special_flags=pygame.BLEND_RGB_ADD)

        if t >= QUOTE_START:
            q1a = smoothstep(QUOTE_START, QUOTE_START + 0.55, t)
            q1 = self.quote_l1.copy()
            q1.set_alpha(int(round(q1a * 245)))
            surf.blit(q1, ((self.w - q1.get_width()) // 2, int(round(self.h * 0.742))), special_flags=pygame.BLEND_RGB_ADD)

            q2a = smoothstep(QUOTE_START + 0.30, QUOTE_START + 0.85, t)
            q2 = self.quote_l2.copy()
            q2.set_alpha(int(round(q2a * 245)))
            surf.blit(q2, ((self.w - q2.get_width()) // 2, int(round(self.h * 0.788))), special_flags=pygame.BLEND_RGB_ADD)

        if t >= TITLE_START:
            ta = smoothstep(TITLE_START, TITLE_START + 0.65, t)
            tc = self.title_surf.copy()
            tc.set_alpha(int(round(ta * 255)))
            surf.blit(tc, ((self.w - tc.get_width()) // 2, int(round(self.h * 0.848))), special_flags=pygame.BLEND_RGB_ADD)


def parse_size(s: str) -> tuple[int, int]:
    parts = s.lower().split("x")
    return int(parts[0]), int(parts[1])


def run_snapshots(out_dir: Path, width: int, height: int) -> None:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = TwoWorldsGalaxyEngine(width=width, height=height)
    surf = pygame.Surface((width, height))

    times_s = [0.20, 1.80, 3.80, 5.80, 7.00, 7.70, 9.40, 11.50]
    thumbs: list[Image.Image] = []
    ms_list: list[float] = []

    for ts in times_s:
        t0 = time.perf_counter()
        engine.render_frame(surf, ts)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        ms_list.append(dt_ms)

        im = Image.frombytes("RGB", (width, height), pygame.image.tobytes(surf, "RGB"))
        fname = out_dir / f"frame_{ts:.2f}s.png"
        im.save(fname, "PNG")
        thumbs.append(im.resize((270, 480), Image.Resampling.LANCZOS))
        print(f"Snapshot t={ts:5.2f}s -> {fname.name} ({dt_ms:5.2f} ms)")

    sheet = Image.new("RGB", (270 * 4, 480 * 2), (10, 10, 16))
    for i, th_im in enumerate(thumbs):
        sheet.paste(th_im, ((i % 4) * 270, (i // 4) * 480))
    sheet_path = out_dir / "contact_sheet.png"
    sheet.save(sheet_path, "PNG")
    print(f"Saved contact sheet: {sheet_path} | Avg render: {sum(ms_list)/len(ms_list):.2f} ms (max {max(ms_list):.2f} ms)")
    pygame.quit()


def run_live_preview(width: int, height: int) -> None:
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("3. Two Worlds — Colliding Galaxies")
    engine = TwoWorldsGalaxyEngine(width=width, height=height)
    clock = pygame.time.Clock()

    cur_t = 0.0
    paused = False
    running = True
    while running:
        dt = min(0.05, clock.tick(FPS) / 1000.0)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif ev.key == pygame.K_SPACE:
                    paused = not paused
                elif ev.key == pygame.K_r:
                    cur_t = 0.0
                elif ev.key == pygame.K_c:
                    engine.set_theme(engine.theme_idx + 1)

        if not paused:
            cur_t = (cur_t + dt) % DURATION
        engine.render_frame(screen, cur_t)
        pygame.display.flip()
    pygame.quit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Two Worlds Colliding Spiral Galaxies")
    parser.add_argument("--size", default=f"{W}x{H}", help="Window size WxH")
    parser.add_argument("--snapshot", type=Path, help="Output directory for diagnostic snapshots")
    args = parser.parse_args()
    width, height = parse_size(args.size)

    if args.snapshot:
        run_snapshots(args.snapshot, width, height)
    else:
        run_live_preview(width, height)


if __name__ == "__main__":
    main()
