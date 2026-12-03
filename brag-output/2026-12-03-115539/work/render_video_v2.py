from __future__ import annotations

import math
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

W, H, FPS, DURATION = 1920, 1080, 30, 60
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]).resolve()
WORK = OUT / 'work'
CAPTURES = WORK / 'captures'
STILLS = WORK / 'stills'
VOICE_PATH = WORK / 'voiceover.wav'
STILLS.mkdir(parents=True, exist_ok=True)

COLORS = {
    'navy': '#174F61',
    'deep': '#0B2330',
    'teal': '#117C78',
    'mint': '#B8E6DD',
    'line': '#43B9A3',
    'ink': '#172C3F',
    'slate': '#55717C',
    'paper': '#F8FCFC',
    'white': '#FFFFFF',
    'amber': '#E4B35C',
    'red': '#D35D64',
}

FONT_PATH = ROOT / 'frontend' / 'node_modules' / '@fontsource-variable' / 'geist' / 'files' / 'geist-latin-wght-normal.woff2'
ASSET_DIR = ROOT / 'frontend' / 'src' / 'assets'


def asset(name: str) -> Image.Image:
    return Image.open(ASSET_DIR / name).convert('RGBA')


HOME = Image.open(CAPTURES / 'home.png').convert('RGBA')
HOME_TYPED = Image.open(CAPTURES / 'home-typed.png').convert('RGBA')
VERDICT = Image.open(CAPTURES / 'verdict.png').convert('RGBA')
COMPARE = Image.open(CAPTURES / 'compare.png').convert('RGBA')
COMPASS = asset('compass-mark.png')
LOGO = asset('logo-lockup.png')
HERO = asset('hero-compass.png')
LINEAGE = asset('data-lineage.png')
PRIVACY = asset('privacy-shield.png')
SIGNALS = asset('signal-stack.png')
PIPELINE = asset('evidence-pipeline.png')
LAYERS = asset('verdict-layers.png')
COMPARE_ART = asset('model-compare.png')
SOCIAL = asset('social-card.png')
EMPTY = asset('empty-search.png')


@lru_cache(maxsize=128)
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size=size)


def rgba(hex_color: str, alpha: int = 255):
    value = hex_color.lstrip('#')
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def ease(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def ease_out(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return 1.0 - (1.0 - value) ** 3


def mix(a, b, amount: float):
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def background(top, bottom):
    top_rgb = np.array(top, dtype=np.float32)
    bottom_rgb = np.array(bottom, dtype=np.float32)
    gradient = np.empty((H, W, 4), dtype=np.uint8)
    ratio = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    rgb = top_rgb[None, None, :] * (1.0 - ratio) + bottom_rgb[None, None, :] * ratio
    gradient[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    gradient[:, :, 3] = 255
    return Image.fromarray(gradient, 'RGBA')


def add_grid(canvas: Image.Image, spacing=72, color=(184, 230, 221, 25), offset=0):
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(-H, W + H, spacing):
        draw.line((x + offset, 0, x + offset + H, H), fill=color, width=1)
    for y in range(-H, H * 2, spacing):
        draw.line((0, y + offset, W, y + offset + W), fill=color, width=1)
    canvas.alpha_composite(overlay)


def glow(canvas: Image.Image, box, color, blur=35, alpha=100):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse(box, fill=rgba(color, alpha))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def text(draw, xy, value, size, fill, anchor=None, spacing=4):
    draw.text(xy, value, font=font(size), fill=fill, anchor=anchor, spacing=spacing)


def center_text(draw, y, value, size, fill, x=W // 2):
    text(draw, (x, y), value, size, fill, anchor='mm')


def faded_text(canvas, xy, value, size, color, alpha, anchor=None):
    if alpha <= 0:
        return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, value, font=font(size), fill=rgba(color, alpha), anchor=anchor)
    canvas.alpha_composite(layer)


def faded_center(canvas, y, value, size, color, alpha, x=W // 2):
    faded_text(canvas, (x, y), value, size, color, alpha, anchor='mm')


def faded_line(canvas, points, color, alpha, width=1):
    if alpha <= 0:
        return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).line(points, fill=rgba(color, alpha), width=width)
    canvas.alpha_composite(layer)


def tag(draw, x, y, value, fill, text_fill, border=None, pad_x=16, pad_y=8, size=18):
    f = font(size)
    box = draw.textbbox((0, 0), value, font=f)
    width = box[2] - box[0] + pad_x * 2
    height = box[3] - box[1] + pad_y * 2
    draw.rounded_rectangle((x, y, x + width, y + height), radius=height // 2, fill=fill, outline=border, width=2 if border else 1)
    draw.text((x + width / 2, y + height / 2 - 1), value, font=f, fill=text_fill, anchor='mm')
    return width, height


def place_image(canvas, image, box, zoom=1.0, anchor=(0.5, 0.5), radius=0, border=None, shadow=True):
    x, y, width, height = [int(v) for v in box]
    source = image.copy()
    scale = max(width / source.width, height / source.height) * zoom
    size = (max(1, round(source.width * scale)), max(1, round(source.height * scale)))
    source = source.resize(size, Image.Resampling.LANCZOS)
    crop_x = max(0, min(source.width - width, round((source.width - width) * anchor[0])))
    crop_y = max(0, min(source.height - height, round((source.height - height) * anchor[1])))
    source = source.crop((crop_x, crop_y, crop_x + width, crop_y + height))
    mask = Image.new('L', (width, height), 255)
    if radius:
        mask = Image.new('L', (width, height), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=radius, fill=255)
    mask = ImageChops.multiply(source.getchannel('A'), mask)
    if shadow:
        shadow_layer = Image.new('RGBA', (width + 60, height + 60), (0, 0, 0, 0))
        shadow_shape = Image.new('RGBA', (width, height), (12, 41, 53, 70))
        shadow_mask = mask.filter(ImageFilter.GaussianBlur(20))
        shadow_layer.paste(shadow_shape, (30, 34), shadow_mask)
        canvas.alpha_composite(shadow_layer, (x - 30, y - 30))
    canvas.paste(source, (x, y), mask)
    if border:
        ImageDraw.Draw(canvas).rounded_rectangle((x, y, x + width - 1, y + height - 1), radius=radius, outline=border, width=2)


def draw_compass(canvas, center, size, angle=0.0, alpha=255):
    mark = COMPASS.resize((size, size), Image.Resampling.LANCZOS).rotate(angle, Image.Resampling.BICUBIC, expand=True)
    if alpha != 255:
        mark.putalpha(mark.getchannel('A').point(lambda value: value * alpha // 255))
    canvas.alpha_composite(mark, (round(center[0] - mark.width / 2), round(center[1] - mark.height / 2)))


def cinematic_overlay(canvas, t, scene_number):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.line((86, 72, W - 86, 72), fill=(184, 230, 221, 70), width=1)
    draw.line((86, H - 68, W - 86, H - 68), fill=(184, 230, 221, 55), width=1)
    text(draw, (90, 42), f'AI COMPASS  /  {scene_number:02d}', 14, (184, 230, 221, 185))
    text(draw, (W - 90, 42), f'00:{min(59, int(t)):02d}', 14, (184, 230, 221, 150), anchor='ra')
    progress = max(0.0, min(1.0, t / DURATION))
    draw.rounded_rectangle((90, H - 51, W - 90, H - 45), radius=3, fill=(184, 230, 221, 35))
    draw.rounded_rectangle((90, H - 51, 90 + (W - 180) * progress, H - 45), radius=3, fill=(67, 185, 163, 200))
    canvas.alpha_composite(layer)


def draw_noise_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, spacing=110, color=(184, 230, 221, 16), offset=round(t * 40) % 110)
    cards = [
        ('AI POWERED', 115, 180, 310, 112, COLORS['teal']),
        ('ILLUSTRATIVE PRICE', 1370, 130, 410, 112, COLORS['amber']),
        ('ILLUSTRATIVE TRIAL', 1280, 770, 440, 112, COLORS['red']),
        ('ILLUSTRATIVE PERMISSIONS', 120, 790, 500, 112, '#7F9DB1'),
        ('NEW MODEL', 760, 90, 330, 92, '#335A71'),
    ]
    for index, (label, x, y, width, height, color) in enumerate(cards):
        drift = math.sin(t * 1.4 + index * 1.3) * 18
        angle = math.sin(t * 0.8 + index) * 2.5
        card = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, width - 1, height - 1), radius=22, fill=rgba(color, 210), outline=(184, 230, 221, 90), width=2)
        cd.ellipse((22, 22, 44, 44), fill=(184, 230, 221, 220))
        cd.text((60, height / 2), label, font=font(20), fill=(248, 255, 253, 245), anchor='lm')
        card = card.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(card, (round(x + drift), round(y + math.cos(t + index) * 14)))
    glow(canvas, (W // 2 - 180, 280, W // 2 + 180, 640), COLORS['teal'], blur=90, alpha=60)
    center_text(draw, 410, 'AI is everywhere.', 78, rgba(COLORS['white'], 245))
    center_text(draw, 500, 'The signal is harder to find.', 38, rgba(COLORS['mint'], 230))
    center_text(draw, 690, 'HYPE  ·  PRICE  ·  PERMISSIONS  ·  PRIVACY', 17, rgba(COLORS['mint'], 150))


def draw_problem_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, spacing=100, color=(23, 44, 63, 12), offset=round(t * 20) % 100)
    center_text(draw, 150, 'Before you trust an AI tool…', 28, rgba(COLORS['slate'], 235))
    questions = [
        ('Is it legitimate?', 300, 335, COLORS['navy']),
        ('What am I paying for?', 960, 300, COLORS['teal']),
        ('Where does my data go?', 580, 700, COLORS['amber']),
    ]
    for index, (label, x, y, color) in enumerate(questions):
        pulse = 1 + 0.04 * math.sin(t * 2.0 + index)
        width = int(430 * pulse)
        height = 124
        xx = x - width // 2
        yy = y + round(math.sin(t * 1.2 + index) * 12)
        draw.rounded_rectangle((xx, yy, xx + width, yy + height), radius=24, fill=(255, 255, 255, 242), outline=rgba(color, 120), width=2)
        draw.ellipse((xx + 26, yy + 37, xx + 70, yy + 81), fill=rgba(color, 42))
        draw.ellipse((xx + 42, yy + 53, xx + 54, yy + 65), fill=rgba(color, 190))
        text(draw, (xx + 94, yy + 62), label, 25, rgba(COLORS['ink'], 245), anchor='lm')
    draw.line((W // 2, 280, 520, 745), fill=(52, 133, 132, 60), width=2)
    draw.line((W // 2, 280, 1390, 362), fill=(52, 133, 132, 60), width=2)
    draw.line((W // 2, 280, 990, 720), fill=(52, 133, 132, 60), width=2)
    draw_compass(canvas, (W // 2, 300), 112, angle=math.sin(t) * 8)
    center_text(draw, 950, 'You need a first-pass answer you can explain.', 32, rgba(COLORS['navy'], 235))


def draw_reveal_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, spacing=90, color=(184, 230, 221, 25), offset=round(t * 80) % 90)
    p = ease_out(min(1.0, t / 3.5))
    glow(canvas, (W // 2 - 210, 240, W // 2 + 210, 660), COLORS['teal'], blur=110, alpha=90)
    draw_compass(canvas, (W // 2, 450), round(320 + 80 * p), angle=-14 + 14 * p)
    place_image(canvas, HERO, (1110, 190, 650, 394), zoom=1.04, anchor=(0.5, 0.45), radius=24, border=(212, 233, 230, 210))
    draw.rounded_rectangle((W // 2 - 570, 730, W // 2 + 570, 892), radius=28, fill=(11, 35, 48, 210), outline=(184, 230, 221, 80), width=2)
    center_text(draw, 782, 'AI COMPASS', 46, rgba(COLORS['mint'], 255))
    center_text(draw, 850, 'Evidence before hype.', 26, rgba(COLORS['white'], 230))
    if t > 2.0:
        center_text(draw, 150, 'A clearer way to check AI tools.', 42, rgba(COLORS['ink'], 245))
        center_text(draw, 210, 'Name the tool.  See the evidence.  Understand the risk.', 21, rgba(COLORS['slate'], 230))


def draw_demo_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, spacing=130, color=(23, 44, 63, 9), offset=round(t * 12) % 130)
    progress = min(1.0, max(0.0, (t - 0.7) / 3.2))
    if progress > 0.66:
        source = VERDICT
        home_progress = ease((progress - 0.66) / 0.34)
    else:
        home_progress = ease(max(0.0, min(1.0, (progress - 0.1) / 0.24)))
        source = Image.blend(HOME, HOME_TYPED, home_progress)
    zoom = 1.12 - 0.12 * progress
    panel_w, panel_h = 1260, 680
    x = (W - panel_w) // 2
    y = 140
    if source is VERDICT:
        x = 230
        y = 140
        panel_w, panel_h = 1460, 700
    place_image(canvas, source, (x, y, panel_w, panel_h), zoom=zoom, anchor=(0.5, 0.12 if source is VERDICT else 0.35), radius=24, border=(211, 229, 230, 255))
    if progress < 0.68:
        tag(draw, 190, 98, '1  ·  INPUT', rgba(COLORS['navy'], 235), rgba(COLORS['mint'], 255), size=17)
        text(draw, (190, 900), 'Type one name. Start with the evidence.', 27, rgba(COLORS['ink'], 235))
    else:
        tag(draw, 190, 98, '2  ·  VERDICT', rgba(COLORS['teal'], 235), rgba(COLORS['white'], 255), size=17)
        text(draw, (190, 900), 'A dated match. A qualified result. No invented certainty.', 27, rgba(COLORS['ink'], 235))
    if 0.38 < progress < 0.67:
        line_x = 780 + round((progress - 0.38) * 380)
        draw.line((line_x, 140, line_x + 140, 140), fill=(67, 185, 163, 220), width=5)
    if progress < 0.68:
        cursor_progress = ease(max(0.0, min(1.0, (progress - 0.18) / 0.32)))
        cursor_x = 550 + round(cursor_progress * 455)
        cursor_y = 570 - round(cursor_progress * 8)
        draw.ellipse((cursor_x - 17, cursor_y - 17, cursor_x + 17, cursor_y + 17), outline=(17, 124, 120, 230), width=3)
        draw.ellipse((cursor_x - 4, cursor_y - 4, cursor_x + 4, cursor_y + 4), fill=(17, 124, 120, 220))
    tag(draw, W - 470, 98, 'RECORDED PRODUCT FLOW', rgba(COLORS['teal'], 235), rgba(COLORS['white'], 255), size=17)


def draw_evidence_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    add_grid(canvas, spacing=120, color=(184, 230, 221, 18), offset=round(t * 28) % 120)
    progress = ease(min(1.0, t / 9.0))
    place_image(canvas, VERDICT, (80, 120, 1020, 765), zoom=1.0 + 0.08 * progress, anchor=(0.3 + progress * 0.3, 0.1 + progress * 0.34), radius=26, border=(221, 231, 236, 255))
    draw.rounded_rectangle((1160, 144, 1800, 820), radius=28, fill=(255, 255, 255, 242), outline=(216, 233, 230, 255), width=2)
    text(draw, (1220, 205), 'THE EVIDENCE TRAIL', 18, rgba(COLORS['slate'], 255))
    text(draw, (1220, 252), 'Every signal stays visible.', 30, rgba(COLORS['ink'], 255))
    steps = [('01', 'Input', 'name + context'), ('02', 'Retrieve', 'trust DB + sources'), ('03', 'Review', 'heuristics + caveats'), ('04', 'Explain', 'plain + technical')]
    for index, (number, title_value, sub) in enumerate(steps):
        y = 345 + index * 112
        active = min(1.0, max(0.0, (t - index * 1.1) / 1.0))
        color = COLORS['teal'] if active > 0 else '#B7C8CE'
        draw.ellipse((1222, y - 18, 1276, y + 36), fill=rgba(color, 230 if active else 100))
        text(draw, (1249, y + 9), number, 15, rgba(COLORS['white'], 255), anchor='mm')
        text(draw, (1310, y), title_value, 24, rgba(COLORS['ink'], 255), anchor='lm')
        text(draw, (1310, y + 34), sub, 17, rgba(COLORS['slate'], 230), anchor='lm')
        if index < 3:
            draw.line((1249, y + 45, 1249, y + 96), fill=rgba(COLORS['mint'], 220), width=3)
    draw.line((1090, 470, 1160, 470), fill=rgba(COLORS['teal'], 210), width=5)
    draw.polygon([(1155, 458), (1175, 470), (1155, 482)], fill=rgba(COLORS['teal'], 230))


def draw_features_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((248, 255, 253), (229, 245, 242)))
    cards = [
        (COMPARE, 'Compare tools without one magic score.', 'SIDE-BY-SIDE LOOKUP'),
        (PRIVACY, 'Ask what happens to your data.', 'PRIVACY SIGNALS'),
        (SIGNALS, 'One question. Several lenses.', 'MULTI-SIGNAL REVIEW'),
        (LAYERS, 'Assessment is layered, not magical.', 'HOW TO READ A VERDICT'),
    ]
    title_lines = [
        ('Compare tools', 'without one magic score.'),
        ('Ask what happens', 'to your data.'),
        ('One question.', 'Several lenses.'),
        ('Assessment is', 'layered, not magical.'),
    ]
    phase = int(t // 2.0) % len(cards)
    local = (t % 2.0) / 2.0
    current, title_value, kicker = cards[phase]
    next_card = cards[(phase + 1) % len(cards)][0]
    place_image(canvas, current, (100, 166, 1040, 620), zoom=1.02 + 0.035 * math.sin(t * 2), anchor=(0.5, 0.42), radius=28, border=(204, 226, 224, 255))
    if local > 0.7:
        next_alpha = round(255 * ease((local - 0.7) / 0.3))
        preview = next_card.copy()
        preview.putalpha(preview.getchannel('A').point(lambda value: value * next_alpha // 255))
        place_image(canvas, preview, (1510 - round(120 * ease((local - 0.7) / 0.3)), 266, 330, 220), zoom=1.0, anchor=(0.5, 0.5), radius=20, border=(216, 233, 230, next_alpha))
    draw.rounded_rectangle((1200, 166, 1810, 786), radius=28, fill=(23, 79, 97, 245), outline=(184, 230, 221, 105), width=2)
    tag(draw, 1260, 236, f'0{phase + 1}  /  04', rgba(COLORS['mint'], 220), rgba(COLORS['navy'], 255), size=16)
    text(draw, (1260, 350), kicker, 16, rgba(COLORS['mint'], 230))
    text(draw, (1260, 404), title_lines[phase][0], 34, rgba(COLORS['white'], 255))
    text(draw, (1260, 452), title_lines[phase][1], 34, rgba(COLORS['white'], 255))
    text(draw, (1260, 550), 'Real product surface.', 21, rgba(COLORS['mint'], 220))
    text(draw, (1260, 592), 'Clear evidence frame.', 21, rgba(COLORS['mint'], 220))
    for index in range(len(cards)):
        color = COLORS['line'] if index == phase else COLORS['mint']
        draw.ellipse((1260 + index * 34, 700, 1274 + index * 34, 714), fill=rgba(color, 220 if index == phase else 70))
    draw_compass(canvas, (1690, 670), 120, angle=-12 + t * 32, alpha=220)
    tag(draw, 120, 80, 'THE PRODUCT IN USE', rgba(COLORS['navy'], 240), rgba(COLORS['mint'], 255), size=17)
    text(draw, (120, 890), 'Plain language. Technical detail. Unknowns stay visible.', 25, rgba(COLORS['slate'], 235))


def draw_impact_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((23, 79, 97), (11, 35, 48)))
    add_grid(canvas, spacing=100, color=(184, 230, 221, 16), offset=round(t * 30) % 100)
    words = [('Before you pay.', COLORS['mint']), ('Before you trust.', COLORS['white']), ('Before hype decides.', '#7FE0CB')]
    for index, (value, color) in enumerate(words):
        start = index * 1.35
        p = ease(max(0.0, min(1.0, (t - start) / 1.0)))
        y = 260 + index * 170 + round((1 - p) * 50)
        alpha = round(255 * p)
        faded_text(canvas, (220, y), value, 74, color, alpha)
        faded_line(canvas, (220, y + 94, 1000 + index * 70, y + 94), COLORS['line'], round(120 * p), width=3)
    draw_compass(canvas, (1540, 520), 300, angle=-25 + t * 4, alpha=220)
    faded_text(canvas, (220, 850), 'Evidence first. Unknowns stay visible.', 30, COLORS['mint'], 235)


def draw_twist_scene(canvas, t):
    draw = ImageDraw.Draw(canvas)
    canvas.alpha_composite(background((248, 255, 253), (224, 243, 239)))
    add_grid(canvas, spacing=100, color=(23, 44, 63, 10), offset=round(t * 24) % 100)
    if t < 2.0:
        p = ease(t / 1.3)
        faded_center(canvas, 355, 'INSUFFICIENT EVIDENCE', 72, COLORS['ink'], round(255 * p))
        faded_center(canvas, 470, 'No invented scores.', 35, COLORS['teal'], round(255 * p))
        faded_center(canvas, 610, 'Sometimes the honest answer is “look closer.”', 24, COLORS['slate'], round(255 * p))
        draw_compass(canvas, (W // 2, 810), 120, angle=-10 + t * 75, alpha=round(255 * p))
    else:
        p = ease((t - 2.0) / 2.0)
        place_image(canvas, LOGO, (W // 2 - 310, 260, 620, 131), zoom=1.0, radius=0, shadow=False)
        faded_center(canvas, 510, 'Evidence before hype.', 36, COLORS['navy'], round(255 * p))
        faded_center(canvas, 620, 'AI COMPASS', 18, COLORS['slate'], round(220 * p))
        faded_line(canvas, (640, 700, 1280, 700), COLORS['line'], round(170 * p), width=3)
        faded_center(canvas, 770, 'Name the tool. See the evidence. Understand the risk.', 22, COLORS['slate'], round(220 * p))


def frame_at(index: int) -> Image.Image:
    t = index / FPS
    if index == 0:
        canvas = background((248, 255, 253), (229, 245, 242))
        place_image(canvas, LOGO, (W // 2 - 310, 370, 620, 131), shadow=False)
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
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        draw_impact_scene(canvas, t - 50)
    else:
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        draw_twist_scene(canvas, t - 56)
    scene_number = 1 if t < 6 else 2 if t < 13 else 3 if t < 20 else 4 if t < 33 else 5 if t < 42 else 6 if t < 50 else 7 if t < 56 else 8
    cinematic_overlay(canvas, t, scene_number)
    return canvas


def write_audio(path: Path):
    sample_rate = 44100
    seconds = DURATION
    total = sample_rate * seconds
    time_axis = np.arange(total, dtype=np.float32) / sample_rate
    audio = np.zeros(total, dtype=np.float32)
    beat_length = 60.0 / 112.0
    roots = [146.83, 174.61, 130.81, 164.81]
    for chord_index, root in enumerate(roots * 4):
        start = chord_index * 4.0
        end = min(seconds, start + 4.0)
        mask = (time_axis >= start) & (time_axis < end)
        local = time_axis[mask] - start
        env = np.minimum(1.0, local / 0.55) * np.minimum(1.0, (end - time_axis[mask]) / 0.8)
        chord = (
            0.34 * np.sin(2 * np.pi * root * time_axis[mask])
            + 0.20 * np.sin(2 * np.pi * root * 1.5 * time_axis[mask])
            + 0.12 * np.sin(2 * np.pi * root * 2.0 * time_axis[mask])
        )
        audio[mask] += chord * env * 0.22
    beat_positions = np.arange(0, seconds, beat_length)
    for beat_index, start in enumerate(beat_positions):
        start_index = int(start * sample_rate)
        end_index = min(total, start_index + int(0.28 * sample_rate))
        local = np.arange(end_index - start_index, dtype=np.float32) / sample_rate
        kick = np.sin(2 * np.pi * (78 * np.exp(-local * 7) + 38) * local) * np.exp(-local * 13)
        audio[start_index:end_index] += kick * 0.19
        bass = np.sin(2 * np.pi * (48 + 4 * np.exp(-local * 4)) * local) * np.exp(-local * 4.5)
        audio[start_index:end_index] += bass * 0.075
        if beat_index % 2 == 1:
            hat = np.random.default_rng(beat_index).normal(0, 1, len(local)).astype(np.float32) * np.exp(-local * 38)
            audio[start_index:end_index] += hat * 0.026
    arp_notes = [293.66, 349.23, 440.0, 523.25, 440.0, 349.23]
    eighth = beat_length / 2
    for step, start in enumerate(np.arange(0, seconds, eighth)):
        note = arp_notes[step % len(arp_notes)]
        start_index = int(start * sample_rate)
        end_index = min(total, start_index + int(0.16 * sample_rate))
        local = np.arange(end_index - start_index, dtype=np.float32) / sample_rate
        audio[start_index:end_index] += np.sin(2 * np.pi * note * local) * np.exp(-local * 22) * 0.045
    for second in [6, 13, 20, 33, 42, 50, 56]:
        start_index = int(second * sample_rate)
        end_index = min(total, start_index + int(0.8 * sample_rate))
        local = np.arange(end_index - start_index, dtype=np.float32) / sample_rate
        sweep = (220 + 1500 * local) * np.exp(-local * 2.2)
        audio[start_index:end_index] += np.sin(2 * np.pi * sweep * local) * np.exp(-local * 3.5) * 0.06
    fade = np.minimum(1.0, time_axis / 1.0) * np.minimum(1.0, (seconds - time_axis) / 1.8)
    audio = np.tanh(audio * 1.45) * fade * 0.82
    stereo = np.column_stack((audio, audio * 0.985)).astype(np.float32)
    pcm = np.clip(stereo * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(path), 'wb') as stream:
        stream.setnchannels(2)
        stream.setsampwidth(2)
        stream.setframerate(sample_rate)
        stream.writeframes(pcm.tobytes())


def mix_voiceover(music_path: Path) -> Path:
    if not VOICE_PATH.exists():
        return music_path
    ffmpeg = get_ffmpeg_exe()
    mixed_path = WORK / 'mixed-soundtrack.wav'
    filter_graph = (
        '[0:a]volume=0.72,aresample=44100[music];'
        '[1:a]adelay=600|600,volume=2.0,highpass=f=90,aresample=44100,'
        'acompressor=threshold=-24dB:ratio=2.2:attack=8:release=120[voice];'
        '[music][voice]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=250:makeup=1[ducked];'
        '[ducked][voice]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,'
        'loudnorm=I=-16:TP=-1.5:LRA=11[out]'
    )
    result = subprocess.run(
        [
            ffmpeg, '-y', '-i', str(music_path), '-i', str(VOICE_PATH),
            '-filter_complex', filter_graph, '-map', '[out]',
            '-ar', '44100', '-ac', '2', str(mixed_path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f'Voiceover mix failed: {result.stderr[-4000:]}')
    return mixed_path


def render_video(path: Path):
    ffmpeg = get_ffmpeg_exe()
    visual_path = WORK / 'visual.mp4'
    command = [
        ffmpeg, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
        '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(visual_path),
    ]
    log_path = WORK / 'visual-ffmpeg.log'
    with log_path.open('w', encoding='utf-8') as log:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
        stills = {
            0: 'poster.png',
            75: 'scene-01-noise.png',
            255: 'scene-02-problem.png',
            570: 'scene-03-reveal.png',
            630: 'scene-04-demo.png',
            1050: 'scene-05-evidence.png',
            1290: 'scene-06-features.png',
            1530: 'scene-07-impact.png',
            1740: 'scene-08-twist.png',
        }
        try:
            for index in range(FPS * DURATION):
                image = frame_at(index)
                if index in stills:
                    image.save(STILLS / stills[index], optimize=True)
                process.stdin.write(np.asarray(image.convert('RGB'), dtype=np.uint8).tobytes())
            process.stdin.close()
        except (BrokenPipeError, OSError) as exc:
            process.stdin.close()
            process.wait()
            raise RuntimeError(f'FFmpeg stopped while receiving frames: {exc}') from exc
        code = process.wait()
    stderr = log_path.read_text(encoding='utf-8', errors='replace')
    if code != 0:
        raise RuntimeError(stderr[-4000:])
    validate = subprocess.run(
        [ffmpeg, '-v', 'error', '-i', str(visual_path), '-f', 'null', '-'],
        capture_output=True,
        text=True,
    )
    if validate.returncode != 0:
        raise RuntimeError(f'Invalid visual intermediate: {validate.stderr[-4000:]}')
    audio_path = WORK / 'soundtrack.wav'
    write_audio(audio_path)
    audio_path = mix_voiceover(audio_path)
    mux = [ffmpeg, '-y', '-i', str(visual_path), '-i', str(audio_path), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DURATION), '-movflags', '+faststart', str(path)]
    result = subprocess.run(mux, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:])
    validate_final = subprocess.run(
        [ffmpeg, '-v', 'error', '-i', str(path), '-f', 'null', '-'],
        capture_output=True,
        text=True,
    )
    if validate_final.returncode != 0:
        raise RuntimeError(f'Invalid final video: {validate_final.stderr[-4000:]}')
    poster = Image.open(STILLS / 'poster.png').convert('RGB')
    poster.save(OUT / 'brag.jpg', quality=95, subsampling=0)


def write_plan():
    (OUT / 'brag-plan.md').write_text('''# AI Compass Launch Film\n\nA 60-second product-launch film built around one idea: AI hype creates noise, while AI Compass turns one tool name into source-backed evidence and visible uncertainty.\n\n## Story beats\n\n1. **The noise (0:00–0:06):** abstract hype, pricing, and permission fragments collide.\n2. **The problem (0:06–0:13):** the user questions legitimacy, cost, and data use.\n3. **The reveal (0:13–0:20):** the compass finds a signal and reveals AI Compass.\n4. **The demo (0:20–0:33):** the real Home lookup for “Genie AI Chatbot” moves into the real historical-evidence Verdict view.\n5. **The evidence engine (0:33–0:42):** Input → Retrieve → Review → Explain, with the actual verdict UI and source trail.\n6. **The feature montage (0:42–0:50):** Compare, privacy, multi-signal review, and layered assessment artwork.\n7. **The impact (0:50–0:56):** Before you pay. Before you trust. Before hype decides.\n8. **The twist (0:56–1:00):** Insufficient Evidence. No invented scores. The compass resolves into the logo lockup.\n\n## Visual identity\n\nGeist Variable, navy `#174F61`, teal `#117C78`, mint `#B8E6DD`, pale evidence backgrounds, rounded cards, source lines, compass needle transitions, and restrained glow.\n\n## Sound\n\nOriginal 112 BPM electronic pulse with soft clicks, evidence ticks, subtle risers at scene changes, low harmonic pads, and a clean final resolve.\n\n## Accuracy boundary\n\nThe demo uses the project’s real frontend and local Trust DB response. The historical risk caveat remains visible; the film does not claim current scam status, classifier probability, wrapper similarity, or live leaderboard performance.\n''', encoding='utf-8')


def main():
    write_plan()
    render_video(OUT / 'brag.mp4')
    print(f'Rendered {OUT / "brag.mp4"}')


if __name__ == '__main__':
    main()
