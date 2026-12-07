#!/usr/bin/env python3
"""Render the news-image-20261206 front page (1024x1024 PNG).

Draws a newspaper front page of real Sunday 6 December 2026 world news
with PIL only: flat vector scenes + crisp text (no AI imagery, so no
garbled text). Deterministic: same input -> same bytes every run.
Run:  python3 tools/render_frontpage.py   (writes entry.png next to main.ts)
"""
import glob
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
RED = (163, 18, 18)
GREY = (107, 101, 90)
CARD = (255, 253, 246)
BORDER = (216, 208, 189)
SKY = (214, 226, 232)


def pick_font(names, size):
    for pat in names:
        hits = sorted(glob.glob(pat))
        if hits:
            return ImageFont.truetype(hits[0], size)
    return ImageFont.load_default(size)


def serif_b(size):
    return pick_font(["/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                      "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"], size)


def serif(size):
    return pick_font(["/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
                      "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"], size)


def sans(size):
    return pick_font(["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"], size)


def sans_b(size):
    return pick_font(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"], size)


def wrap(d, text, font, max_w):
    """Greedy word wrap -> list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, max_w, leading, color=INK, max_lines=None):
    lines = wrap(d, text, font, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color)
        y += leading
    return y


def kicker(d, x, y, text, color=RED, size=17):
    d.text((x, y), text, font=sans_b(size), fill=color)
    return y + size + 6


def rule(d, x0, y, x1, width=2, color=INK):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------- flat scene illustrations ----------------

def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 196, 138))
    d.ellipse([x + w - 78, y + 12, x + w - 18, y + 72], fill=(240, 178, 80))
    d.polygon([(x, y + h), (x + w * 0.28, y + h * 0.30), (x + w * 0.55, y + h)],
              fill=(176, 124, 74))
    d.polygon([(x + w * 0.42, y + h), (x + w * 0.72, y + h * 0.22),
               (x + w, y + h)], fill=(146, 100, 58))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 84, 52))
    # mine headframe
    bx, by = x + w * 0.58, y + h - 104
    d.polygon([(bx, by + 78), (bx + 26, by + 78), (bx + 20, by),
               (bx + 6, by)], fill=(74, 58, 40))
    d.line([(bx, by + 78), (bx + 13, by)], fill=(74, 58, 40), width=4)
    d.line([(bx + 26, by + 78), (bx + 13, by)], fill=(74, 58, 40), width=4)
    d.rectangle([bx + 2, by - 12, bx + 24, by + 2], fill=(74, 58, 40))
    # truck
    tx, ty = x + 24, y + h - 58
    d.rectangle([tx, ty, tx + 64, ty + 22], fill=(90, 70, 46))
    d.rectangle([tx + 48, ty - 14, tx + 64, ty], fill=(90, 70, 46))
    d.ellipse([tx + 8, ty + 18, tx + 24, ty + 34], fill=(40, 32, 24))
    d.ellipse([tx + 40, ty + 18, tx + 56, ty + 34], fill=(40, 32, 24))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 190, 150))
    d.ellipse([x + w - 70, y + 14, x + w - 20, y + 64], fill=(238, 214, 170))
    # skyline
    base = y + h
    heights = [0.42, 0.60, 0.34, 0.55, 0.46, 0.66, 0.38]
    bw = w / len(heights)
    for i, hh in enumerate(heights):
        d.rectangle([x + i * bw + 2, base - h * hh, x + (i + 1) * bw - 2, base],
                    fill=(96, 74, 66))
    # smoke plume
    for i, r in enumerate([22, 17, 13, 9]):
        cx = x + w * 0.22 + i * 6
        cy = y + h * 0.40 - i * 20
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 110, 104))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(70, 54, 48))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 196, 205))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(58, 110, 128))
    for i in range(5):
        d.arc([x + 8 + i * 52, y + h * 0.62, x + 52 + i * 52, y + h * 0.80],
              0, 180, fill=(220, 232, 235), width=3)
    # tanker
    tx, ty = x + w * 0.12, y + h * 0.34
    d.rectangle([tx, ty, tx + w * 0.72, ty + 34], fill=(52, 52, 54))
    d.rectangle([tx + w * 0.55, ty - 26, tx + w * 0.68, ty], fill=(70, 70, 72))
    d.rectangle([tx + w * 0.60, ty - 44, tx + w * 0.63, ty - 26], fill=(70, 70, 72))
    # flames
    for fx, fh in [(0.22, 46), (0.40, 60), (0.58, 50), (0.74, 38)]:
        cx = tx + w * fx
        d.polygon([(cx - 13, ty), (cx, ty - fh), (cx + 13, ty)],
                  fill=(232, 120, 30))
        d.polygon([(cx - 7, ty), (cx, ty - fh * 0.55), (cx + 7, ty)],
                  fill=(245, 196, 60))


def scene_flag(d, x, y, w, h):
    # stylised US flag panel, muted (execution story: no graphic scene)
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 232))
    stripe_h = h / 13
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([x, y + i * stripe_h, x + w, y + (i + 1) * stripe_h],
                        fill=(178, 52, 52))
    cw, ch = w * 0.42, stripe_h * 7
    d.rectangle([x, y, x + cw, y + ch], fill=(48, 64, 110))
    for r in range(4):
        for c in range(5):
            cx = x + 14 + c * (cw - 24) / 4
            cy = y + 12 + r * (ch - 20) / 3
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 216, 226))
    d.ellipse([x + w * 0.30, y + h * 0.16, x + w * 0.70, y + h * 0.62],
              fill=(250, 250, 248))
    d.rectangle([x + w * 0.38, y + h * 0.55, x + w * 0.62, y + h * 0.86],
                fill=(240, 240, 236))
    d.rectangle([x + w * 0.18, y + h * 0.72, x + w * 0.82, y + h * 0.86],
                fill=(240, 240, 236))
    for i in range(5):
        cx = x + w * (0.24 + i * 0.14)
        d.rectangle([cx, y + h * 0.76, cx + 8, y + h * 0.86], fill=(120, 128, 138))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(96, 104, 116))
    d.line([x + w * 0.5, y + h * 0.10, x + w * 0.5, y + h * 0.16],
           fill=(120, 128, 138), width=3)


def scene_phone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 200))
    px, py, pw, ph = x + w * 0.36, y + h * 0.10, w * 0.28, h * 0.80
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=10, fill=(40, 44, 52))
    d.rounded_rectangle([px + 6, py + 14, px + pw - 6, py + ph - 14], radius=6,
                        fill=(240, 244, 240))
    d.line([(px - 8, py + ph + 6), (px + pw + 8, py - 6)], fill=(163, 18, 18),
           width=7)
    d.text((px + pw / 2 - 16, py + ph * 0.30), "16+", font=sans_b(30),
           fill=(163, 18, 18))
    d.text((px + pw / 2 - 22, py + ph * 0.55), "UNDER", font=sans_b(13),
           fill=(60, 60, 60))


def scene_dam(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(186, 205, 214))
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(84, 132, 158))
    d.polygon([(x, y + h * 0.52), (x + w, y + h * 0.52),
               (x + w, y + h * 0.72), (x, y + h * 0.72)], fill=(140, 140, 134))
    for i in range(4):
        cx = x + w * (0.16 + i * 0.22)
        d.rectangle([cx, y + h * 0.72, cx + 12, y + h * 0.92], fill=(220, 228, 232))
    d.rectangle([x, y + h * 0.30, x + w * 0.30, y + h * 0.52], fill=(120, 128, 130))
    d.rectangle([x + w * 0.70, y + h * 0.24, x + w, y + h * 0.52],
                fill=(120, 128, 130))


# ---------------- page ----------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36                      # margin
    X1 = W - M

    # ---- masthead ----
    d.text((W / 2, 16), "THE WORLD IN ONE PAGE", font=sans_b(20),
           fill=RED, anchor="ma")
    d.text((W / 2, 44), "THE WORLD", font=serif_b(72), fill=INK, anchor="ma")
    rule(d, M, 122, X1, 3)
    d.text((M, 130), "SUNDAY, 6 DECEMBER 2026", font=sans_b(21), fill=INK)
    d.text((X1, 130), "ONE DAY  ·  ONE PAGE", font=sans_b(21), fill=GREY,
           anchor="ra")
    rule(d, M, 160, X1, 1)

    # ---- lead story: Reko Diq ----
    ly = 176
    scene_mine(d, M, ly, 372, 252)
    tx = M + 392
    kicker(d, tx, ly + 2, "PAKISTAN  ·  LEAD STORY")
    y = ly + 30
    y = para(d, tx, y, "Gunmen storm Reko Diq mine;",
             serif_b(40), X1 - tx, 44)
    y = para(d, tx, y - 6, "8 hostages killed", serif_b(40), X1 - tx, 44)
    y += 6
    y = para(d, tx, y,
             "Militants attacked the Reko Diq copper-and-gold mine in "
             "Balochistan. Eight hostages were killed — one Australian, "
             "two South Africans and five Pakistanis — and more than "
             "1,000 workers were rescued.",
             sans(20), X1 - tx, 27, max_lines=4)
    y += 4
    d.text((tx, y), "Sources: BBC News, Reuters  ·  6 Dec 2026",
           font=sans(15), fill=GREY)
    rule(d, M, 440, X1, 2)

    # ---- row of three medium cards ----
    cards = [
        ("GAZA", "Israel says Hamas military chief killed in Gaza strike",
         "Israel says the head of Hamas's military wing was killed "
         "overnight; four more died in a Gaza City strike.",
         "BBC News  ·  6 Dec 2026", scene_gaza),
        ("STRAIT OF HORMUZ", "Five tankers ablaze in the Strait of Hormuz, Iran claims",
         "Iran claims five tankers caught fire in the strait; an Indian "
         "tanker with 33 aboard was hit, none hurt.",
         "Al Jazeera, Reuters  ·  6 Dec 2026", scene_hormuz),
        ("UNITED STATES", "Fort Hood gunman executed by firing squad",
         "Nidal Hasan, the 2009 Fort Hood gunman, was executed in Texas — "
         "the first U.S. military execution since 1961.",
         "NY Times, BBC News  ·  6 Dec 2026", scene_flag),
    ]
    cw = (W - 2 * M - 2 * 20) / 3
    cy = 452
    ch = 246
    for i, (kick, head, body, src, scene) in enumerate(cards):
        cx = M + i * (cw + 20)
        d.rectangle([cx, cy, cx + cw, cy + ch], outline=BORDER, width=1,
                    fill=CARD)
        scene(d, cx + 1, cy + 1, cw - 2, 84)
        yy = cy + 96
        kicker(d, cx + 12, yy, kick, size=14)
        yy += 20
        yy = para(d, cx + 12, yy, head, serif_b(22), cw - 24, 26,
                  max_lines=2)
        yy += 2
        yy = para(d, cx + 12, yy, body, sans(15), cw - 24, 19, max_lines=3)
        d.text((cx + 12, cy + ch - 22), src, font=sans(12), fill=GREY)

    # ---- row of three small cards ----
    small = [
        ("WASHINGTON", "Schumer to retire in 2028",
         "The Senate's top Democrat will not seek another term in 2028.",
         "NY Times  ·  6 Dec 2026", scene_capitol),
        ("AUSTRALIA", "Teen social-media ban hit 1.5m accounts",
         "Meta removed 1.5m accounts in year one of the under-16s ban.",
         "Reuters  ·  6 Dec 2026", scene_phone),
        ("UKRAINE", "12 killed as Russia hits Ukraine; dam targeted",
         "Russian attacks killed 12; the Kaniv dam on the Dnieper was hit.",
         "Le Monde, Reuters  ·  6 Dec 2026", scene_dam),
    ]
    sy = 710
    sh = 162
    for i, (kick, head, body, src, scene) in enumerate(small):
        cx = M + i * (cw + 20)
        d.rectangle([cx, sy, cx + cw, sy + sh], outline=BORDER, width=1,
                    fill=CARD)
        scene(d, cx + 1, sy + 1, 108, sh - 2)
        tx2 = cx + 120
        yy = sy + 10
        kicker(d, tx2, yy, kick, size=13)
        yy += 18
        yy = para(d, tx2, yy, head, serif_b(20), cx + cw - 12 - tx2, 23,
                  max_lines=2)
        yy += 2
        yy = para(d, tx2, yy, body, sans(14), cx + cw - 12 - tx2, 18,
                  max_lines=4)
        d.text((tx2, sy + sh - 20), src, font=sans(11), fill=GREY)

    # ---- also today ----
    ay = 884
    rule(d, M, ay, X1, 2)
    d.text((M, ay + 10), "ALSO TODAY", font=sans_b(16), fill=RED)
    briefs_l = [
        "ECUADOR — Floods kill 1, leave 3 missing as El Niño rains grow.",
        "SENEGAL — President visits families after ~200 die at sea.",
        "LEBANON — Hezbollah launches a campaign to defend itself.",
    ]
    briefs_r = [
        "ENGLISH CHANNEL — Three migrants dead in two days.",
        "VENEZUELA — Machado convoy stoned; no one hurt.",
        "MH370 — Search for the missing plane resumes.",
    ]
    yy = ay + 34
    for b in briefs_l:
        d.text((M, yy), "•  " + b, font=sans(14), fill=INK)
        yy += 19
    yy = ay + 34
    for b in briefs_r:
        d.text((W / 2 + 6, yy), "•  " + b, font=sans(14), fill=INK)
        yy += 19

    # ---- footer ----
    rule(d, M, 984, X1, 1)
    d.text((M, 990),
           "Sources: BBC News · Reuters · The New York Times · Al Jazeera · Le Monde — 6 December 2026",
           font=sans(13), fill=GREY)
    d.text((X1, 990), "All events of Sunday 6 Dec 2026", font=sans(13),
           fill=GREY, anchor="ra")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {os.path.getsize(out)} bytes, {img.size}")


if __name__ == "__main__":
    build()
