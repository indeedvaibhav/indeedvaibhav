#!/usr/bin/env python3
"""Render a short, data-backed GitHub Wrapped MP4 for the profile README."""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data" / "contributions.json").read_text(encoding="utf-8"))
LANGUAGE_SVG = ROOT / "profile-3d-contrib" / "profile-south-season-animate.svg"
OUT = ROOT / "assets" / "profile"
WIDTH, HEIGHT, FPS = 1280, 720, 24
SLIDE_SECONDS, FADE_SECONDS = 4.0, 0.48
TOTAL_SECONDS = 5 * SLIDE_SECONDS

BG = (8, 10, 15)
PANEL = (15, 18, 26)
TEXT = (240, 243, 248)
MUTED = (143, 153, 169)
RED = (240, 68, 82)
ORANGE = (255, 155, 92)
BLUE = (83, 166, 255)
GREEN = (83, 202, 133)
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
WEEKDAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if mono:
        candidates = [r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf"]
    else:
        candidates = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"]
    candidates += ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default()


F_KICKER = font(14, bold=True, mono=True)
F_SMALL = font(16, mono=True)
F_BODY = font(22)
F_BODY_BOLD = font(23, bold=True)
F_TITLE = font(58, bold=True)
F_HUGE = font(128, bold=True)
F_NUM = font(82, bold=True, mono=True)


def clamp(value: float, low: float = 0, high: float = 1) -> float:
    return max(low, min(high, value))


def ease(value: float) -> float:
    value = clamp(value)
    return value * value * (3 - 2 * value)


def rounded(draw: ImageDraw.ImageDraw, box, radius: int, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_background(seed: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image, "RGBA")
    # Quiet technical grid, with a slanted red field light.
    for x in range(0, WIDTH, 32):
        draw.line((x, 0, x, HEIGHT), fill=(100, 112, 132, 18), width=1)
    for y in range(0, HEIGHT, 32):
        draw.line((0, y, WIDTH, y), fill=(100, 112, 132, 18), width=1)
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx = 1080 if seed % 2 == 0 else 225
    gd.ellipse((cx - 180, 30, cx + 180, 390), fill=(RED[0], RED[1], RED[2], 33))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    image = Image.alpha_composite(image.convert("RGBA"), glow)
    draw = ImageDraw.Draw(image, "RGBA")
    draw.line((40, 95, 1240, 95), fill=(240, 68, 82, 72), width=1)
    draw.line((40, 654, 1240, 654), fill=(240, 68, 82, 45), width=1)
    for i in range(12):
        x = 60 + i * 104
        draw.ellipse((x, 665, x + 3, 668), fill=(143, 153, 169, 85))
    return image.convert("RGB")


def label(draw, text: str, x=64, y=48, color=RED):
    draw.text((x, y), text, font=F_KICKER, fill=color)


def header(draw, index: int, title: str, sub: str):
    label(draw, f"INDEEDVAIBHAV   /   GITHUB WRAPPED 2025—26   /   {index:02d}")
    draw.text((64, 120), title, font=F_TITLE, fill=TEXT)
    draw.text((66, 190), sub, font=F_SMALL, fill=MUTED)


def get_calendar():
    return [
        (dt.date.fromisoformat(day["date"]), int(day["count"]))
        for day in DATA["days"]
    ]


DAYS = get_calendar()
RANGE_START = dt.date.fromisoformat(DATA["range"]["start"])
TOTAL = int(DATA["total_contributions"])
ACTIVE = int(DATA["active_days"])
LONGEST = int(DATA["longest_streak"])
CURRENT = int(DATA["current_streak"])
BEST = DATA["best_day"]
MONTHLY = DATA["monthly"]
BEST_MONTH = max(MONTHLY, key=lambda item: int(item["total"]))
WEEKDAY_TOTALS = [0] * 7
for day_date, count in DAYS:
    WEEKDAY_TOTALS[day_date.weekday()] += count
BEST_WEEKDAY = max(range(7), key=lambda idx: WEEKDAY_TOTALS[idx])


def languages_from_svg() -> list[str]:
    # The 3D contribution generator records language names from the profile data.
    text = LANGUAGE_SVG.read_text(encoding="utf-8")
    names = re.findall(r"<text[^>]*>([^<]+)</text>", text)
    try:
        start = names.index("Commit") + 1
        names = names[start:]
    except ValueError:
        names = []
    known = [name for name in names if name not in {"Issue", "PullReq", "Review", "Repo", "other", "contributions"}]
    # The current generated contribution SVG has the account's observed language labels.
    return known[:5] or ["Java", "JavaScript", "Python", "TypeScript"]


LANGUAGES = languages_from_svg()
BACKGROUNDS = [make_background(i) for i in range(5)]


def draw_intro(image: Image.Image, p: float):
    draw = ImageDraw.Draw(image)
    label(draw, "YOUR YEAR IN CODE", y=58)
    draw.text((62, 166), "GITHUB", font=font(108, bold=True), fill=TEXT)
    draw.text((62, 274), "WRAPPED", font=font(108, bold=True), fill=RED)
    draw.text((70, 425), "indeedvaibhav", font=font(32, bold=True, mono=True), fill=TEXT)
    draw.text((70, 478), f"{DATA['range']['start']}  →  {DATA['range']['end']}", font=F_BODY, fill=MUTED)
    # Radial orbit/record dial.
    cx, cy = 1010, 360
    for r, color, w in [(190, (72, 42, 53), 2), (148, (102, 45, 57), 2), (102, (125, 50, 58), 1)]:
        draw.ellipse((cx-r, cy-r, cx+r, cy+r), outline=color, width=w)
    draw.arc((cx-190, cy-190, cx+190, cy+190), start=195, end=int(195 + 260 * p), fill=ORANGE, width=5)
    draw.ellipse((cx-54, cy-54, cx+54, cy+54), fill=(23, 15, 23), outline=RED, width=3)
    draw.text((cx, cy), "2026", font=font(23, bold=True, mono=True), fill=TEXT, anchor="mm")
    draw.ellipse((cx + 185*math.cos(p*math.pi*1.3), cy + 185*math.sin(p*math.pi*1.3), cx+185*math.cos(p*math.pi*1.3)+12, cy+185*math.sin(p*math.pi*1.3)+12), fill=ORANGE)
    draw.text((72, 590), "A 365-DAY RECAP  ·  BUILT FROM YOUR PUBLIC CONTRIBUTION CALENDAR", font=F_SMALL, fill=ORANGE)


def draw_contributions(image: Image.Image, p: float):
    draw = ImageDraw.Draw(image)
    header(draw, 1, "You showed up.", "365 DAYS  /  CONTRIBUTION SIGNAL")
    rounded(draw, (64, 240, 1216, 570), 18, PANEL, (54, 43, 54), 2)
    draw.text((95, 265), f"{int(TOTAL * ease(p)):,.0f}", font=F_HUGE, fill=TEXT)
    draw.text((102, 398), "CONTRIBUTIONS", font=F_KICKER, fill=RED)
    draw.text((102, 436), f"{ACTIVE} active days", font=F_BODY, fill=MUTED)
    draw.text((102, 496), "THE YEAR, ONE SQUARE AT A TIME", font=F_SMALL, fill=(105, 116, 132))
    # Fit the actual 365 contribution days into a GitHub-like calendar.
    x0, y0, cell, gap = 430, 330, 9, 5
    for i, (date, count) in enumerate(DAYS):
        col = (date - RANGE_START).days // 7
        row = date.weekday()
        if i / max(1, len(DAYS)-1) > p:
            color = (30, 34, 43)
        elif count == 0:
            color = (34, 38, 47)
        elif count <= 2:
            color = (92, 34, 45)
        elif count <= 6:
            color = (157, 43, 56)
        elif count <= 12:
            color = (220, 55, 66)
        else:
            color = (255, 117, 98)
        x = x0 + col * (cell + gap)
        y = y0 + row * (cell + gap)
        rounded(draw, (x, y, x+cell, y+cell), 3, color)
    # Month markers from actual date labels.
    seen = set()
    for date, _ in DAYS:
        key = date.strftime("%Y-%m")
        if key not in seen:
            seen.add(key)
            col = (date - RANGE_START).days // 7
            draw.text((x0 + col*(cell+gap), y0-34), MONTHS[date.month-1], font=font(12, mono=True), fill=MUTED)
    draw.text((446, 478), f"BEST DAY   {BEST['date']}   /   {BEST['count']} CONTRIBUTIONS", font=F_SMALL, fill=ORANGE)


def draw_rhythm(image: Image.Image, p: float):
    draw = ImageDraw.Draw(image)
    weekday = WEEKDAYS[BEST_WEEKDAY]
    header(draw, 2, f"{weekday.title()} is your day.", "A WEEKLY RHYTHM, READ FROM EVERY CONTRIBUTION")
    x0, y0, chart_w, chart_h = 126, 555, 1028, 270
    draw.line((x0, y0, x0+chart_w, y0), fill=(76, 82, 95), width=2)
    maximum = max(WEEKDAY_TOTALS) or 1
    bar_w, gap = 88, 56
    for i, (day, value) in enumerate(zip(WEEKDAYS, WEEKDAY_TOTALS)):
        x = x0 + i*(bar_w+gap)
        h = int((value/maximum)*chart_h*ease(p))
        top = y0-h
        fill = RED if i == BEST_WEEKDAY else (84, 50, 61)
        rounded(draw, (x, top, x+bar_w, y0), 12, fill)
        draw.text((x+bar_w/2, top-38), f"{int(value*ease(p)):,}", font=font(18, bold=True, mono=True), fill=TEXT, anchor="mm")
        draw.text((x+bar_w/2, y0+28), day, font=font(15, bold=True, mono=True), fill=ORANGE if i == BEST_WEEKDAY else MUTED, anchor="mm")
    best_month_name = dt.date.fromisoformat(BEST_MONTH["month"]+"-01").strftime("%B %Y").upper()
    rounded(draw, (64, 270, 454, 356), 14, PANEL, (58, 42, 53), 1)
    draw.text((88, 288), "PEAK MONTH", font=font(13, mono=True), fill=MUTED)
    draw.text((88, 316), f"{best_month_name}  ·  {BEST_MONTH['total']:,}", font=font(20, bold=True), fill=TEXT)
    rounded(draw, (475, 270, 1216, 356), 14, PANEL, (58, 42, 53), 1)
    draw.text((500, 288), "YOU MADE", font=font(13, mono=True), fill=MUTED)
    draw.text((500, 316), f"{TOTAL:,} contributions across {ACTIVE} active days", font=font(20, bold=True), fill=TEXT)


def draw_streak(image: Image.Image, p: float):
    draw = ImageDraw.Draw(image)
    header(draw, 3, "One streak. Thirty-three days.", "CONSISTENCY IS A FEATURE  /  NOT A FLUKE")
    draw.text((66, 268), f"{int(LONGEST*ease(p)):02d}", font=font(236, bold=True, mono=True), fill=TEXT)
    draw.text((82, 510), "DAYS", font=font(40, bold=True, mono=True), fill=RED)
    # Build a connected 33-day streak rail.
    rail_x, rail_y, count = 490, 334, min(LONGEST, 33)
    for i in range(count):
        x = rail_x + (i % 11)*58
        y = rail_y + (i // 11)*74
        active = i < round(count*ease(p))
        col = RED if active else (45, 39, 48)
        rounded(draw, (x, y, x+30, y+30), 8, col)
        if i % 11 != 10 and i+1 < count:
            draw.line((x+30, y+15, x+58, y+15), fill=(107, 51, 62) if active else (42, 39, 48), width=3)
    draw.text((490, 585), f"CURRENT RUN   {CURRENT} DAYS", font=F_SMALL, fill=ORANGE)
    draw.text((64, 625), f"YOUR BIGGEST DAY: {BEST['count']} CONTRIBUTIONS · {BEST['date']}", font=F_SMALL, fill=MUTED)


def draw_languages(image: Image.Image, p: float):
    draw = ImageDraw.Draw(image)
    header(draw, 4, "Different tools. One builder.", "LANGUAGES DETECTED IN YOUR GITHUB PROFILE")
    colors = [RED, ORANGE, BLUE, GREEN, (182, 111, 255)]
    center = (640, 430)
    draw.ellipse((center[0]-94, center[1]-94, center[0]+94, center[1]+94), fill=(18, 14, 21), outline=(110, 43, 57), width=3)
    draw.text(center, "YOU", font=font(29, bold=True, mono=True), fill=TEXT, anchor="mm")
    orbit = 240
    for i, name in enumerate(LANGUAGES):
        angle = -math.pi/2 + i*2*math.pi/len(LANGUAGES) + (1-p)*.7
        x = center[0] + orbit*math.cos(angle)
        y = center[1] + orbit*.64*math.sin(angle)
        col = colors[i % len(colors)]
        draw.line((center[0], center[1], x, y), fill=col, width=2)
        r = 45 if i == 0 else 36
        draw.ellipse((x-r, y-r, x+r, y+r), fill=(20, 21, 29), outline=col, width=3)
        draw.ellipse((x-6, y-6, x+6, y+6), fill=col)
        draw.text((x, y+r+22), name, font=font(18, bold=True), fill=TEXT, anchor="mm")
    draw.text((64, 627), "LANGUAGE MIX FROM YOUR GENERATED PROFILE GRAPH  ·  JAVA / JAVASCRIPT / PYTHON / TYPESCRIPT / CSS", font=font(13, mono=True), fill=MUTED)


DRAWERS = [draw_intro, draw_contributions, draw_rhythm, draw_streak, draw_languages]


def render_frame(time_s: float) -> Image.Image:
    slide = min(4, int(time_s // SLIDE_SECONDS))
    local = (time_s - slide * SLIDE_SECONDS) / SLIDE_SECONDS
    image = BACKGROUNDS[slide].copy()
    DRAWERS[slide](image, clamp(local))
    draw = ImageDraw.Draw(image)
    # Tiny story-progress rail.
    x, y, width = 64, 680, 1152
    rounded(draw, (x, y, x+width, y+3), 2, (43, 45, 54))
    progress = clamp(time_s / TOTAL_SECONDS)
    rounded(draw, (x, y, x+int(width*progress), y+3), 2, RED)
    draw.text((1215, 48), f"{slide+1} / 5", font=font(13, mono=True), fill=MUTED, anchor="ra")
    # Dissolve out every slide except the last.
    within = time_s % SLIDE_SECONDS
    if slide < 4 and within > SLIDE_SECONDS - FADE_SECONDS:
        alpha = ease((within - (SLIDE_SECONDS - FADE_SECONDS)) / FADE_SECONDS)
        next_image = BACKGROUNDS[slide+1].copy()
        DRAWERS[slide+1](next_image, 0)
        next_draw = ImageDraw.Draw(next_image)
        rounded(next_draw, (x, y, x+width, y+3), 2, (43, 45, 54))
        rounded(next_draw, (x, y, x+int(width*progress), y+3), 2, RED)
        next_draw.text((1215, 48), f"{slide+2} / 5", font=font(13, mono=True), fill=MUTED, anchor="ra")
        image = Image.blend(image, next_image, alpha)
    return image


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "github-wrapped-2025-26.mp4"
    poster = OUT / "github-wrapped-2025-26-poster.png"
    first = render_frame(0)
    first.save(poster, optimize=True)
    writer = cv2.VideoWriter(
        str(target), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (WIDTH, HEIGHT)
    )
    if not writer.isOpened():
        raise RuntimeError("OpenCV could not initialize the MP4 encoder.")
    frame_count = int(TOTAL_SECONDS * FPS)
    for frame in range(frame_count):
        t = frame / FPS
        rgb = render_frame(t)
        writer.write(cv2.cvtColor(__import__("numpy").asarray(rgb), cv2.COLOR_RGB2BGR))
    writer.release()
    cap = cv2.VideoCapture(str(target))
    actual_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    if actual_frames != frame_count or target.stat().st_size < 100_000:
        raise RuntimeError(f"MP4 verification failed ({actual_frames}/{frame_count} frames).")
    print(f"Rendered {target.relative_to(ROOT)} ({actual_frames} frames, {target.stat().st_size:,} bytes)")
    print(f"Rendered {poster.relative_to(ROOT)}")
    print(f"Data: {TOTAL:,} contributions · {ACTIVE} active days · {LONGEST}-day best streak · {BEST['date']} best day")


if __name__ == "__main__":
    main()
