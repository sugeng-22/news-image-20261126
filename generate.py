#!/usr/bin/env python3
"""Draw the 26 November 2026 edition of the one-page world briefing.

Layout, top to bottom: a gold-ruled masthead carrying the date, the
bundled hero illustration in a rounded banner, six story rows with
pictogram chips, and an "Also today" footer. Pillow only, no network,
no randomness — the same inputs always produce the same entry.png.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CANVAS = 1024
EDGE = 48

# Colours of the sheet.
PAPER = (11, 26, 48)
SHADE = (8, 19, 36)
GOLD = (232, 185, 74)
TEAL = (31, 168, 160)
BRIGHT = (245, 247, 250)
SOFT = (199, 210, 224)
CHIP_INK = (11, 26, 48)
RULE = (38, 58, 86)

BOLD_NAME = "DejaVuSans-Bold.ttf"
PLAIN_NAME = "DejaVuSans.ttf"
FONT_HUNT = (
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/truetype/liberation/",
    "/usr/share/fonts/truetype/noto/",
)


def get_font(bold, size):
    name = BOLD_NAME if bold else PLAIN_NAME
    for folder in FONT_HUNT:
        path = os.path.join(folder, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def track_out(draw, xy, text, font, fill, gap=5):
    """Draw text with extra space between the letters (for kickers)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + gap


def clip_to(draw, text, font, max_width):
    """Shorten text with an ellipsis until it fits max_width."""
    if draw.textlength(text, font=font) <= max_width:
        return text
    cut = text
    while cut and draw.textlength(cut + "…", font=font) > max_width:
        cut = cut[:-1]
    return cut + "…"


# (kicker, headline, one-line summary, pictogram, chip colour)
STORIES = [
    ("WASHINGTON  ·  TRADE",
     "US proposes tariffs on 14 trade partners",
     "Washington cites excess capacity; China and the EU push back.",
     "percent", GOLD),
    ("UNITED STATES  ·  WEATHER",
     "Storm leaves 900,000 without power",
     "Holiday travel chaos as the Macy's Thanksgiving Parade is postponed.",
     "storm", TEAL),
    ("RIYADH  ·  MIDDLE EAST",
     "Houthis strike Saudi Red Sea port",
     "Coalition intercepts drones near Jeddah and missiles over Riyadh.",
     "quadcopter", GOLD),
    ("NEW YORK  ·  MARKETS",
     "Dow tops 50,000 for the first time",
     "Blue chips hit the milestone even as Nvidia-led tech stocks retreat.",
     "chart", TEAL),
    ("MIAMI  ·  AVIATION",
     "FedEx jet overruns Miami runway",
     "FAA issues a ground stop; all but one runway closed after the overrun.",
     "plane", GOLD),
    ("SHOW  ·  THANKSGIVING",
     "Rocker the coonhound wins the dog show",
     "Best in Show at the National Dog Show, the Thanksgiving Day classic.",
     "paw", TEAL),
]

FOOTER = (
    "Judges urge dropping key Netanyahu charges  ·  Ebola passes 12,000 cases in DR Congo",
    "Wildfires raze homes on Australian island  ·  Huawei found guilty in US court",
)


def pictogram(draw, kind, ox, oy, ink):
    """One 60x60 glyph drawn inside the chip whose corner is (ox, oy)."""
    if kind == "percent":
        fnt = get_font(True, 38)
        w = draw.textlength("%", font=fnt)
        draw.text((ox + 30 - w / 2, oy + 8), "%", font=fnt, fill=ink)
    elif kind == "storm":
        draw.ellipse([ox + 10, oy + 14, ox + 30, oy + 32], fill=ink)
        draw.ellipse([ox + 22, oy + 8, ox + 44, oy + 30], fill=ink)
        draw.ellipse([ox + 34, oy + 16, ox + 52, oy + 32], fill=ink)
        draw.rectangle([ox + 12, oy + 24, ox + 50, oy + 32], fill=ink)
        draw.polygon([(ox + 32, oy + 32), (ox + 22, oy + 48),
                      (ox + 29, oy + 48), (ox + 26, oy + 56),
                      (ox + 40, oy + 40), (ox + 33, oy + 40)], fill=SHADE)
    elif kind == "quadcopter":
        draw.rounded_rectangle([ox + 22, oy + 24, ox + 38, oy + 38],
                               radius=4, fill=ink)
        draw.ellipse([ox + 27, oy + 36, ox + 33, oy + 42], fill=ink)
        for cx, cy in ((14, 14), (46, 14), (14, 48), (46, 48)):
            draw.line([(ox + 30, oy + 31), (ox + cx, oy + cy)],
                      fill=ink, width=3)
            draw.ellipse([ox + cx - 8, oy + cy - 3,
                          ox + cx + 8, oy + cy + 3], fill=ink)
    elif kind == "chart":
        for bx, bh in ((12, 14), (24, 22), (36, 30)):
            draw.rectangle([ox + bx, oy + 52 - bh, ox + bx + 8, oy + 52],
                           fill=ink)
        draw.line([(ox + 10, oy + 34), (ox + 26, oy + 22),
                   (ox + 34, oy + 28), (ox + 50, oy + 12)], fill=ink,
                  width=4)
        draw.polygon([(ox + 50, oy + 12), (ox + 41, oy + 13),
                      (ox + 48, oy + 20)], fill=ink)
    elif kind == "plane":
        # Side silhouette of a cargo jet in level flight.
        draw.polygon([(ox + 6, oy + 34), (ox + 40, oy + 30),
                      (ox + 54, oy + 32), (ox + 54, oy + 36),
                      (ox + 40, oy + 38), (ox + 6, oy + 38)], fill=ink)
        draw.polygon([(ox + 10, oy + 34), (ox + 16, oy + 22),
                      (ox + 22, oy + 22), (ox + 20, oy + 33)], fill=ink)
        draw.polygon([(ox + 28, oy + 37), (ox + 36, oy + 48),
                      (ox + 42, oy + 48), (ox + 36, oy + 37)], fill=ink)
    elif kind == "paw":
        draw.ellipse([ox + 18, oy + 32, ox + 44, oy + 54], fill=ink)
        for cx, cy, r in ((12, 26, 6), (24, 18, 6), (37, 18, 6),
                          (48, 27, 6)):
            draw.ellipse([ox + cx - r, oy + cy - r - 2,
                          ox + cx + r, oy + cy + r + 2], fill=ink)


def hero_banner(sheet, box):
    """Fit the bundled hero art into the banner, centred vertically."""
    x, y, w, h = box
    art = Image.open(os.path.join(HERE, "hero.png")).convert("RGB")
    resized = art.resize((w, round(art.height * w / art.width)),
                         Image.LANCZOS)
    mid = round(resized.height * 0.48)
    start = min(max(mid - h // 2, 0), resized.height - h)
    view = resized.crop((0, start, w, start + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=18,
                                           fill=255)
    sheet.paste(view, (x, y), mask)
    ImageDraw.Draw(sheet).rounded_rectangle([x, y, x + w, y + h],
                                            radius=18, outline=GOLD,
                                            width=2)


def build():
    sheet = Image.new("RGB", (CANVAS, CANVAS), PAPER)
    pen = ImageDraw.Draw(sheet)

    # Masthead
    track_out(pen, (EDGE, 26), "THE WORLD IN ONE DAY",
              get_font(True, 27), GOLD)
    pen.text((EDGE, 58), "Thursday, 26 November 2026",
             font=get_font(True, 50), fill=BRIGHT)
    pen.line([(EDGE, 122), (CANVAS - EDGE, 122)], fill=GOLD, width=3)

    hero_banner(sheet, (EDGE, 136, CANVAS - 2 * EDGE, 272))
    pen = ImageDraw.Draw(sheet)

    # Story rows
    kicker_f = get_font(True, 19)
    head_f = get_font(True, 29)
    body_f = get_font(False, 21)
    y = 428
    for kicker, headline, summary, icon, chip in STORIES:
        pen.rounded_rectangle([EDGE, y, EDGE + 60, y + 60], radius=14,
                              fill=chip)
        pictogram(pen, icon, EDGE, y, CHIP_INK)
        tx = EDGE + 80
        pen.text((tx, y - 1), kicker, font=kicker_f, fill=GOLD)
        pen.text((tx, y + 21), headline, font=head_f, fill=BRIGHT)
        pen.text((tx, y + 51),
                 clip_to(pen, summary, body_f, CANVAS - EDGE - tx),
                 font=body_f, fill=SOFT)
        y += 80

    # Footer
    pen.line([(EDGE, 916), (CANVAS - EDGE, 916)], fill=RULE, width=2)
    pen.text((EDGE, 928), "ALSO TODAY", font=kicker_f, fill=GOLD)
    foot_f = get_font(False, 20)
    for i, line in enumerate(FOOTER):
        pen.text((EDGE, 952 + 26 * i),
                 clip_to(pen, line, foot_f, CANVAS - 2 * EDGE),
                 font=foot_f, fill=SOFT)

    out = os.path.join(HERE, "entry.png")
    sheet.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build()
