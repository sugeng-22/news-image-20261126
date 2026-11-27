#!/usr/bin/env python3
"""Render the news infographic for Thursday 26 November 2026.

Deterministic, standard library + Pillow only, no network. Reads the
bundled hero illustration (hero.png, an AI-generated flat illustration
with no text) and composes the full 1024x1024 infographic: header with
the date, the hero banner, six story rows with drawn pictograms, and an
"Also today" footer. Run: python3 generate.py -> writes entry.png next
to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

NAVY = (11, 26, 48)
NAVY_DARK = (8, 19, 36)
GOLD = (232, 185, 74)
TEAL = (31, 168, 160)
WHITE = (245, 247, 250)
GREY = (199, 210, 224)
INK = (11, 26, 48)


def font(name, size):
    """Resolve a TrueType font, trying DejaVu then Liberation then Noto."""
    bases = [
        "/usr/share/fonts/truetype/dejavu/",
        "/usr/share/fonts/truetype/liberation/",
        "/usr/share/fonts/truetype/noto/",
    ]
    for base in bases:
        path = os.path.join(base, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_KICKER = lambda s: font("DejaVuSans-Bold.ttf", s)
F_TITLE = lambda s: font("DejaVuSans-Bold.ttf", s)
F_TAG = lambda s: font("DejaVuSans-Bold.ttf", s)
F_HEAD = lambda s: font("DejaVuSans-Bold.ttf", s)
F_BODY = lambda s: font("DejaVuSans.ttf", s)

STORIES = [
    {
        "tag": "WASHINGTON  ·  TRADE",
        "head": "US proposes tariffs on 14 trade partners",
        "body": "Washington cites excess capacity; China and the EU push back.",
        "icon": "percent",
        "accent": GOLD,
    },
    {
        "tag": "UNITED STATES  ·  WEATHER",
        "head": "Storm leaves 900,000 without power",
        "body": "Holiday travel chaos as the Macy's Thanksgiving Parade is postponed.",
        "icon": "storm",
        "accent": TEAL,
    },
    {
        "tag": "RIYADH  ·  MIDDLE EAST",
        "head": "Houthis strike Saudi Red Sea port",
        "body": "Coalition intercepts drones near Jeddah and missiles over Riyadh.",
        "icon": "drone",
        "accent": GOLD,
    },
    {
        "tag": "NEW YORK  ·  MARKETS",
        "head": "Dow tops 50,000 for the first time",
        "body": "Blue chips hit the milestone even as Nvidia-led tech stocks retreat.",
        "icon": "chart",
        "accent": TEAL,
    },
    {
        "tag": "MIAMI  ·  AVIATION",
        "head": "FedEx jet overruns Miami runway",
        "body": "FAA issues a ground stop; all but one runway closed after the overrun.",
        "icon": "plane",
        "accent": GOLD,
    },
    {
        "tag": "SHOW  ·  THANKSGIVING",
        "head": "Rocker the coonhound wins the dog show",
        "body": "Best in Show at the National Dog Show, the Thanksgiving Day classic.",
        "icon": "paw",
        "accent": TEAL,
    },
]

ALSO_TODAY = [
    "Judges urge dropping key Netanyahu charges  ·  Ebola passes 12,000 cases in DR Congo",
    "Wildfires raze homes on Australian island  ·  Huawei found guilty in US court",
]


def draw_spaced(draw, xy, text, fnt, fill, spacing=4):
    """Draw text with letter spacing (for the kicker line)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


def truncate(draw, text, fnt, max_w):
    """Shorten text with an ellipsis so it fits max_w pixels."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def icon_drone(d, x, y, s, fg):
    # Quadcopter: central body, four arms, rotor discs.
    d.rounded_rectangle([x + 22, y + 24, x + 38, y + 38], radius=4, fill=fg)
    for (cx, cy) in ((14, 14), (46, 14), (14, 48), (46, 48)):
        d.line([(x + 30, y + 31), (x + cx, y + cy)], fill=fg, width=3)
        d.ellipse([x + cx - 8, y + cy - 3, x + cx + 8, y + cy + 3], fill=fg)


def icon_percent(d, x, y, s, fg):
    fnt = font("DejaVuSans-Bold.ttf", 38)
    tw = d.textlength("%", font=fnt)
    d.text((x + 30 - tw / 2, y + 8), "%", font=fnt, fill=fg)


def icon_storm(d, x, y, s, fg):
    # Cloud with a lightning bolt.
    d.ellipse([x + 10, y + 14, x + 30, y + 32], fill=fg)
    d.ellipse([x + 22, y + 8, x + 44, y + 30], fill=fg)
    d.ellipse([x + 34, y + 16, x + 52, y + 32], fill=fg)
    d.rectangle([x + 12, y + 24, x + 50, y + 32], fill=fg)
    d.polygon([(x + 32, y + 32), (x + 22, y + 48), (x + 29, y + 48),
               (x + 26, y + 56), (x + 40, y + 40), (x + 33, y + 40)],
              fill=NAVY_DARK)


def icon_chart(d, x, y, s, fg):
    for bx, bh in ((12, 14), (24, 22), (36, 30)):
        d.rectangle([x + bx, y + 52 - bh, x + bx + 8, y + 52], fill=fg)
    d.line([(x + 10, y + 34), (x + 26, y + 22), (x + 34, y + 28),
            (x + 50, y + 12)], fill=fg, width=4)
    d.polygon([(x + 50, y + 12), (x + 41, y + 13), (x + 48, y + 20)],
              fill=fg)


def icon_plane(d, x, y, s, fg):
    # Simple side silhouette of a jet.
    d.polygon([(x + 6, y + 34), (x + 40, y + 30), (x + 54, y + 32),
               (x + 54, y + 36), (x + 40, y + 38), (x + 6, y + 38)],
              fill=fg)
    d.polygon([(x + 10, y + 34), (x + 16, y + 22), (x + 22, y + 22),
               (x + 20, y + 33)], fill=fg)
    d.polygon([(x + 28, y + 37), (x + 36, y + 48), (x + 42, y + 48),
               (x + 36, y + 37)], fill=fg)


def icon_paw(d, x, y, s, fg):
    d.ellipse([x + 18, y + 32, x + 44, y + 54], fill=fg)
    for (cx, cy, r) in ((12, 26, 6), (24, 18, 6), (37, 18, 6), (48, 27, 6)):
        d.ellipse([x + cx - r, y + cy - r - 2, x + cx + r, y + cy + r + 2],
                  fill=fg)


def icon_trophy(d, x, y, s, fg):
    d.pieslice([x + 14, y + 8, x + 46, y + 38], 0, 180, fill=fg)
    d.rectangle([x + 14, y + 8, x + 46, y + 20], fill=fg)
    d.arc([x + 6, y + 12, x + 18, y + 30], 90, 270, fill=fg, width=4)
    d.arc([x + 42, y + 12, x + 54, y + 30], 270, 90, fill=fg, width=4)
    d.rectangle([x + 27, y + 38, x + 33, y + 48], fill=fg)
    d.rectangle([x + 20, y + 48, x + 40, y + 54], fill=fg)


ICONS = {
    "percent": icon_percent,
    "storm": icon_storm,
    "drone": icon_drone,
    "chart": icon_chart,
    "plane": icon_plane,
    "paw": icon_paw,
    "trophy": icon_trophy,
}


def hero_band(img, x, y, w, h):
    """Centre-crop the hero art to the banner box, keeping the globe."""
    art = Image.open(os.path.join(HERE, "hero.png")).convert("RGB")
    # Scale so the width matches, then take a band centred on the globe.
    scaled = art.resize((w, int(art.height * w / art.width)), Image.LANCZOS)
    globe_cy = int(scaled.height * 0.48)
    top = max(0, min(scaled.height - h, globe_cy - h // 2))
    band = scaled.crop((0, top, w, top + h))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w, h], radius=18, fill=255)
    img.paste(band, (x, y), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], radius=18,
                        outline=GOLD, width=2)


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # Header
    draw_spaced(d, (48, 26), "THE WORLD IN ONE DAY", F_KICKER(27), GOLD, 5)
    d.text((48, 58), "Thursday, 26 November 2026",
           font=F_TITLE(50), fill=WHITE)
    d.line([(48, 122), (976, 122)], fill=GOLD, width=3)

    # Hero banner
    hero_band(img, 48, 136, 928, 272)
    d = ImageDraw.Draw(img)

    # Story rows
    y = 428
    row_h, gap = 74, 6
    for story in STORIES:
        # Icon chip
        d.rounded_rectangle([48, y, 108, y + 60], radius=14,
                            fill=story["accent"])
        ICONS[story["icon"]](d, 48, y, 60, INK)
        tx = 128
        d.text((tx, y - 1), story["tag"], font=F_TAG(19), fill=GOLD)
        d.text((tx, y + 21), story["head"], font=F_HEAD(29), fill=WHITE)
        body = truncate(d, story["body"], F_BODY(21), 976 - tx)
        d.text((tx, y + 51), body, font=F_BODY(21), fill=GREY)
        y += row_h + gap

    # Footer
    d.line([(48, 916), (976, 916)], fill=(38, 58, 86), width=2)
    d.text((48, 928), "ALSO TODAY", font=F_TAG(19), fill=GOLD)
    d.text((48, 952), truncate(d, ALSO_TODAY[0], F_BODY(20), 928),
           font=F_BODY(20), fill=GREY)
    d.text((48, 978), truncate(d, ALSO_TODAY[1], F_BODY(20), 928),
           font=F_BODY(20), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
