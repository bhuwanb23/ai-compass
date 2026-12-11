from __future__ import annotations

import glob
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DURATION = 1920, 1080, 30, 60
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]).resolve()
WORK = OUT / 'work'
CAPTURES = WORK / 'captures'
STILLS = WORK / 'stills'
STILLS.mkdir(parents=True, exist_ok=True)
STILL_MODE = '--stills' in sys.argv

COLORS = {
    'navy': '#174F61', 'deep': '#0B2330', 'teal': '#117C78', 'mint': '#B8E6DD',
    'line': '#43B9A3', 'ink': '#172C3F', 'slate': '#55717C', 'paper': '#F8FCFC',
    'white': '#FFFFFF', 'amber': '#E4B35C', 'red': '#D35D64',
}
FONT_PATH = ROOT / 'frontend' / 'node_modules' / '@fontsource-variable' / 'geist' / 'files' / 'geist-latin-wght-normal.woff2'
ASSET_DIR = ROOT / 'frontend' / 'src' / 'assets'

# Demo cursor target: Check button center in capture-normalized coords (pixel-probed).
CHECK_BTN = (0.636, 0.378)


def find_ffmpeg() -> str:
    cands = []
    try:
        import imageio_ffmpeg
        cands.append(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        pass
    cands.append(r'C:/Users/bhuwan.bhawarlal/AppData/Local/Packages/PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0/LocalCache/local-packages/Python313/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe')
    cands += glob.glob(os.path.expanduser('~/.cache/**/ffmpeg*.exe'), recursive=True)[:3]
    cands.append(shutil.which('ffmpeg'))
    for c in cands:
        if c and Path(c).exists():
            return c
    raise RuntimeError(f'ffmpeg not found; tried: {cands}')


def asset(name: str) -> Image.Image:
    return Image.open(ASSET_DIR / name).convert('RGBA')


def load_captures():
    home = Image.open(CAPTURES / 'home.png').convert('RGBA')
    typed = Image.open(CAPTURES / 'home-typed.png').convert('RGBA')
    # Typing overlay = pixels that differ between the two captures (the typed text).
    diff = np.abs(np.asarray(typed.convert('RGB')).astype(np.int16) - np.asarray(home.convert('RGB')).astype(np.int16)).max(axis=2)
    mask = Image.fromarray((diff > 16).astype(np.uint8) * 255, 'L').filter(ImageFilter.MaxFilter(5))
    typed_masked = typed.copy()
    typed_masked.putalpha(ImageChops.multiply(typed.getchannel('A'), mask.point(lambda v: v * 225 // 255)))
    return {
        'HOME': home, 'TYPED': typed_masked,
        'VERDICT': Image.open(CAPTURES / 'verdict.png').convert('RGBA'),
        'COMPARE': Image.open(CAPTURES / 'compare.png').convert('RGBA'),
    }


CAP = load_captures()
COMPASS = asset('compass-mark.png')
LOGO = asset('logo-lockup.png')
HERO = asset('hero-compass.png')
PRIVACY = asset('privacy-shield.png')
SIGNALS = asset('signal-stack.png')
LAYERS = asset('verdict-layers.png')

_font_cache: dict = {}


def font(size: int):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(str(FONT_PATH), size=size)
    return _font_cache[size]


def rgba(hex_color: str, alpha: int = 255):
    v = hex_color.lstrip('#')
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def ease(x: float) -> float:
    x = clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def ease_out(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_out_back(x: float) -> float:
    x = clamp01(x)
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def lerp(a, b, t: float):
    return a + (b - a) * t


# ---------- caches ----------
_bg_cache: dict = {}


def background(top, bottom):
    key = (top, bottom)
    if key in _bg_cache:
        return _bg_cache[key].copy()
    t = np.array(top, dtype=np.float32)
    b = np.array(bottom, dtype=np.float32)
    ratio = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    rgb = t[None, None, :] * (1.0 - ratio) + b[None, None, :] * ratio
    grad = np.empty((H, W, 4), dtype=np.uint8)
    grad[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    grad[:, :, 3] = 255
    img = Image.fromarray(grad, 'RGBA')
    _bg_cache[key] = img
    return img.copy()


def grid_layer(color, spacing=96):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(-H, W + H, spacing):
        d.line((x, 0, x + H, H), fill=color, width=1)
    return np.asarray(layer)


GRID_MINT = grid_layer((184, 230, 221, 22))
GRID_INK = grid_layer((23, 44, 63, 12))


def add_grid(canvas, arr, dx, dy):
    rolled = np.roll(np.roll(arr, int(dy), axis=0), int(dx), axis=1)
    canvas.alpha_composite(Image.fromarray(rolled))


_glow_cache: dict = {}


def glow_sprite(size, color, blur=70, alpha=90):
    key = (size, color, blur, alpha)
    if key not in _glow_cache:
        layer = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        m = size // 6
        d.ellipse((m, m, size - m, size - m), fill=rgba(color, alpha))
        _glow_cache[key] = layer.filter(ImageFilter.GaussianBlur(blur))
    return _glow_cache[key]


def glow(canvas, cx, cy, size, color, blur=70, alpha=90):
    s = glow_sprite(size, color, blur, alpha)
    canvas.alpha_composite(s, (int(cx - size / 2), int(cy - size / 2)))


_compass_cache: dict = {}


def compass_sprite(size: int, angle: float):
    key = (size, int(round(angle)))
    if key not in _compass_cache:
        if len(_compass_cache) > 400:
            _compass_cache.clear()
        src = COMPASS.resize((size, size), Image.Resampling.LANCZOS)
        _compass_cache[key] = src.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    return _compass_cache[key]


def draw_compass(canvas, center, size, angle=0.0, alpha=255):
    mark = compass_sprite(int(size), angle)
    if alpha != 255:
        mark = mark.copy()
        mark.putalpha(mark.getchannel('A').point(lambda v: v * alpha // 255))
    canvas.alpha_composite(mark, (round(center[0] - mark.width / 2), round(center[1] - mark.height / 2)))


# ---------- particles ----------
_rng = np.random.default_rng(7)
PARTICLES = []
for _ in range(90):
    PARTICLES.append((
        float(_rng.uniform(0, W)), float(_rng.uniform(0, H)), float(_rng.uniform(1.0, 3.2)),
        float(_rng.uniform(4, 15)), float(_rng.uniform(0, 6.28)), float(_rng.uniform(0.4, 1.0)),
    ))


def draw_particles(canvas, t, dark=True):
    d = ImageDraw.Draw(canvas)
    base = 130 if dark else 60
    col = (184, 230, 221) if dark else (17, 124, 120)
    for x0, y0, r, speed, ph, k in PARTICLES:
        x = x0 + math.sin(t * 0.7 + ph) * 14
        y = (y0 - t * speed) % H
        a = int(base * k * (0.55 + 0.45 * math.sin(t * 1.3 + ph * 2)))
        if a <= 4:
            continue
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))


# ---------- prepared images (cover-crop + rounded mask), cached ----------
_prep_cache: dict = {}


def prepare(img, pw, ph, radius=24, zoom=1.0, anchor=(0.5, 0.5), cache_key=''):
    key = (cache_key, pw, ph, radius, round(zoom, 2), round(anchor[0], 2), round(anchor[1], 2))
    if key in _prep_cache:
        return _prep_cache[key]
    if len(_prep_cache) > 28:
        _prep_cache.clear()
    src = img.copy()
    # Contain-fit: whole image stays visible inside the panel (no side slicing);
    # zoom > 1 crops gently, zoom < 1 letterboxes. Panels should be exact 16:9
    # for the 1600x900 captures so nothing is ever cut.
    scale = min(pw / src.width, ph / src.height) * zoom
    size = (max(1, round(src.width * scale)), max(1, round(src.height * scale)))
    src = src.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    if size[0] > pw or size[1] > ph:
        crop_w, crop_h = min(size[0], pw), min(size[1], ph)
        cx = round((size[0] - crop_w) * anchor[0]) if size[0] > crop_w else 0
        cy = round((size[1] - crop_h) * anchor[1]) if size[1] > crop_h else 0
        tile = src.crop((cx, cy, cx + crop_w, cy + crop_h))
        canvas.alpha_composite(tile, ((pw - crop_w) // 2, (ph - crop_h) // 2))
    else:
        canvas.alpha_composite(src, ((pw - size[0]) // 2, (ph - size[1]) // 2))
    src = canvas
    if radius:
        mask = Image.new('L', (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=radius, fill=255)
        src.putalpha(ImageChops.multiply(src.getchannel('A'), mask))
    _prep_cache[key] = src
    return src


# ---------- 3D tilt card ----------
_sweep_cache: dict = {}


def _find_coeffs(pa, pb):
    matrix = []
    for p1, p2 in zip(pa, pb):
        matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A = np.matrix(matrix, dtype=float)
    B = np.array(pa, dtype=float).reshape(8)
    return np.array(np.linalg.solve(A, B)).reshape(8)


def _sweep_field(w, h):
    if (w, h) not in _sweep_cache:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _sweep_cache[(w, h)] = (xx * 0.72 + yy * 0.7) / (w * 0.72 + h * 0.7)
    return _sweep_cache[(w, h)]


def tilt_paste(canvas, prepared, cx, cy, tilt_x=0.0, tilt_y=0.0, angle2d=0.0, alpha=255,
               sweep=0.0, border=None, shadow_alpha=0.42, shadow_dy=30):
    """Perspective-warp `prepared` (already sized px) around center (cx,cy).
    tilt_x: yaw deg (right edge away when positive). tilt_y: pitch deg (top away when positive).
    Returns dict with canvas-space quad + coeffs for point mapping."""
    pw, ph = prepared.size
    if pw < 4 or ph < 4:
        return {'quad': [(cx, cy)] * 4, 'coeffs': [1, 0, 0, 0, 1, 0, 0, 0], 'origin': (int(cx), int(cy)), 'size': (pw, ph)}
    hw, hh = pw / 2.0, ph / 2.0
    sx = math.sin(math.radians(tilt_x))
    sy = math.sin(math.radians(tilt_y))
    TL = (-hw * (1 - 0.32 * sy) - hw * 0.05 * sx, -hh * (1 - 0.20 * sy) - hh * 0.26 * sx)
    TR = (hw * (1 - 0.32 * sy) - hw * 0.17 * sx, -hh * (1 - 0.20 * sy) + hh * 0.26 * sx)
    BR = (hw * (1 + 0.08 * sy) - hw * 0.17 * sx, hh * (1 - 0.04 * sy) - hh * 0.26 * sx)
    BL = (-hw * (1 + 0.08 * sy) - hw * 0.05 * sx, hh * (1 - 0.04 * sy) + hh * 0.26 * sx)
    quad = [TL, TR, BR, BL]
    if angle2d:
        ca, sa = math.cos(math.radians(angle2d)), math.sin(math.radians(angle2d))
        quad = [(x * ca - y * sa, x * sa + y * ca) for x, y in quad]
    out_w = int(pw * 1.45) + 8
    out_h = int(ph * 1.6) + 8
    ox, oy = out_w / 2.0, out_h / 2.0
    dst = [(x + ox, y + oy) for x, y in quad]
    src_corners = [(0, 0), (pw, 0), (pw, ph), (0, ph)]
    coeffs = _find_coeffs(src_corners, dst)
    out = prepared.transform((out_w, out_h), Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BILINEAR)
    if sweep > 0:
        arr = np.asarray(out).astype(np.float32)
        field = _sweep_field(out_w, out_h)
        band = (np.clip(1.0 - np.abs(field - sweep) / 0.16, 0, 1) * (arr[:, :, 3] / 255.0) * 46.0)[:, :, None]
        arr[:, :, :3] += band
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    if alpha != 255:
        out.putalpha(out.getchannel('A').point(lambda v: v * alpha // 255))
    px, py = int(round(cx - ox)), int(round(cy - oy))
    if shadow_alpha > 0 and alpha > 0:
        sa = out.getchannel('A').resize((out_w // 2, out_h // 2), Image.Resampling.BILINEAR)
        sa = sa.filter(ImageFilter.GaussianBlur(10)).resize((out_w, out_h), Image.Resampling.BILINEAR)
        sa = sa.point(lambda v: int(v * shadow_alpha * alpha / 255))
        shadow = Image.new('RGBA', (out_w, out_h), (10, 38, 48, 255))
        shadow.putalpha(sa)
        canvas.alpha_composite(shadow, (px + 12, py + int(shadow_dy)))
    canvas.alpha_composite(out, (px, py))
    quad_canvas = [(x + px, y + py) for x, y in dst]
    if border:
        ImageDraw.Draw(canvas).line(quad_canvas + [quad_canvas[0]], fill=border, width=2)
    return {'quad': quad_canvas, 'coeffs': coeffs, 'origin': (px, py), 'size': (pw, ph)}


def _solve_homography(src_pts, dst_pts):
    rows, rhs = [], []
    for (x, y), (X, Y) in zip(src_pts, dst_pts):
        rows.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        rhs.append(X)
        rows.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
        rhs.append(Y)
    return np.linalg.solve(np.array(rows, dtype=float), np.array(rhs, dtype=float))


def map_point(tilt_result, u, v):
    """Map normalized source point (u,v) to canvas coords via the card quad homography."""
    pw, ph = tilt_result['size']
    src = [(0, 0), (pw, 0), (pw, ph), (0, ph)]
    h = _solve_homography(src, tilt_result['quad'])
    x, y = u * pw, v * ph
    w = h[6] * x + h[7] * y + 1.0
    return (float((h[0] * x + h[1] * y + h[2]) / w), float((h[3] * x + h[4] * y + h[5]) / w))


def quad_lerp_point(quad, u, v):
    TL, TR, BR, BL = quad
    top = (TL[0] + (TR[0] - TL[0]) * u, TL[1] + (TR[1] - TL[1]) * u)
    bot = (BL[0] + (BR[0] - BL[0]) * u, BL[1] + (BR[1] - BL[1]) * u)
    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)


# ---------- text helpers ----------
def text_w(draw, value, size):
    return draw.textlength(value, font=font(size))


def faded_text(canvas, xy, value, size, color, alpha, anchor=None):
    if alpha <= 0:
        return
    # Draw on a small tile instead of a full 1920x1080 layer (big per-frame speedup).
    tmp = Image.new('RGBA', (4, 4), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox(xy, value, font=font(size), anchor=anchor)
    pad = 6
    x0, y0 = int(bbox[0] - pad), int(bbox[1] - pad)
    x1, y1 = int(bbox[2] + pad), int(bbox[3] + pad)
    tile = Image.new('RGBA', (max(1, x1 - x0), max(1, y1 - y0)), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((xy[0] - x0, xy[1] - y0), value, font=font(size), fill=rgba(color, int(alpha)), anchor=anchor)
    canvas.alpha_composite(tile, (int(x0), int(y0)))


def kinetic_center(canvas, cx, y, value, size, color, t, start, word_gap=0.09, dur=0.4, rise=24, ls=0):
    """Word-by-word staggered fade/rise, centered at (cx, y). Returns total width."""
    if ls:  # letter-spaced: draw char by char
        widths = [text_w(ImageDraw.Draw(canvas), ch, size) for ch in value]
        total = sum(widths) + ls * (len(value) - 1)
        x = cx - total / 2
        for i, ch in enumerate(value):
            p = ease_out((t - start - i * 0.022) / 0.35)
            if p > 0:
                faded_text(canvas, (x, y + (1 - p) * rise * 0.4), ch, size, color, 255 * p, anchor='lm')
            x += widths[i] + ls
        return total
    draw = ImageDraw.Draw(canvas)
    words = value.split(' ')
    space_w = text_w(draw, ' ', size)
    widths = [text_w(draw, wd, size) for wd in words]
    total = sum(widths) + space_w * (len(words) - 1)
    x = cx - total / 2
    for i, wd in enumerate(words):
        p_in = ease_out((t - start - i * word_gap) / dur)
        if p_in > 0:
            yo = (1 - p_in) * rise
            faded_text(canvas, (x, y + yo), wd, size, color, 255 * p_in, anchor='lm')
        x += widths[i] + space_w
    return total


def kinetic_left(canvas, x, y, value, size, color, t, start, word_gap=0.09, dur=0.4, rise=24):
    draw = ImageDraw.Draw(canvas)
    words = value.split(' ')
    space_w = text_w(draw, ' ', size)
    cx = x
    for i, wd in enumerate(words):
        p_in = ease_out((t - start - i * word_gap) / dur)
        if p_in > 0:
            faded_text(canvas, (cx, y + (1 - p_in) * rise), wd, size, color, 255 * p_in, anchor='lm')
        cx += text_w(draw, wd, size) + space_w
    return cx - space_w - x


def tag(draw, x, y, value, fill, text_fill, border=None, pad_x=16, pad_y=8, size=18):
    f = font(size)
    box = draw.textbbox((0, 0), value, font=f)
    width = box[2] - box[0] + pad_x * 2
    height = box[3] - box[1] + pad_y * 2
    draw.rounded_rectangle((x, y, x + width, y + height), radius=height // 2, fill=fill, outline=border, width=2 if border else 1)
    draw.text((x + width / 2, y + height / 2 - 1), value, font=f, fill=text_fill, anchor='mm')
    return width, height


def ring(canvas, center, r, color, alpha, width=3):
    if alpha <= 0 or r <= 0:
        return
    d = ImageDraw.Draw(canvas)
    d.ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r), outline=rgba(color, int(alpha)), width=width)


def cinematic_overlay(canvas, t, scene_number):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line((86, 72, W - 86, 72), fill=(184, 230, 221, 70), width=1)
    d.line((86, H - 68, W - 86, H - 68), fill=(184, 230, 221, 55), width=1)
    d.text((90, 42), f'AI COMPASS  /  {scene_number:02d}', font=font(14), fill=(184, 230, 221, 185))
    d.text((W - 90, 42), f'00:{min(59, int(t)):02d}', font=font(14), fill=(184, 230, 221, 150), anchor='ra')
    progress = clamp01(t / DURATION)
    d.rounded_rectangle((90, H - 51, W - 90, H - 45), radius=3, fill=(184, 230, 221, 35))
    d.rounded_rectangle((90, H - 51, 90 + (W - 180) * progress, H - 51 + 6), radius=3, fill=(67, 185, 163, 200))
    canvas.alpha_composite(layer)


# ---------- global grading: vignette + grain ----------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_dist = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = Image.fromarray((np.clip((_dist - 0.72) / 0.85, 0, 1) * 78).astype(np.uint8), 'L')
VIG_LAYER = Image.new('RGBA', (W, H), (0, 0, 0, 255))
VIG_LAYER.putalpha(VIG)
_rng_grain = np.random.default_rng(42)
GRAINS = [_rng_grain.integers(-9, 10, size=(H, W, 1), dtype=np.int16) for _ in range(6)]


def grade(canvas, frame_idx):
    canvas.alpha_composite(VIG_LAYER)
    arr = np.asarray(canvas).astype(np.int16)
    arr = np.clip(arr + GRAINS[(frame_idx // 2) % 6], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')


def dip_and_needle(canvas, t):
    for B in (6, 13, 20, 33, 42, 50, 56):
        if abs(t - B) < 0.3:
            p = (t - (B - 0.3)) / 0.6
            s = math.sin(p * math.pi)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.rectangle((0, 0, W, H), fill=(6, 26, 34, int(105 * s)))
            ang = math.radians(lerp(-62, 62, p))
            dx, dy = math.sin(ang) * 820, -math.cos(ang) * 820
            cx, cy = W / 2, H / 2
            d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(127, 224, 203, int(120 * s)), width=22)
            d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(220, 255, 248, int(190 * s)), width=4)
            canvas.alpha_composite(layer)
            break


# ---------- scenes ----------
def draw_noise_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, GRID_MINT, int(t * 26) % 96, int(t * 14) % 96)
    draw_particles(canvas, t, dark=True)
    glow(canvas, W / 2, 460, 620, COLORS['teal'], blur=90, alpha=int(55 + 18 * math.sin(t * 2.0)))
    cards = [
        ('AI POWERED', 115, 180, 310, 112, COLORS['teal']),
        ('ILLUSTRATIVE PRICE', 1370, 130, 410, 112, COLORS['amber']),
        ('ILLUSTRATIVE TRIAL', 1280, 770, 440, 112, COLORS['red']),
        ('ILLUSTRATIVE PERMISSIONS', 120, 790, 500, 112, '#7F9DB1'),
        ('NEW MODEL', 760, 90, 330, 92, '#335A71'),
    ]
    for index, (label, x, y, width, height, color) in enumerate(cards):
        pop = ease_out_back((t - index * 0.16) / 0.55)
        if pop <= 0:
            continue
        drift = math.sin(t * 1.4 + index * 1.3) * 18
        angle = math.sin(t * 0.8 + index) * 2.5
        cw, ch = max(8, int(width * pop)), max(8, int(height * pop))
        card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=22, fill=rgba(color, 210), outline=(184, 230, 221, 90), width=2)
        cd.ellipse((22, 22, 44, 44), fill=(184, 230, 221, 220))
        cd.text((60, ch / 2), label, font=font(20), fill=(248, 255, 253, 245), anchor='lm')
        card = card.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(card, (round(x + drift + (width - cw) / 2), round(y + math.cos(t + index) * 14 + (height - ch) / 2)))
    kinetic_center(canvas, W / 2, 410, 'AI is everywhere.', 78, COLORS['white'], t, 0.35, rise=34)
    kinetic_center(canvas, W / 2, 500, 'The signal is harder to find.', 38, COLORS['mint'], t, 0.85, rise=22)
    p = ease_out((t - 1.5) / 0.8)
    if p > 0:
        faded_text(canvas, (W / 2, 690), 'HYPE  ·  PRICE  ·  PERMISSIONS  ·  PRIVACY', 17, COLORS['mint'], 150 * p, anchor='mm')


def draw_problem_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, GRID_INK, int(t * 18) % 96, int(t * 10) % 96)
    draw_particles(canvas, t, dark=False)
    kinetic_center(canvas, W / 2, 150, 'Before you trust an AI tool…', 28, COLORS['slate'], t, 0.1, rise=16)
    questions = [
        ('Is it legitimate?', 300, 335, COLORS['navy']),
        ('What am I paying for?', 960, 300, COLORS['teal']),
        ('Where does my data go?', 580, 700, COLORS['amber']),
    ]
    centers = []
    for index, (label, x, y, color) in enumerate(questions):
        pop = ease_out_back((t - 0.3 - index * 0.7) / 0.6)
        if pop <= 0:
            centers.append((x, y + 62))
            continue
        pulse = 1 + 0.04 * math.sin(t * 2.0 + index)
        width = int(430 * pulse * pop)
        height = int(124 * pop)
        # clamp center so the whole card stays on-frame at every pop/pulse value
        cx_card = max(width // 2 + 24, min(W - width // 2 - 24, x))
        xx = cx_card - width // 2
        yy = y + round(math.sin(t * 1.2 + index) * 12)
        draw.rounded_rectangle((xx, yy, xx + width, yy + height), radius=24, fill=(255, 255, 255, 242), outline=rgba(color, 120), width=2)
        if width > 380:
            draw.ellipse((xx + 26, yy + int(height * 0.30), xx + 70, yy + int(height * 0.30) + 44), fill=rgba(color, 42))
            draw.ellipse((xx + 42, yy + int(height * 0.30) + 16, xx + 54, yy + int(height * 0.30) + 28), fill=rgba(color, 190))
            draw.text((xx + 94, yy + height / 2), label, font=font(25), fill=rgba(COLORS['ink'], 245), anchor='lm')
        ring_t = ((t - 0.3 - index * 0.7) % 1.8) / 1.8
        if 0 <= ring_t < 1:
            ring(canvas, (cx_card, yy + height / 2), min(40 + ring_t * 120, cx_card - 30, W - cx_card - 30), color, 110 * (1 - ring_t), width=2)
        centers.append((cx_card, yy + height / 2))
    # draw-on connector lines from compass (960,300)
    src = (W // 2, 300)
    for i, c in enumerate(centers):
        p = ease_out((t - (0.9 + i * 0.7)) / 0.8)
        if p > 0:
            ex = src[0] + (c[0] - src[0]) * p
            ey = src[1] + (c[1] - src[1]) * p
            draw.line((src[0], src[1], ex, ey), fill=(52, 133, 132, 150), width=2)
    draw_compass(canvas, (W // 2, 300), 112, angle=-24 * math.exp(-t * 0.7) * math.cos(t * 2.0))
    kinetic_center(canvas, W / 2, 950, 'You need a first-pass answer you can explain.', 32, COLORS['navy'], t, 3.4, rise=18)


def draw_reveal_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, GRID_MINT, int(t * 40) % 96, int(t * 22) % 96)
    draw_particles(canvas, t, dark=True)
    p = ease_out_back(t / 3.5)
    glow(canvas, W / 2 - 270, 450, 700, COLORS['teal'], blur=100, alpha=int(70 + 22 * math.sin(t * 1.8)))
    size = int((320 + 80 * clamp01(p)) * max(0.05, p))
    ang = -28 * math.exp(-t * 0.75) * math.cos(t * 2.3) - 6 * t * 0.4
    draw_compass(canvas, (W / 2 - 270, 450), size, angle=ang)
    hero_in = ease_out((t - 0.7) / 1.4)
    if hero_in > 0:
        prep = prepare(HERO, 650, 394, radius=24, zoom=1.04, anchor=(0.5, 0.45), cache_key='hero')
        tilt_paste(canvas, prep, lerp(1280, 1470, hero_in), 387,
                   tilt_x=lerp(16, 5, hero_in), tilt_y=lerp(8, 3, hero_in),
                   angle2d=lerp(2.0, 0.0, hero_in), alpha=int(255 * hero_in),
                   sweep=clamp01((t - 1.2) / 1.6) * 0.9 + 0.05 if t < 2.8 else 0.0,
                   border=(212, 233, 230, 210))
    bar_p = ease_out((t - 1.1) / 1.2)
    if bar_p > 0:
        faded_text(canvas, (W / 2, 782), 'AI COMPASS', 46, COLORS['mint'], 255 * bar_p, anchor='mm')
        faded_text(canvas, (W / 2, 850), 'Evidence before hype.', 26, COLORS['white'], 230 * bar_p, anchor='mm')
        draw.rounded_rectangle((W / 2 - 570, 730, W / 2 + 570, 892), radius=28, outline=(184, 230, 221, int(80 * bar_p)), width=2)
    if t > 2.0:
        kinetic_center(canvas, W / 2, 150, 'A clearer way to check AI tools.', 42, COLORS['ink'], t, 2.0, rise=16)
        kinetic_center(canvas, W / 2, 210, 'Name the tool.  See the evidence.  Understand the risk.', 21, COLORS['slate'], t, 2.35, rise=12)


def draw_demo_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, GRID_INK, int(t * 14) % 96, int(t * 8) % 96)
    draw_particles(canvas, t, dark=False)
    progress = clamp01((t - 0.7) / 3.2)
    is_verdict = progress > 0.66
    swap_p = ease_out((t - 2.81) / 0.55) if is_verdict else 0.0
    panel_w = int(lerp(1248, 1333, swap_p))  # exact 16:9 in both states: nothing cropped
    panel_h = int(lerp(702, 750, swap_p))
    cx = lerp(W / 2, 960, swap_p)
    cy = lerp(495, 505, swap_p)
    typed_p = ease((progress - 0.1) / 0.24)
    zoom = 1.0
    if is_verdict:
        prep = prepare(CAP['VERDICT'], panel_w, panel_h, radius=24, zoom=zoom, anchor=(0.5, 0.5), cache_key='verdict')
    else:
        prep = prepare(CAP['HOME'], panel_w, panel_h, radius=24, zoom=zoom, anchor=(0.5, 0.5), cache_key='home')
        if typed_p > 0:
            prep_t = prepare(CAP['TYPED'], panel_w, panel_h, radius=24, zoom=zoom, anchor=(0.5, 0.5), cache_key='typed')
            prep_t = prep_t.copy()
            prep_t.putalpha(prep_t.getchannel('A').point(lambda v: int(v * typed_p)))
            prep = Image.alpha_composite(prep, prep_t)
    tilt_x = lerp(7.0, 1.5, ease_out(t / 4.5)) * (1 - swap_p * 0.5)
    tilt_y = lerp(4.0, 1.0, ease_out(t / 4.5))
    sweep = clamp01((t - 1.0) / 1.6) * 0.95 if t < 2.7 else 0.0
    res = tilt_paste(canvas, prep, cx, cy, tilt_x=tilt_x, tilt_y=tilt_y,
                     sweep=sweep, border=(211, 229, 230, 255))
    # scan sweep line across the card while typing settles
    if 1.0 < t < 2.7:
        sp = ease_out((t - 1.0) / 1.7)
        v = lerp(0.06, 0.78, sp)
        L = quad_lerp_point(res['quad'], 0.02, v)
        R = quad_lerp_point(res['quad'], 0.98, v)
        sa = int(120 * math.sin(math.pi * clamp01((t - 1.0) / 1.7)))
        if sa > 4:
            draw.line((L, R), fill=(67, 185, 163, 36), width=26)
            draw.line((L, R), fill=(127, 224, 203, sa), width=3)
    # animated cursor -> Check button, click ripple
    if not is_verdict and t > 0.8:
        target = map_point(res, CHECK_BTN[0], CHECK_BTN[1])
        start_pt = map_point(res, 0.30, 0.62)
        mp = ease_out((t - 0.9) / 1.4)
        cur = (lerp(start_pt[0], target[0], mp) + math.sin(t * 6) * 3 * (1 - mp),
               lerp(start_pt[1], target[1], mp) + math.cos(t * 5) * 3 * (1 - mp))
        cur_a = int(255 * clamp01((t - 0.8) / 0.3) * (0.35 if t > 2.7 else 1.0))
        if cur_a > 4:
            draw.ellipse((cur[0] - 17, cur[1] - 17, cur[0] + 17, cur[1] + 17), outline=(17, 124, 120, cur_a), width=3)
            draw.ellipse((cur[0] - 4, cur[1] - 4, cur[0] + 4, cur[1] + 4), fill=(17, 124, 120, cur_a))
            ring(canvas, cur, 17 + 3 * math.sin(t * 7), COLORS['teal'], cur_a * 0.5, width=2)
        if t > 2.45:
            rp = clamp01((t - 2.45) / 0.95)
            ring(canvas, target, 12 + rp * 78, COLORS['teal'], 220 * (1 - rp), width=3)
            ring(canvas, target, 8 + rp * 46, COLORS['mint'], 180 * (1 - rp), width=2)
    # flash on verdict swap
    if is_verdict and swap_p < 1:
        fa = int(70 * (1 - swap_p))
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rectangle((0, 0, W, H), fill=(220, 255, 248, fa))
        canvas.alpha_composite(layer)
    if not is_verdict:
        tag(draw, 190, 98, '1  ·  INPUT', rgba(COLORS['navy'], 235), rgba(COLORS['mint'], 255), size=17)
        kinetic_left(canvas, 190, 910, 'Type one name. Start with the evidence.', 27, COLORS['ink'], t, 0.4, rise=14)
    else:
        tag(draw, 190, 98, '2  ·  VERDICT', rgba(COLORS['teal'], 235), rgba(COLORS['white'], 255), size=17)
        kinetic_left(canvas, 190, 910, 'A dated match. A qualified result. No invented certainty.', 27, COLORS['ink'], t, 2.9, rise=14)
    tag(draw, W - 470, 98, 'RECORDED PRODUCT FLOW', rgba(COLORS['teal'], 235), rgba(COLORS['white'], 255), size=17)


def draw_evidence_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, GRID_MINT, int(t * 20) % 96, int(t * 12) % 96)
    draw_particles(canvas, t, dark=True)
    progress = ease(clamp01(t / 9.0))
    prep = prepare(CAP['VERDICT'], 960, 540, radius=26, zoom=1.0,
                   anchor=(0.5, 0.5), cache_key='ev')
    tilt_paste(canvas, prep, 560, 502, tilt_x=lerp(5, 2, progress), tilt_y=lerp(3, 1, progress),
               border=(221, 231, 236, 255))
    panel_in = ease_out_back(t / 1.2)
    if panel_in > 0:
        px = int(lerp(1960, 1160, panel_in))
        draw.rounded_rectangle((px, 144, px + 640, 820), radius=28, fill=(255, 255, 255, 242), outline=(216, 233, 230, 255), width=2)
        draw.text((px + 60, 205), 'THE EVIDENCE TRAIL', font=font(18), fill=rgba(COLORS['slate'], 255))
        draw.text((px + 60, 252), 'Every signal stays visible.', font=font(30), fill=rgba(COLORS['ink'], 255))
        steps = [('01', 'Input', 'name + context'), ('02', 'Retrieve', 'trust DB + sources'), ('03', 'Review', 'heuristics + caveats'), ('04', 'Explain', 'plain + technical')]
        for index, (number, title_value, sub) in enumerate(steps):
            y = 345 + index * 112
            act = clamp01((t - 0.5 - index * 1.1) / 1.0)
            pop = ease_out_back(clamp01((t - 0.5 - index * 1.1) / 0.7))
            if pop <= 0:
                continue
            r = int(27 * max(0.2, pop))
            color = COLORS['teal'] if act > 0 else '#B7C8CE'
            draw.ellipse((px + 62 - r, y + 9 - r, px + 62 + r, y + 9 + r), fill=rgba(color, int(230 * act + 70)))
            draw.text((px + 62, y + 9), number, font=font(15), fill=rgba(COLORS['white'], 255), anchor='mm')
            a_txt = int(255 * clamp01(act + 0.25))
            draw.text((px + 150, y), title_value, font=font(24), fill=rgba(COLORS['ink'], a_txt), anchor='lm')
            draw.text((px + 150, y + 34), sub, font=font(17), fill=rgba(COLORS['slate'], int(230 * a_txt / 255)), anchor='lm')
            if index < 3:
                draw.line((px + 89, y + 45, px + 89, y + 96), fill=rgba(COLORS['mint'], 220), width=3)
        # connector + travelling pulse dot
        if t > 1.2:
            draw.line((1050, 470, 1160, 470), fill=rgba(COLORS['teal'], 210), width=5)
            draw.polygon([(1155, 458), (1175, 470), (1155, 482)], fill=rgba(COLORS['teal'], 230))
            dp = ((t - 1.2) % 1.5) / 1.5
            dx = 1050 + 106 * dp
            draw.ellipse((dx - 7, 463, dx + 7, 477), fill=rgba(COLORS['line'], int(240 * (1 - dp * 0.4))))


def draw_features_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((248, 255, 253), (229, 245, 242)).copy())
    add_grid(canvas, GRID_INK, int(t * 16) % 96, int(t * 9) % 96)
    draw_particles(canvas, t, dark=False)
    cards = [
        (CAP['COMPARE'], 'SIDE-BY-SIDE LOOKUP', ('Compare tools', 'without one magic score.')),
        (PRIVACY, 'PRIVACY SIGNALS', ('Ask what happens', 'to your data.')),
        (SIGNALS, 'MULTI-SIGNAL REVIEW', ('One question.', 'Several lenses.')),
        (LAYERS, 'HOW TO READ A VERDICT', ('Assessment is', 'layered, not magical.')),
    ]
    names = ['cmp', 'priv', 'sig', 'lay']
    phase = int(t // 2.0) % 4
    local = t % 2.0
    img, kicker, title_lines = cards[phase]
    prep = prepare(img, 1040, 620, radius=28, zoom=1.02 + 0.03 * math.sin(t * 2), anchor=(0.5, 0.42), cache_key=names[phase])
    tilt_paste(canvas, prep, 620 + 22 * math.sin(t * 1.4), 476,
               tilt_x=6 * math.sin(t * 1.4 + 0.6), tilt_y=3 * math.cos(t * 1.1),
               border=(204, 226, 224, 255))
    # (next-card peek removed in v4: it overlapped the dark panel text)
    draw.rounded_rectangle((1200, 166, 1810, 786), radius=28, fill=(23, 79, 97, 245), outline=(184, 230, 221, 105), width=2)
    tag(draw, 1260, 236, f'0{phase + 1}  /  04', rgba(COLORS['mint'], 220), rgba(COLORS['navy'], 255), size=16)
    kinetic_left(canvas, 1260, 360, kicker, 16, COLORS['mint'], t, phase * 2.0 + 0.1, rise=10)
    kinetic_left(canvas, 1260, 404, title_lines[0], 34, COLORS['white'], t, phase * 2.0 + 0.2, rise=16)
    kinetic_left(canvas, 1260, 452, title_lines[1], 34, COLORS['white'], t, phase * 2.0 + 0.45, rise=16)
    for j, line in enumerate(('Real product surface.', 'Clear evidence frame.')):
        kinetic_left(canvas, 1260, 550 + j * 42, line, 21, COLORS['mint'], t, phase * 2.0 + 0.7 + j * 0.25, rise=10)
    for index in range(4):
        active = index == phase
        r = 7 if active else 5
        draw.ellipse((1260 + index * 34 - r + 7, 700 - r + 7, 1260 + index * 34 + r + 7, 700 + r + 7),
                     fill=rgba(COLORS['line'] if active else COLORS['mint'], 220 if active else 70))
    draw_compass(canvas, (1690, 670), 120, angle=-12 + t * 32, alpha=220)
    glow(canvas, 1690, 670, 260, COLORS['teal'], blur=60, alpha=int(40 + 16 * math.sin(t * 2.4)))
    tag(draw, 120, 80, 'THE PRODUCT IN USE', rgba(COLORS['navy'], 240), rgba(COLORS['mint'], 255), size=17)
    kinetic_left(canvas, 120, 900, 'Plain language. Technical detail. Unknowns stay visible.', 25, COLORS['slate'], t, 0.2, rise=12)


def draw_impact_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((23, 79, 97), (11, 35, 48)).copy())
    add_grid(canvas, GRID_MINT, int(t * 24) % 96, int(t * 13) % 96)
    draw_particles(canvas, t, dark=True)
    glow(canvas, 1540, 520, 640, COLORS['teal'], blur=100, alpha=int(60 + 20 * math.sin(t * 1.6)))
    words = [('Before you pay.', COLORS['mint']), ('Before you trust.', COLORS['white']), ('Before hype decides.', '#7FE0CB')]
    for index, (value, color) in enumerate(words):
        start = index * 1.35
        p = ease_out_back((t - start) / 0.9)
        if p <= 0:
            continue
        y = 260 + index * 170
        kinetic_left(canvas, 220, y, value, 74, color, t, start, word_gap=0.16, rise=40)
        up = ease_out((t - start - 0.7) / 0.7)
        if up > 0:
            ex = 220 + int((780 + index * 120) * up)
            draw.line((220, y + 94, ex, y + 94), fill=rgba(COLORS['line'], int(160 * up)), width=3)
    draw_compass(canvas, (1540, 520), 300, angle=-25 + t * 5, alpha=225)
    ring_t = (t % 1.8) / 1.8
    ring(canvas, (1540, 520), 170 + ring_t * 130, COLORS['line'], 120 * (1 - ring_t), width=2)
    kinetic_left(canvas, 220, 850, 'Evidence first. Unknowns stay visible.', 30, COLORS['mint'], t, 4.2, rise=14)


def draw_twist_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((248, 255, 253), (224, 243, 239)).copy())
    add_grid(canvas, GRID_INK, int(t * 18) % 96, int(t * 10) % 96)
    draw_particles(canvas, t, dark=False)
    if t < 2.0:
        kinetic_center(canvas, W / 2, 355, 'INSUFFICIENT EVIDENCE', 72, COLORS['ink'], t, 0.05, word_gap=0.14, rise=26)
        kinetic_center(canvas, W / 2, 470, 'No invented scores.', 35, COLORS['teal'], t, 0.65, rise=18)
        kinetic_center(canvas, W / 2, 610, 'Sometimes the honest answer is “look closer.”', 24, COLORS['slate'], t, 1.0, rise=14)
        ang = -320 * math.exp(-t * 1.15) * math.cos(t * 3.1)
        draw_compass(canvas, (W / 2, 810), 120, angle=ang, alpha=int(255 * ease_out(t / 1.0)))
    else:
        p = ease_out_back((t - 2.0) / 1.1)
        lp = ease_out((t - 2.0) / 1.6)
        if p > 0.02:
            lw = max(24, int(620 * min(1.15, p)))
            lh = max(12, int(131 * min(1.15, p)))
            prep = prepare(LOGO, lw, max(20, lh), radius=0, zoom=1.0, anchor=(0.5, 0.5), cache_key='logo')
            res = tilt_paste(canvas, prep, W / 2, 325, tilt_x=lerp(10, 0, lp), tilt_y=lerp(6, 0, lp),
                             shadow_alpha=0.15, shadow_dy=14)
            # (outro rings removed in v4: they crossed the logo text)
        kinetic_center(canvas, W / 2, 510, 'Evidence before hype.', 36, COLORS['navy'], t, 2.3, rise=16)
        kinetic_center(canvas, W / 2, 620, 'AI COMPASS', 18, COLORS['slate'], t, 2.6, rise=10, ls=6)  # near-invisible in v3 stills; word-gap 0.09 => full alpha by t=3.4
        if t > 2.8:
            lp2 = ease_out((t - 2.8) / 0.9)
            ex = 640 + int(640 * lp2)
            draw.line((640, 700, ex, 700), fill=rgba(COLORS['line'], int(170 * lp2)), width=3)
        kinetic_center(canvas, W / 2, 770, 'Name the tool. See the evidence. Understand the risk.', 22, COLORS['slate'], t, 3.0, rise=12)


def frame_at(index: int) -> Image.Image:
    t = index / FPS
    if index == 0:
        canvas = background((248, 255, 253), (229, 245, 242))
        prep = prepare(LOGO, 620, 131, radius=0, zoom=1.0, anchor=(0.5, 0.5), cache_key='logo')
        canvas.alpha_composite(prep, (W // 2 - 310, 370))
        ImageDraw.Draw(canvas).text((W // 2, 610), 'Evidence before hype.', font=font(30), fill=rgba(COLORS['navy'], 230), anchor='mm')
        return canvas
    if t < 6:
        canvas = background((11, 35, 48), (23, 79, 97))
        draw_noise_scene(canvas, t)
    elif t < 13:
        canvas = background((248, 255, 253), (229, 245, 242))
        draw_problem_scene(canvas, t - 6)
    elif t < 20:
        canvas = background((248, 255, 253), (229, 245, 242))
        draw_reveal_scene(canvas, t - 13)
    elif t < 33:
        canvas = background((248, 255, 253), (229, 245, 242))
        draw_demo_scene(canvas, t - 20)
    elif t < 42:
        canvas = background((248, 255, 253), (229, 245, 242))
        draw_evidence_scene(canvas, t - 33)
    elif t < 50:
        canvas = background((248, 255, 253), (229, 245, 242))
        draw_features_scene(canvas, t - 42)
    elif t < 56:
        canvas = background((23, 79, 97), (11, 35, 48))
        draw_impact_scene(canvas, t - 50)
    else:
        canvas = background((248, 255, 253), (224, 243, 239))
        draw_twist_scene(canvas, t - 56)
    num = 1 if t < 6 else 2 if t < 13 else 3 if t < 20 else 4 if t < 33 else 5 if t < 42 else 6 if t < 50 else 7 if t < 56 else 8
    cinematic_overlay(canvas, t, num)
    dip_and_needle(canvas, t)
    return grade(canvas, index)


STILL_FRAMES = {
    0: 'poster.png', 75: 'v3-01-noise.png', 173: 'v3-02-transition.png',
    255: 'v3-03-problem.png', 360: 'v3-04-problem-late.png',
    480: 'v3-05-reveal.png', 630: 'v3-06-demo-early.png',
    675: 'v3-07-demo-cursor.png', 690: 'v3-08-demo-ripple.png',
    810: 'v3-09-demo-verdict.png', 1050: 'v3-10-evidence.png',
    1200: 'v3-11-evidence-late.png', 1290: 'v3-12-features.png',
    1410: 'v3-13-features-late.png', 1530: 'v3-14-impact.png',
    1620: 'v3-15-impact-late.png', 1710: 'v3-16-twist.png',
    1770: 'v3-17-outro.png',
}


def render_stills():
    t0 = time.time()
    for idx, name in STILL_FRAMES.items():
        img = frame_at(idx)
        img.save(STILLS / name, optimize=True)
        print(f'still {name} frame {idx} ({time.time() - t0:.1f}s)', flush=True)
    print('stills done', flush=True)


def mix_and_mux(ffmpeg, visual_path, final_path):
    music = WORK / 'soundtrack.wav'
    voice = WORK / 'voiceover.wav'
    audio_path = music
    if voice.exists() and music.exists():
        mixed = WORK / 'mixed-soundtrack.wav'
        fg = ('[0:a]volume=0.72,aresample=44100[music];'
              '[1:a]adelay=600|600,volume=2.0,highpass=f=90,aresample=44100,'
              'acompressor=threshold=-24dB:ratio=2.2:attack=8:release=120[voice];'
              '[music][voice]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=250:makeup=1[ducked];'
              '[ducked][voice]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,'
              'loudnorm=I=-16:TP=-1.5:LRA=11[out]')
        r = subprocess.run([ffmpeg, '-y', '-i', str(music), '-i', str(voice), '-filter_complex', fg,
                            '-map', '[out]', '-ar', '44100', '-ac', '2', str(mixed)], capture_output=True, text=True)
        if r.returncode == 0:
            audio_path = mixed
        else:
            print('WARNING mix failed, using music only:\n', r.stderr[-1500:], flush=True)
    mux = [ffmpeg, '-y', '-i', str(visual_path), '-i', str(audio_path), '-c:v', 'copy', '-c:a', 'aac',
           '-b:a', '192k', '-ar', '44100', '-t', str(DURATION), '-movflags', '+faststart', str(final_path)]
    r = subprocess.run(mux, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-3000:])
    v = subprocess.run([ffmpeg, '-v', 'error', '-i', str(final_path), '-f', 'null', '-'], capture_output=True, text=True)
    if v.returncode != 0:
        raise RuntimeError(f'invalid final: {v.stderr[-2000:]}')


def render_full():
    ffmpeg = find_ffmpeg()
    print(f'ffmpeg: {ffmpeg}', flush=True)
    visual_path = WORK / 'visual.mp4'
    cmd = [ffmpeg, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
           '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', str(visual_path)]
    log_path = WORK / 'visual-ffmpeg.log'
    t0 = time.time()
    total = FPS * DURATION
    with log_path.open('w', encoding='utf-8') as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
        try:
            for index in range(total):
                img = frame_at(index)
                if index in STILL_FRAMES:
                    img.save(STILLS / STILL_FRAMES[index], optimize=True)
                proc.stdin.write(np.asarray(img.convert('RGB'), dtype=np.uint8).tobytes())
                if index % 150 == 0:
                    print(f'frame {index}/{total} elapsed {time.time() - t0:.0f}s', flush=True)
            proc.stdin.close()
        except (BrokenPipeError, OSError) as exc:
            proc.stdin.close()
            proc.wait()
            raise RuntimeError(f'ffmpeg pipe broke: {exc}') from exc
        code = proc.wait()
    if code != 0:
        raise RuntimeError(log_path.read_text(encoding='utf-8', errors='replace')[-3000:])
    print(f'visual done in {time.time() - t0:.0f}s, muxing audio...', flush=True)
    final_path = OUT / 'brag.mp4'
    mix_and_mux(ffmpeg, visual_path, final_path)
    poster = Image.open(STILLS / 'poster.png').convert('RGB')
    poster.save(OUT / 'brag.jpg', quality=95, subsampling=0)
    print(f'RENDERED {final_path} in {time.time() - t0:.0f}s total', flush=True)


if __name__ == '__main__':
    if STILL_MODE:
        render_stills()
    else:
        render_full()
