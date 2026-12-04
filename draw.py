#!/usr/bin/env python3
"""News image v6 — draw.py (worker A: skeleton + helpers + header + timeline).

Canvas 1024x1024, PIL only, deterministic (no random, no network, no clock).
Output: argv[1] or MAKEFUN_OUTPUT_DIR/entry.png or ./entry.png.
Contract: LAYOUT-V6.md — coordinates / colours / copy copied verbatim.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (248, 246, 240)
HEADER = (18, 32, 62)
GOLD = (255, 210, 63)
CARD = (255, 255, 255)
CARD_EDGE = (210, 205, 195)
INK = (25, 25, 25)
SUB = (70, 70, 70)
FOOT = (120, 115, 105)
CONFIRMED = (18, 120, 90)
REPORTED = (180, 110, 20)
WHY_PURPLE = (110, 60, 140)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

REGION_COLORS = {
    "EUROPE": (18, 32, 62),
    "EAST ASIA": (178, 34, 34),
    "SOUTH ASIA": (204, 120, 0),
    "PACIFIC": (0, 130, 150),
    "MIDDLE EAST": (120, 70, 10),
    "LEBANON": (110, 60, 140),
    "WEST AFRICA": (160, 120, 0),
    "CENTRAL AFRICA": (40, 120, 60),
    "NORTH AMERICA": (40, 80, 180),
    "CANADA": (200, 50, 80),
    "TECH": (80, 80, 80),
    "SPACE": (60, 40, 110),
    "CLIMATE": (20, 120, 100),
    "CULTURE": (190, 60, 140),
}


def F(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def wrap(text, font, max_w):
    """Greedy wrap by measured width; returns list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def trunc(text, font, max_w):
    """Truncate to one line with trailing ellipsis if too wide."""
    if font.getlength(text) <= max_w:
        return text
    ell = "…"
    while text and font.getlength(text + ell) > max_w:
        text = text[:-1]
    return text + ell


def tag_chip(d, x, y, status):
    """Status badge: rounded rect + white bold text, width measured from text.
    (x, y) is the top-left of the chip; returns chip width."""
    color = CONFIRMED if status == "CONFIRMED" else REPORTED
    font = F(9, True)
    tw = font.getlength(status)
    w = int(tw) + 12
    h = 15
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=color)
    d.text((x + 6, y + 2), status, font=font, fill=(255, 255, 255))
    return w


def eyebrow(d, x, y, region, stamp):
    """Region eyebrow: region name in region colour (bold) + ' · ' + stamp."""
    color = REGION_COLORS.get(region, SUB)
    font_b = F(9, True)
    font_r = F(9)
    d.text((x, y), region, font=font_b, fill=color)
    rx = x + font_b.getlength(region)
    d.text((rx, y), " · " + stamp, font=font_r, fill=SUB)


def draw_header(d):
    d.rectangle([0, 0, W, 92], fill=HEADER)
    d.text((24, 10), "THE WORLD IN ONE DAY", font=F(36, True), fill=(255, 255, 255))
    date = "Thursday 3 December 2026"
    d.text((1000 - F(14, True).getlength(date), 16), date,
           font=F(14, True), fill=(255, 255, 255))
    d.text((24, 58),
           "32 stories, 12 regions — Kyiv counts 25 dead, Kim ends Beijing visit, November breaks 2°C",
           font=F(14, True), fill=GOLD)


def draw_timeline(d):
    # "ALL TIMES UTC" top-right
    label = "ALL TIMES UTC"
    d.text((1000 - F(10).getlength(label), 100), label, font=F(10), fill=SUB)
    # axis line
    d.line([(24, 114), (1000, 114)], fill=(190, 185, 175), width=2)
    # 5 time dots + labels (24:00 label clamped so it never leaves the canvas)
    times = [(24, "00:00"), (268, "06:00"), (512, "12:00"),
             (756, "18:00"), (1000, "24:00 UTC")]
    font_t = F(11)
    for cx, t in times:
        d.ellipse([cx - 5, 109, cx + 5, 119], fill=HEADER)
        tw = font_t.getlength(t)
        tx = cx - tw / 2
        tx = max(24, min(tx, 1000 - tw))
        d.text((tx, 122), t, font=font_t, fill=INK)
    # 4 event gold dots + labels above the line, clamped at the edges
    events = [(45, "KYIV STRIKES"), (146, "KIM HEADS HOME"),
              (634, "HUANG HEARING"), (847, "CLIPPER FLYBY")]
    font_e = F(9, True)
    for cx, t in events:
        d.ellipse([cx - 6, 108, cx + 6, 120], fill=GOLD,
                  outline=(146, 100, 0), width=1)
        tw = font_e.getlength(t)
        tx = cx - tw / 2
        tx = max(24, min(tx, 1000 - tw))
        d.text((tx, 100), t, font=font_e, fill=(146, 100, 0))


# ---------------------------------------------------------------- big scenes
# Each scene_xxx(d, x, y, w, h) draws only inside its rect, 15-40 calls,
# layered + >=3 recognisable elements + detail lines + atmosphere.

def scene_kyiv(d, x, y, w, h):
    # Layer 1: night sky, deep navy top -> lighter band -> orange horizon glow
    d.rectangle([x, y, x + w, y + 52], fill=(12, 20, 50))
    d.rectangle([x, y + 52, x + w, y + 72], fill=(28, 44, 88))
    d.rectangle([x, y + 72, x + w, y + 84], fill=(150, 70, 30))
    d.rectangle([x, y + 84, x + w, y + h], fill=(255, 150, 60))
    # glow halo above the horizon fire
    d.ellipse([x + 118, y + 44, x + 232, y + 92], fill=(255, 170, 80))
    # Layer 2: skyline silhouette, 4 buildings of different heights
    d.rectangle([x + 8, y + 48, x + 48, y + h], fill=(10, 14, 30))
    d.rectangle([x + 56, y + 34, x + 96, y + h], fill=(14, 18, 36))
    d.rectangle([x + 104, y + 56, x + 150, y + h], fill=(10, 14, 30))
    d.rectangle([x + 240, y + 44, x + 288, y + h], fill=(14, 18, 36))
    d.rectangle([x + 296, y + 62, x + w - 6, y + h], fill=(10, 14, 30))
    # lit windows: small warm squares on the two tall buildings
    for wx, wy in [(64, 42), (78, 52), (64, 64), (88, 70), (248, 52),
                   (262, 62), (276, 74), (248, 78), (16, 56), (30, 68)]:
        d.rectangle([x + wx, y + wy, x + wx + 5, y + wy + 6], fill=(255, 205, 90))
    # Layer 3: two drone silhouettes (body + rotor lines)
    d.polygon([(x + 170, y + 18), (x + 190, y + 14), (x + 196, y + 20),
               (x + 176, y + 24)], fill=(5, 5, 12))
    d.line([(x + 164, y + 14), (x + 198, y + 12)], fill=(200, 200, 210), width=1)
    d.line([(x + 168, y + 26), (x + 194, y + 28)], fill=(200, 200, 210), width=1)
    d.polygon([(x + 250, y + 30), (x + 266, y + 27), (x + 270, y + 32),
               (x + 254, y + 35)], fill=(5, 5, 12))
    d.line([(x + 246, y + 27), (x + 272, y + 25)], fill=(200, 200, 210), width=1)
    # Layer 4: two smoke columns, layered grey with pale edges
    d.polygon([(x + 108, y + 78), (x + 118, y + 30), (x + 132, y + 30),
               (x + 138, y + 78)], fill=(90, 90, 100))
    d.polygon([(x + 114, y + 78), (x + 120, y + 38), (x + 128, y + 38),
               (x + 132, y + 78)], fill=(150, 150, 160))
    d.polygon([(x + 216, y + 80), (x + 224, y + 44), (x + 236, y + 44),
               (x + 240, y + 80)], fill=(90, 90, 100))
    d.polygon([(x + 221, y + 80), (x + 226, y + 50), (x + 233, y + 50),
               (x + 235, y + 80)], fill=(160, 160, 170))
    # flames: two-layer orange/yellow at the base of the middle building
    d.polygon([(x + 150, y + h), (x + 162, y + 66), (x + 176, y + h)],
              fill=(230, 90, 20))
    d.polygon([(x + 156, y + h), (x + 164, y + 76), (x + 172, y + h)],
              fill=(255, 210, 60))
    d.polygon([(x + 196, y + h), (x + 204, y + 76), (x + 214, y + h)],
              fill=(230, 90, 20))
    # searchlight beam: pale diagonal beam + glow at its base
    d.polygon([(x + 290, y + h), (x + 296, y + h), (x + 315, y + 8),
               (x + 311, y + 6)], fill=(255, 240, 170))
    d.ellipse([x + 284, y + 90, x + 300, y + h], fill=(255, 240, 170))


def scene_train(d, x, y, w, h):
    # Layer 1: sky band, sun + clouds
    d.rectangle([x, y, x + w, y + 58], fill=(185, 218, 238))
    d.ellipse([x + 268, y + 8, x + 296, y + 36], fill=(255, 214, 90))
    for sx, sy in [(272, 6), (292, 6), (282, 2), (268, 20), (294, 20)]:
        d.line([(x + sx, y + sy), (x + sx + 6, y + sy + 6)],
               fill=(255, 214, 90), width=2)
    d.ellipse([x + 24, y + 10, x + 66, y + 26], fill=(255, 255, 255))
    d.ellipse([x + 48, y + 6, x + 92, y + 22], fill=(255, 255, 255))
    d.ellipse([x + 150, y + 16, x + 186, y + 28], fill=(245, 248, 250))
    # Layer 2: two mountain layers
    d.polygon([(x, y + 58), (x + 70, y + 18), (x + 140, y + 58)],
              fill=(70, 120, 80))
    d.polygon([(x + 110, y + 58), (x + 200, y + 12), (x + 290, y + 58)],
              fill=(70, 120, 80))
    d.polygon([(x + 40, y + 58), (x + 150, y + 34), (x + 260, y + 58)],
              fill=(120, 170, 110))
    d.polygon([(x + 230, y + 58), (x + 300, y + 30), (x + w, y + 58)],
              fill=(120, 170, 110))
    # snow caps on the two peaks
    d.polygon([(x + 62, y + 24), (x + 70, y + 18), (x + 78, y + 24),
               (x + 70, y + 28)], fill=(255, 255, 255))
    d.polygon([(x + 192, y + 18), (x + 200, y + 12), (x + 208, y + 18),
               (x + 200, y + 22)], fill=(255, 255, 255))
    # Layer 3: green 3-carriage train with windows, roof line, wheels
    ty = y + 58
    for i in range(3):
        cx0 = x + 30 + i * 92
        d.rectangle([cx0, ty, cx0 + 86, ty + 20], fill=(28, 110, 60))
        d.rectangle([cx0, ty, cx0 + 86, ty + 4], fill=(20, 80, 44))
        for j in range(4):
            d.rectangle([cx0 + 8 + j * 20, ty + 7, cx0 + 20 + j * 20, ty + 15],
                        fill=(210, 235, 245))
        d.line([(cx0, ty + 20), (cx0 + 86, ty + 20)], fill=(20, 80, 44), width=1)
    for wx in [44, 74, 136, 166, 228, 258]:
        d.ellipse([x + wx, ty + 20, x + wx + 8, ty + 28], fill=(30, 30, 30))
    # Layer 4: two small flags on poles above the train
    d.line([(x + 52, ty - 16), (x + 52, ty)], fill=(60, 60, 60), width=2)
    d.polygon([(x + 52, ty - 16), (x + 68, ty - 12), (x + 52, ty - 8)],
              fill=(200, 30, 30))
    d.line([(x + 268, ty - 16), (x + 268, ty)], fill=(60, 60, 60), width=2)
    d.polygon([(x + 268, ty - 16), (x + 284, ty - 12), (x + 268, ty - 8)],
              fill=(40, 80, 180))
    # Layer 5: rails (two parallel lines + sleepers) and grass foreground
    d.line([(x, ty + 32), (x + w, ty + 32)], fill=(90, 90, 90), width=2)
    d.line([(x, ty + 38), (x + w, ty + 38)], fill=(90, 90, 90), width=2)
    for sx in range(6, w, 18):
        d.line([(x + sx, ty + 30), (x + sx, ty + 40)], fill=(120, 110, 95), width=2)
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 160, 80))
    for gx in (14, 60, 120, 190, 250, 300):
        d.line([(x + gx, y + h - 10), (x + gx + 3, y + h - 3)],
               fill=(60, 120, 55), width=1)


def scene_climate(d, x, y, w, h):
    # Layer 1: pale panel + horizontal gridlines
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 244))
    for gy in (18, 38, 58, 78):
        d.line([(x + 10, y + gy), (x + w - 44, y + gy)], fill=(205, 210, 218), width=1)
    # Layer 2: 7 rising bars, grey-blue; tallest (2.05C) red highlight
    heights = [18, 24, 30, 36, 44, 52, 66]
    base = y + h - 16
    for i, bh in enumerate(heights):
        bx0 = x + 16 + i * 34
        color = (200, 45, 45) if i == 6 else (95, 135, 185)
        d.rectangle([bx0, base - bh, bx0 + 22, base], fill=color)
        d.line([(bx0, base - bh), (bx0 + 22, base - bh)], fill=(40, 60, 90), width=1)
        # value dot on each bar top
        d.ellipse([bx0 + 8, base - bh - 5, bx0 + 14, base - bh + 1],
                  fill=(40, 60, 90))
    # 2C red dashed line across, with label
    dash_y = y + 26
    for dx in range(10, w - 44, 12):
        d.line([(x + dx, dash_y), (x + dx + 7, dash_y)], fill=(200, 45, 45), width=2)
    d.text((x + w - 40, dash_y - 12), "2°C", font=F(10, True), fill=(200, 45, 45))
    # "2.05°C" label above the red bar
    d.text((x + 16 + 6 * 34 - 4, base - 66 - 16), "2.05°C",
           font=F(10, True), fill=(200, 45, 45))
    # year ticks under the bars
    for i, yr in enumerate(["2020", "2021", "2022", "2023", "2024", "2025", "2026"]):
        d.text((x + 16 + i * 34, base + 3), yr, font=F(8), fill=SUB)
    # Layer 3: thermometer icon, top-right
    tx, ty = x + w - 34, y + 8
    d.ellipse([tx - 3, ty + 22, tx + 11, ty + 36], fill=(200, 45, 45))
    d.rectangle([tx, ty, tx + 8, ty + 26], fill=(220, 225, 230),
                outline=(120, 120, 120))
    d.rectangle([tx + 2, ty + 10, tx + 6, ty + 28], fill=(200, 45, 45))
    d.ellipse([tx - 1, ty + 24, tx + 9, ty + 34], fill=(200, 45, 45))


# ---------------------------------------------------------------- big cards
BIG_CARDS = [
    {
        "region": "EUROPE", "stamp": "2–3 DEC OVERNIGHT",
        "title": "Kyiv counts 25 dead in Russian strikes",
        "body": "German Embassy damaged; Kharkiv bus strike kills 6. Rubio warns the war risks spreading.",
        "why": "War risks spreading beyond Ukraine",
        "source": "BBC / Al Jazeera", "status": "CONFIRMED",
        "scene": scene_kyiv,
    },
    {
        "region": "EAST ASIA", "stamp": "3 DEC MORNING",
        "title": "Kim ends Beijing visit, heads home",
        "body": "State visit ends as Kim heads home by train; China calls ties 'strengthened'.",
        "why": "Ties 'strengthened' as visit ends",
        "source": "Japan Times", "status": "CONFIRMED",
        "scene": scene_train,
    },
    {
        "region": "CLIMATE", "stamp": "2–3 DEC",
        "title": "November breaks the 2°C line",
        "body": "2.05°C above pre-industrial, a first for any month; Nov 28 hit 2.3°C amid a strong El Niño.",
        "why": "First month ever past the 2°C line",
        "source": "Copernicus / AFP", "status": "CONFIRMED",
        "scene": scene_climate,
    },
]

BIG_X = [16, 349, 682]
BIG_W = 325
BIG_Y = 136
BIG_H = 222


def draw_big_cards(d):
    for i, card in enumerate(BIG_CARDS):
        x = BIG_X[i]
        y0 = BIG_Y
        # card body
        d.rectangle([x, y0, x + BIG_W, y0 + BIG_H], fill=CARD, outline=CARD_EDGE)
        # scene zone (x, 136, 325, 104)
        card["scene"](d, x, y0, BIG_W, 104)
        # eyebrow y=242
        eyebrow(d, x + 8, 242, card["region"], card["stamp"])
        # title F(16,True), max 2 lines, row height 19, from y=257
        for j, line in enumerate(wrap(card["title"], F(16, True), BIG_W - 16)[:2]):
            d.text((x + 8, 257 + j * 19), line, font=F(16, True), fill=INK)
        # body F(12), max 2 lines, row height 14, from y=297
        for j, line in enumerate(wrap(card["body"], F(12), BIG_W - 16)[:2]):
            d.text((x + 8, 297 + j * 14), line, font=F(12), fill=SUB)
        # Why row y=327: prefix bold INK + body purple, one line.
        # Truncation width = full card width (text may run to card right edge - 8);
        # badge sits at y=341, below the Why row, so no horizontal room is reserved.
        prefix = "Why it matters: "
        font_b, font_r = F(11, True), F(11)
        avail = (BIG_W - 16) - font_b.getlength(prefix)
        why_body = trunc(card["why"], font_r, avail)
        d.text((x + 8, 327), prefix, font=font_b, fill=INK)
        d.text((x + 8 + font_b.getlength(prefix), 327), why_body,
               font=font_r, fill=WHY_PURPLE)
        # source line, bottom y=342 (left); status badge, right-bottom y=341,
        # badge right edge 4px from card right edge; no vertical overlap with Why.
        d.text((x + 8, 342), card["source"], font=F(10), fill=FOOT)
        chip_w = int(F(9, True).getlength(card["status"])) + 12
        tag_chip(d, x + BIG_W - 4 - chip_w, 341, card["status"])


# ---------------------------------------------------------------- main
def main():
    out = None
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    else:
        out = "entry.png"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_timeline(d)
    draw_big_cards(d)
    draw_small_cards(d)  # worker B: 14-card grid
    draw_number_strip(d)  # worker C: number strip
    draw_map(d)  # worker C: map, 17 numbered dots
    draw_also(d)  # worker C: ALSO list
    draw_footer(d)  # worker C: footer
    # NOTE (worker A scope): small-card grid, number strip, map + ALSO and
    # footer are added by workers B/C in later steps; they only insert calls.
    img.save(out)
    print(out)


# ---------------------------------------------------------------- small scenes (worker B)
# Each scene_xxx(d, x, y, w, h) draws only inside its 192x28 rect.
# Layout per scene: sky band (0..15) + ground/water band (15..28), horizon
# ~y+15, main elements 8-14px tall, 1 class of detail lines, layered halo.
# The status badge sits top-right (x+124..x+188, y+2..y+14) and is drawn
# AFTER the scene, so key elements keep out of that corner.

def scene_epstein(d, x, y, w, h):
    # sky two bands + ground + bottom shade
    d.rectangle([x, y, x + w, y + 9], fill=(216, 224, 234))
    d.rectangle([x, y + 9, x + w, y + 15], fill=(229, 235, 241))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(206, 199, 183))
    d.rectangle([x, y + 26, x + w, y + 28], fill=(185, 176, 158))
    # cloud + two birds (left of the badge corner)
    d.ellipse([x + 92, y + 3, x + 120, y + 10], fill=(255, 255, 255))
    d.arc([x + 76, y + 4, x + 82, y + 9], 180, 360, fill=(90, 90, 100), width=1)
    d.arc([x + 86, y + 7, x + 92, y + 12], 180, 360, fill=(90, 90, 100), width=1)
    # courthouse: pediment triangle + inner edge + entablature
    d.polygon([(x + 18, y + 15), (x + 44, y + 4), (x + 70, y + 15)],
              fill=(88, 88, 102))
    d.line([(x + 24, y + 12), (x + 44, y + 6), (x + 64, y + 12)],
           fill=(150, 150, 165), width=1)
    d.rectangle([x + 18, y + 15, x + 70, y + 17], fill=(70, 70, 84))
    # 3 columns + door + base line
    for cx in (24, 40, 56):
        d.rectangle([x + cx, y + 17, x + cx + 4, y + 24],
                    fill=(246, 245, 239), outline=(130, 125, 115))
    d.rectangle([x + 46, y + 19, x + 54, y + 24], fill=(62, 56, 50))
    d.line([(x + 20, y + 24), (x + 68, y + 24)], fill=(150, 145, 135), width=1)
    # 2 steps
    d.line([(x + 14, y + 25), (x + 74, y + 25)], fill=(150, 145, 135), width=1)
    d.line([(x + 12, y + 27), (x + 76, y + 27)], fill=(165, 160, 148), width=1)
    # gavel: head + handle + base
    d.rectangle([x + 112, y + 8, x + 122, y + 13], fill=(140, 95, 50))
    d.line([(x + 117, y + 12), (x + 131, y + 21)], fill=(120, 80, 40), width=2)
    d.rectangle([x + 116, y + 23, x + 140, y + 25], fill=(120, 80, 40))


def scene_chip(d, x, y, w, h):
    # circuit-board background: two bands + horizon glow line
    d.rectangle([x, y, x + w, y + 15], fill=(26, 54, 74))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(16, 34, 50))
    d.line([(x, y + 15), (x + w, y + 15)], fill=(60, 110, 130), width=1)
    # halo ring around the chip
    d.ellipse([x + 68, y + 1, x + 124, y + 27], outline=(70, 160, 140), width=1)
    # chip body + inner frame + glowing core
    d.rectangle([x + 76, y + 7, x + 116, y + 21], fill=(48, 58, 68),
                outline=(130, 150, 170))
    d.rectangle([x + 82, y + 11, x + 110, y + 17], outline=(90, 210, 170), width=1)
    d.rectangle([x + 90, y + 12, x + 102, y + 16], fill=(80, 220, 170))
    # pins: 4 per side
    for py in (9, 12, 15, 18):
        d.line([(x + 70, y + py), (x + 76, y + py)], fill=(180, 190, 200), width=1)
        d.line([(x + 116, y + py), (x + 122, y + py)], fill=(180, 190, 200), width=1)
    # circuit traces (left high, right low so the badge corner stays clear)
    d.line([(x + 8, y + 6), (x + 28, y + 6), (x + 28, y + 20), (x + 52, y + 20)],
           fill=(90, 200, 160), width=1)
    d.line([(x + 140, y + 20), (x + 164, y + 20), (x + 164, y + 24),
            (x + 184, y + 24)], fill=(90, 200, 160), width=1)
    # solder dots
    for sx, sy in [(6, 4), (50, 18), (138, 18), (182, 22)]:
        d.ellipse([x + sx, y + sy, x + sx + 4, y + sy + 4], fill=(255, 210, 90))
    d.ellipse([x + 30, y + 22, x + 33, y + 25], fill=(120, 200, 180))


def scene_riyadh(d, x, y, w, h):
    # night sky + dusk band + dark ground
    d.rectangle([x, y, x + w, y + 12], fill=(20, 30, 60))
    d.rectangle([x, y + 12, x + w, y + 16], fill=(120, 70, 60))
    d.rectangle([x, y + 16, x + w, y + 28], fill=(28, 28, 38))
    # stars (left of the badge corner)
    for sx, sy in [(90, 3), (120, 6), (70, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(220, 220, 240))
    # low moon, bottom right
    d.ellipse([x + 156, y + 15, x + 168, y + 27], fill=(240, 235, 200))
    d.ellipse([x + 160, y + 19, x + 163, y + 22], fill=(210, 200, 170))
    # 3 towers, different heights
    d.rectangle([x + 12, y + 10, x + 28, y + 28], fill=(12, 14, 28))
    d.rectangle([x + 32, y + 5, x + 48, y + 28], fill=(14, 16, 32))
    d.rectangle([x + 52, y + 12, x + 64, y + 28], fill=(12, 14, 28))
    # lit windows
    for wx, wy in [(16, 14), (22, 18), (36, 9), (42, 14), (56, 16), (36, 20), (22, 23)]:
        d.rectangle([x + wx, y + wy, x + wx + 3, y + wy + 3], fill=(255, 205, 90))
    # missile arc + warhead + flame at the apex
    d.arc([x + 56, y + 0, x + 156, y + 32], 180, 360, fill=(200, 200, 210), width=1)
    d.ellipse([x + 103, y + 0, x + 107, y + 4], fill=(255, 120, 60))
    d.polygon([(x + 103, y + 4), (x + 106, y + 9), (x + 109, y + 4)],
              fill=(255, 170, 70))
    # impact smoke puffs + falling debris
    d.ellipse([x + 88, y + 18, x + 104, y + 26], fill=(120, 120, 135))
    d.ellipse([x + 98, y + 20, x + 112, y + 27], fill=(140, 140, 150))
    d.line([(x + 120, y + 20), (x + 124, y + 24)], fill=(200, 200, 210), width=1)
    d.line([(x + 132, y + 18), (x + 136, y + 23)], fill=(200, 200, 210), width=1)


def scene_boat(d, x, y, w, h):
    # sky two bands + sun (top left) + rays
    d.rectangle([x, y, x + w, y + 8], fill=(195, 220, 238))
    d.rectangle([x, y + 8, x + w, y + 15], fill=(220, 236, 246))
    d.ellipse([x + 8, y + 3, x + 20, y + 15], fill=(255, 210, 90))
    d.line([(x + 22, y + 9), (x + 26, y + 9)], fill=(255, 210, 90), width=1)
    d.line([(x + 14, y + 0), (x + 14, y + 2)], fill=(255, 210, 90), width=1)
    d.line([(x + 22, y + 3), (x + 25, y + 6)], fill=(255, 210, 90), width=1)
    # sea two bands + horizon line
    d.rectangle([x, y + 13, x + 192, y + 20], fill=(18, 80, 130))
    d.rectangle([x, y + 20, x + w, y + 28], fill=(40, 120, 180))
    d.line([(x, y + 13), (x + w, y + 13)], fill=(160, 210, 235), width=1)
    # wave arcs
    d.arc([x + 10, y + 18, x + 46, y + 28], 180, 360, fill=(180, 220, 245), width=1)
    d.arc([x + 120, y + 20, x + 156, y + 28], 180, 360, fill=(180, 220, 245), width=1)
    d.arc([x + 150, y + 16, x + 186, y + 26], 180, 360, fill=(180, 220, 245), width=1)
    # capsized hull (bottom up) + stripe + portholes
    d.polygon([(x + 58, y + 13), (x + 112, y + 11), (x + 106, y + 18),
               (x + 64, y + 19)], fill=(120, 60, 40))
    d.line([(x + 60, y + 15), (x + 110, y + 13)], fill=(200, 120, 70), width=1)
    d.ellipse([x + 72, y + 14, x + 75, y + 17], fill=(40, 30, 25))
    d.ellipse([x + 92, y + 13, x + 95, y + 16], fill=(40, 30, 25))
    # mast sticking out of the water + small flag
    d.line([(x + 86, y + 12), (x + 80, y + 2)], fill=(90, 60, 30), width=2)
    d.polygon([(x + 80, y + 2), (x + 88, y + 4), (x + 80, y + 6)], fill=(200, 40, 40))
    # floating plank
    d.polygon([(x + 128, y + 21), (x + 146, y + 19), (x + 148, y + 21),
               (x + 130, y + 23)], fill=(150, 110, 60))


def scene_knesset(d, x, y, w, h):
    # sky + ground + bottom shade
    d.rectangle([x, y, x + w, y + 16], fill=(215, 228, 240))
    d.rectangle([x, y + 16, x + w, y + 28], fill=(190, 185, 170))
    d.rectangle([x, y + 26, x + w, y + 28], fill=(170, 164, 148))
    # clouds (left) + birds
    d.ellipse([x + 8, y + 3, x + 36, y + 10], fill=(255, 255, 255))
    d.ellipse([x + 22, y + 1, x + 46, y + 7], fill=(245, 247, 250))
    d.arc([x + 52, y + 4, x + 58, y + 9], 180, 360, fill=(90, 90, 100), width=1)
    d.arc([x + 62, y + 7, x + 68, y + 12], 180, 360, fill=(90, 90, 100), width=1)
    # dome (upper half pieslice) + ribs + spire + gold ball
    d.pieslice([x + 72, y + 4, x + 120, y + 28], 180, 360, fill=(120, 140, 170))
    d.line([(x + 96, y + 4), (x + 96, y + 16)], fill=(90, 110, 140), width=1)
    d.line([(x + 84, y + 9), (x + 86, y + 16)], fill=(90, 110, 140), width=1)
    d.line([(x + 108, y + 9), (x + 106, y + 16)], fill=(90, 110, 140), width=1)
    d.line([(x + 96, y + 4), (x + 96, y + 0)], fill=(90, 90, 110), width=2)
    d.ellipse([x + 94, y + 0, x + 98, y + 4], fill=(200, 170, 60))
    # base + wings + columns + door
    d.rectangle([x + 68, y + 16, x + 124, y + 24], fill=(200, 195, 180))
    d.rectangle([x + 48, y + 18, x + 68, y + 24], fill=(210, 205, 190))
    d.rectangle([x + 124, y + 18, x + 144, y + 24], fill=(210, 205, 190))
    for cx in (76, 112):
        d.rectangle([x + cx, y + 16, x + cx + 4, y + 24],
                    fill=(246, 245, 239), outline=(130, 125, 115))
    d.rectangle([x + 94, y + 18, x + 102, y + 24], fill=(60, 55, 50))
    # flag on the left wing + steps
    d.line([(x + 30, y + 6), (x + 30, y + 24)], fill=(80, 80, 80), width=1)
    d.polygon([(x + 30, y + 6), (x + 44, y + 9), (x + 30, y + 12)],
              fill=(40, 80, 180))
    d.line([(x + 44, y + 25), (x + 148, y + 25)], fill=(150, 145, 135), width=1)
    d.line([(x + 42, y + 27), (x + 150, y + 27)], fill=(165, 160, 148), width=1)


def scene_cyber(d, x, y, w, h):
    # dark background: two bands
    d.rectangle([x, y, x + w, y + 15], fill=(30, 46, 70))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(14, 22, 36))
    # padlock (left)
    d.arc([x + 28, y + 8, x + 38, y + 16], 180, 360, fill=(200, 200, 210), width=2)
    d.rectangle([x + 26, y + 14, x + 40, y + 22], fill=(200, 200, 210))
    d.ellipse([x + 31, y + 16, x + 35, y + 20], fill=(30, 30, 40))
    # laptop: screen + code lines + base
    d.rectangle([x + 58, y + 5, x + 110, y + 19], fill=(200, 225, 245),
                outline=(150, 160, 175))
    d.rectangle([x + 61, y + 7, x + 107, y + 17], fill=(20, 40, 70))
    d.line([(x + 64, y + 9), (x + 80, y + 9)], fill=(80, 220, 140), width=1)
    d.line([(x + 64, y + 12), (x + 92, y + 12)], fill=(255, 210, 90), width=1)
    d.line([(x + 64, y + 15), (x + 76, y + 15)], fill=(80, 200, 220), width=1)
    d.polygon([(x + 54, y + 19), (x + 114, y + 19), (x + 120, y + 23),
               (x + 48, y + 23)], fill=(120, 130, 145))
    d.line([(x + 48, y + 23), (x + 120, y + 23)], fill=(90, 100, 115), width=1)
    # warning triangle + "!"
    d.polygon([(x + 130, y + 11), (x + 142, y + 23), (x + 118, y + 23)],
              fill=(255, 200, 40), outline=(180, 130, 0))
    d.rectangle([x + 129, y + 15, x + 131, y + 19], fill=(60, 40, 0))
    d.ellipse([x + 129, y + 20, x + 131, y + 22], fill=(60, 40, 0))
    # signal arcs (below the badge corner) + alert dot
    d.arc([x + 148, y + 14, x + 162, y + 26], 270, 90, fill=(255, 120, 80), width=1)
    d.arc([x + 153, y + 17, x + 163, y + 25], 270, 90, fill=(255, 120, 80), width=1)
    d.ellipse([x + 168, y + 20, x + 172, y + 24], fill=(255, 80, 60))


def scene_gemini(d, x, y, w, h):
    # deep-space background + two nebula blobs
    d.rectangle([x, y, x + w, y + 28], fill=(16, 16, 48))
    d.ellipse([x + 0, y + 20, x + 90, y + 28], fill=(60, 40, 110))
    d.ellipse([x + 120, y + 0, x + 192, y + 10], fill=(40, 30, 90))
    # glow + four-point star + bright centre
    d.ellipse([x + 84, y + 2, x + 110, y + 26], fill=(80, 120, 220))
    d.polygon([(x + 97, y + 2), (x + 100, y + 11), (x + 109, y + 14),
               (x + 100, y + 17), (x + 97, y + 26), (x + 94, y + 17),
               (x + 85, y + 14), (x + 94, y + 11)], fill=(180, 220, 255))
    d.ellipse([x + 93, y + 10, x + 101, y + 18], fill=(255, 255, 255))
    # 4 diagonal rays
    d.line([(x + 80, y + 4), (x + 86, y + 9)], fill=(200, 230, 255), width=1)
    d.line([(x + 108, y + 4), (x + 102, y + 9)], fill=(200, 230, 255), width=1)
    d.line([(x + 80, y + 24), (x + 86, y + 19)], fill=(200, 230, 255), width=1)
    d.line([(x + 108, y + 24), (x + 102, y + 19)], fill=(200, 230, 255), width=1)
    # orbit ring + small planet on its left end
    d.arc([x + 60, y + 2, x + 132, y + 26], 200, 340, fill=(150, 180, 255), width=1)
    d.ellipse([x + 58, y + 12, x + 62, y + 16], fill=(255, 180, 100))
    # star points + one plus sparkle
    for sx, sy in [(20, 5), (34, 17), (150, 19), (168, 23)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    d.line([(x + 58, y + 8), (x + 62, y + 8)], fill=(220, 230, 255), width=1)
    d.line([(x + 60, y + 6), (x + 60, y + 10)], fill=(220, 230, 255), width=1)


def scene_bunny(d, x, y, w, h):
    # stage: dark top + lighter floor band + two light beams
    d.rectangle([x, y, x + w, y + 14], fill=(30, 20, 60))
    d.rectangle([x, y + 14, x + w, y + 28], fill=(60, 30, 90))
    d.polygon([(x + 16, y + 0), (x + 26, y + 0), (x + 42, y + 28), (x + 32, y + 28)],
              fill=(90, 70, 130))
    d.polygon([(x + 150, y + 0), (x + 160, y + 0), (x + 176, y + 28),
               (x + 166, y + 28)], fill=(90, 70, 130))
    d.line([(x, y + 26), (x + w, y + 26)], fill=(120, 100, 160), width=1)
    # headphones: band + two ear cups + cup highlights
    d.arc([x + 62, y + 2, x + 106, y + 26], 180, 360, fill=(240, 240, 240), width=3)
    d.ellipse([x + 58, y + 17, x + 70, y + 27], fill=(220, 60, 90))
    d.ellipse([x + 98, y + 17, x + 110, y + 27], fill=(220, 60, 90))
    d.line([(x + 60, y + 22), (x + 68, y + 22)], fill=(255, 255, 255), width=1)
    d.line([(x + 100, y + 22), (x + 108, y + 22)], fill=(255, 255, 255), width=1)
    # two eighth notes (stems start at/below the badge bottom edge)
    d.ellipse([x + 116, y + 18, x + 122, y + 23], fill=(255, 210, 63))
    d.line([(x + 121, y + 18), (x + 121, y + 10)], fill=(255, 210, 63), width=1)
    d.line([(x + 121, y + 10), (x + 126, y + 12)], fill=(255, 210, 63), width=1)
    d.ellipse([x + 134, y + 20, x + 139, y + 24], fill=(255, 210, 63))
    d.line([(x + 138, y + 20), (x + 138, y + 14)], fill=(255, 210, 63), width=1)
    d.line([(x + 138, y + 14), (x + 144, y + 17)], fill=(255, 210, 63), width=1)
    # sound waves (left)
    d.arc([x + 36, y + 9, x + 52, y + 25], 90, 270, fill=(255, 210, 63), width=1)
    d.arc([x + 28, y + 7, x + 46, y + 27], 90, 270, fill=(255, 210, 63), width=1)


def scene_flood(d, x, y, w, h):
    # rainy grey sky + two hill layers
    d.rectangle([x, y, x + w, y + 14], fill=(170, 180, 190))
    d.polygon([(x, y + 14), (x + 40, y + 5), (x + 90, y + 14)], fill=(90, 110, 100))
    d.polygon([(x + 70, y + 14), (x + 120, y + 7), (x + 170, y + 14)],
              fill=(110, 130, 115))
    # house: roof + wall + door + window
    d.polygon([(x + 28, y + 17), (x + 48, y + 6), (x + 68, y + 17)],
              fill=(150, 60, 50))
    d.rectangle([x + 32, y + 17, x + 64, y + 24], fill=(220, 200, 160))
    d.rectangle([x + 44, y + 19, x + 50, y + 24], fill=(90, 60, 40))
    d.rectangle([x + 54, y + 18, x + 59, y + 22], fill=(120, 170, 220))
    # flood water at the doorstep + wave lines
    d.rectangle([x, y + 24, x + w, y + 28], fill=(60, 120, 170))
    d.line([(x, y + 24), (x + w, y + 24)], fill=(140, 190, 230), width=1)
    d.line([(x + 90, y + 26), (x + 110, y + 26)], fill=(160, 200, 240), width=1)
    d.arc([x + 150, y + 25, x + 180, y + 28], 180, 360, fill=(160, 200, 240), width=1)
    # floating plank
    d.polygon([(x + 118, y + 25), (x + 138, y + 24), (x + 140, y + 26),
               (x + 120, y + 27)], fill=(150, 110, 60))
    # rain drops (left of the badge corner)
    d.line([(x + 20, y + 3), (x + 18, y + 8)], fill=(200, 210, 220), width=1)
    d.line([(x + 90, y + 5), (x + 88, y + 10)], fill=(200, 210, 220), width=1)
    d.line([(x + 108, y + 2), (x + 106, y + 7)], fill=(200, 210, 220), width=1)


def scene_storm(d, x, y, w, h):
    # storm sky + ground
    d.rectangle([x, y, x + w, y + 15], fill=(140, 150, 165))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(150, 140, 120))
    # cloud blobs
    d.ellipse([x + 8, y + 2, x + 42, y + 10], fill=(100, 110, 130))
    d.ellipse([x + 26, y + 0, x + 60, y + 8], fill=(115, 125, 145))
    d.ellipse([x + 96, y + 2, x + 122, y + 10], fill=(100, 110, 130))
    # big tent: triangle + pole + door + guy ropes
    d.polygon([(x + 36, y + 24), (x + 64, y + 7), (x + 92, y + 24)],
              fill=(200, 170, 110))
    d.line([(x + 64, y + 7), (x + 64, y + 24)], fill=(120, 90, 50), width=1)
    d.polygon([(x + 58, y + 24), (x + 64, y + 14), (x + 70, y + 24)],
              fill=(90, 60, 40))
    d.line([(x + 36, y + 24), (x + 26, y + 27)], fill=(120, 90, 50), width=1)
    d.line([(x + 92, y + 24), (x + 102, y + 27)], fill=(120, 90, 50), width=1)
    # small tent + door
    d.polygon([(x + 108, y + 24), (x + 124, y + 13), (x + 140, y + 24)],
              fill=(180, 150, 95))
    d.polygon([(x + 120, y + 24), (x + 124, y + 17), (x + 128, y + 24)],
              fill=(80, 55, 35))
    # rain lines (right ones start below the badge bottom edge)
    d.line([(x + 14, y + 10), (x + 12, y + 16)], fill=(200, 210, 225), width=1)
    d.line([(x + 46, y + 12), (x + 44, y + 18)], fill=(200, 210, 225), width=1)
    d.line([(x + 100, y + 11), (x + 98, y + 17)], fill=(200, 210, 225), width=1)
    d.line([(x + 150, y + 14), (x + 148, y + 20)], fill=(200, 210, 225), width=1)
    d.line([(x + 170, y + 14), (x + 168, y + 20)], fill=(200, 210, 225), width=1)
    # puddle + ripple
    d.ellipse([x + 150, y + 25, x + 182, y + 28], fill=(120, 160, 200))
    d.arc([x + 156, y + 25, x + 176, y + 28], 180, 360, fill=(180, 210, 240), width=1)


def scene_clipper(d, x, y, w, h):
    # space background + lower band
    d.rectangle([x, y, x + w, y + 28], fill=(10, 12, 40))
    d.rectangle([x, y + 20, x + w, y + 28], fill=(16, 20, 55))
    # stars + plus sparkle (kept out of the badge corner)
    for sx, sy in [(20, 5), (44, 20), (70, 8), (160, 22), (176, 24)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(220, 225, 255))
    d.line([(x + 58, y + 4), (x + 62, y + 4)], fill=(220, 230, 255), width=1)
    d.line([(x + 60, y + 2), (x + 60, y + 6)], fill=(220, 230, 255), width=1)
    # Earth (left) + land blobs + cloud arc
    d.ellipse([x + 4, y + 6, x + 30, y + 28], fill=(40, 110, 200))
    d.ellipse([x + 12, y + 12, x + 18, y + 18], fill=(60, 160, 90))
    d.ellipse([x + 20, y + 19, x + 26, y + 24], fill=(60, 160, 90))
    d.arc([x + 8, y + 12, x + 26, y + 20], 180, 360, fill=(255, 255, 255), width=1)
    # flyby trajectory arc + dots along it
    d.arc([x + 16, y + 2, x + 132, y + 28], 180, 360, fill=(200, 220, 255), width=1)
    d.ellipse([x + 52, y + 5, x + 55, y + 8], fill=(200, 220, 255))
    d.ellipse([x + 92, y + 5, x + 95, y + 8], fill=(200, 220, 255))
    # satellite: body + gold foil + two solar panels with grid lines
    d.rectangle([x + 110, y + 13, x + 132, y + 21], fill=(200, 205, 215),
                outline=(120, 125, 135))
    d.rectangle([x + 114, y + 15, x + 120, y + 19], fill=(255, 200, 80))
    d.rectangle([x + 84, y + 15, x + 110, y + 19], fill=(40, 80, 180))
    d.line([(x + 93, y + 15), (x + 93, y + 19)], fill=(120, 160, 230), width=1)
    d.line([(x + 102, y + 15), (x + 102, y + 19)], fill=(120, 160, 230), width=1)
    d.rectangle([x + 132, y + 15, x + 158, y + 19], fill=(40, 80, 180))
    d.line([(x + 141, y + 15), (x + 141, y + 19)], fill=(120, 160, 230), width=1)
    d.line([(x + 150, y + 15), (x + 150, y + 19)], fill=(120, 160, 230), width=1)
    # antenna + tip
    d.line([(x + 116, y + 13), (x + 116, y + 8)], fill=(200, 205, 215), width=1)
    d.ellipse([x + 114, y + 6, x + 118, y + 10], fill=(255, 210, 90))


def scene_famine(d, x, y, w, h):
    # pale sky + cracked ground + bottom shade
    d.rectangle([x, y, x + w, y + 7], fill=(250, 238, 210))
    d.rectangle([x, y + 7, x + w, y + 14], fill=(240, 225, 190))
    d.rectangle([x, y + 14, x + w, y + 28], fill=(190, 150, 100))
    d.rectangle([x, y + 24, x + w, y + 28], fill=(170, 125, 75))
    d.line([(x, y + 14), (x + w, y + 14)], fill=(150, 110, 60), width=1)
    # harsh sun (top left) + 8 rays
    d.ellipse([x + 10, y + 3, x + 24, y + 17], fill=(255, 180, 60))
    for rx1, ry1, rx2, ry2 in [(17, 0, 17, 2), (26, 3, 28, 5), (26, 13, 28, 15),
                               (17, 18, 17, 20), (8, 13, 6, 15), (8, 3, 6, 5),
                               (24, 1, 26, 3), (6, 9, 8, 9)]:
        d.line([(x + rx1, y + ry1), (x + rx2, y + ry2)], fill=(255, 180, 60), width=1)
    # cracks
    d.line([(x + 50, y + 19), (x + 60, y + 23), (x + 68, y + 21), (x + 78, y + 26)],
           fill=(120, 80, 40), width=1)
    d.line([(x + 100, y + 18), (x + 108, y + 22), (x + 116, y + 20),
            (x + 124, y + 25)], fill=(120, 80, 40), width=1)
    d.line([(x + 140, y + 21), (x + 150, y + 24), (x + 160, y + 22)],
           fill=(120, 80, 40), width=1)
    # dry grass tufts + one stone
    d.line([(x + 60, y + 20), (x + 58, y + 14)], fill=(180, 160, 90), width=1)
    d.line([(x + 60, y + 20), (x + 60, y + 13)], fill=(180, 160, 90), width=1)
    d.line([(x + 60, y + 20), (x + 62, y + 14)], fill=(180, 160, 90), width=1)
    d.line([(x + 130, y + 22), (x + 128, y + 16)], fill=(180, 160, 90), width=1)
    d.line([(x + 130, y + 22), (x + 132, y + 16)], fill=(180, 160, 90), width=1)
    d.ellipse([x + 90, y + 24, x + 94, y + 26], fill=(140, 110, 80))


def scene_congo(d, x, y, w, h):
    # overcast sky + dark cloud band + ground + bottom shade
    d.rectangle([x, y, x + w, y + 15], fill=(150, 155, 170))
    d.rectangle([x, y, x + w, y + 8], fill=(110, 115, 130))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(140, 130, 110))
    d.rectangle([x, y + 26, x + w, y + 28], fill=(120, 110, 90))
    # house 1: roof + wall + door + window
    d.polygon([(x + 18, y + 18), (x + 34, y + 9), (x + 50, y + 18)],
              fill=(120, 50, 45))
    d.rectangle([x + 22, y + 18, x + 46, y + 26], fill=(200, 185, 150))
    d.rectangle([x + 31, y + 21, x + 37, y + 26], fill=(70, 55, 45))
    d.rectangle([x + 40, y + 20, x + 44, y + 23], fill=(90, 110, 140))
    # house 2 (smaller): roof + wall + door
    d.polygon([(x + 58, y + 18), (x + 72, y + 11), (x + 86, y + 18)],
              fill=(100, 45, 40))
    d.rectangle([x + 62, y + 18, x + 82, y + 26], fill=(185, 170, 135))
    d.rectangle([x + 70, y + 21, x + 75, y + 26], fill=(65, 50, 40))
    # warning sign on a post (left of the badge corner)
    d.line([(x + 108, y + 16), (x + 108, y + 26)], fill=(90, 70, 50), width=2)
    d.polygon([(x + 98, y + 16), (x + 118, y + 16), (x + 108, y + 6)],
              fill=(255, 200, 40), outline=(200, 40, 40))
    d.rectangle([x + 107, y + 9, x + 109, y + 13], fill=(60, 40, 0))
    d.ellipse([x + 107, y + 14, x + 109, y + 16], fill=(60, 40, 0))
    # fence: 4 posts + 2 rails
    for fx in (150, 160, 170, 180):
        d.line([(x + fx, y + 17), (x + fx, y + 26)], fill=(90, 80, 60), width=1)
    d.line([(x + 146, y + 20), (x + 186, y + 20)], fill=(90, 80, 60), width=1)
    d.line([(x + 146, y + 24), (x + 186, y + 24)], fill=(90, 80, 60), width=1)


def scene_un(d, x, y, w, h):
    # sky + ground + bottom shade
    d.rectangle([x, y, x + w, y + 15], fill=(210, 225, 240))
    d.rectangle([x, y + 15, x + w, y + 28], fill=(190, 190, 180))
    d.rectangle([x, y + 26, x + w, y + 28], fill=(175, 175, 165))
    # UN building: slab + top band + window grid
    d.rectangle([x + 12, y + 8, x + 70, y + 26], fill=(180, 190, 205))
    d.rectangle([x + 12, y + 8, x + 70, y + 11], fill=(140, 155, 180))
    for wx in (22, 32, 42, 52, 62):
        d.line([(x + wx, y + 13), (x + wx, y + 23)], fill=(90, 110, 140), width=1)
    d.line([(x + 14, y + 17), (x + 68, y + 17)], fill=(120, 135, 160), width=1)
    # flagpole + UN-blue flag + emblem dot
    d.line([(x + 76, y + 4), (x + 76, y + 26)], fill=(80, 80, 80), width=1)
    d.rectangle([x + 76, y + 4, x + 88, y + 9], fill=(80, 140, 200))
    d.ellipse([x + 80, y + 5, x + 84, y + 8], fill=(255, 255, 255))
    # scales of justice: beam + post + base + hangers + pans
    d.line([(x + 118, y + 15), (x + 158, y + 15)], fill=(90, 70, 40), width=2)
    d.line([(x + 138, y + 15), (x + 138, y + 26)], fill=(90, 70, 40), width=2)
    d.line([(x + 130, y + 26), (x + 146, y + 26)], fill=(90, 70, 40), width=2)
    d.line([(x + 124, y + 15), (x + 124, y + 20)], fill=(90, 70, 40), width=1)
    d.line([(x + 152, y + 15), (x + 152, y + 20)], fill=(90, 70, 40), width=1)
    d.polygon([(x + 118, y + 20), (x + 130, y + 20), (x + 124, y + 25)],
              fill=(200, 170, 90))
    d.polygon([(x + 146, y + 20), (x + 158, y + 20), (x + 152, y + 25)],
              fill=(200, 170, 90))
    # olive branch: stem + two leaves
    d.line([(x + 96, y + 26), (x + 104, y + 21), (x + 112, y + 25)],
           fill=(60, 140, 70), width=1)
    d.ellipse([x + 99, y + 22, x + 104, y + 24], fill=(70, 150, 80))
    d.ellipse([x + 106, y + 21, x + 111, y + 23], fill=(70, 150, 80))


# ---------------------------------------------------------------- small cards (worker B)
def tag_chip_mini(d, x_right, y, status):
    """Mini status badge for small cards: F(8,True), height 12, width measured
    from the text, RIGHT edge anchored at x_right (never a fixed left edge)."""
    color = CONFIRMED if status == "CONFIRMED" else REPORTED
    font = F(8, True)
    w = int(font.getlength(status)) + 10
    h = 12
    d.rounded_rectangle([x_right - w, y, x_right, y + h], radius=3, fill=color)
    d.text((x_right - w + 5, y + 2), status, font=font, fill=(255, 255, 255))
    return w


def eyebrow_mini(d, x, y, region, stamp, max_w=176):
    """Small-card eyebrow: region in region colour F(8,True) + ' · ' + stamp F(8)."""
    color = REGION_COLORS.get(region, SUB)
    font_b, font_r = F(8, True), F(8)
    text = region + " · " + stamp
    if font_b.getlength(region) + font_r.getlength(" · " + stamp) > max_w:
        stamp = trunc(stamp, font_r, max_w - font_b.getlength(region)
                      - font_r.getlength(" · "))
        text = region + " · " + stamp
    d.text((x, y), region, font=font_b, fill=color)
    d.text((x + font_b.getlength(region), y), " · " + stamp, font=font_r, fill=SUB)


SMALL_CARDS = [
    {
        "region": "NORTH AMERICA", "stamp": "3 DEC",
        "title": "Senate passes Epstein Files Act",
        "body": "Unanimous in the Senate after a 419–4 House vote; now goes to Trump.",
        "why": "Congress forces full disclosure",
        "source": "Japan Times", "status": "CONFIRMED",
        "scene": scene_epstein,
    },
    {
        "region": "TECH", "stamp": "3 DEC 10:00 EST",
        "title": "Huang grilled on China chips",
        "body": "Nvidia's chief admits its chips reached China despite export limits.",
        "why": "Export controls under question",
        "source": "Al Jazeera", "status": "CONFIRMED",
        "scene": scene_chip,
    },
    {
        "region": "MIDDLE EAST", "stamp": "3 DEC",
        "title": "Missile debris hits Riyadh",
        "body": "Debris from an intercepted Houthi missile injures 4 in the capital.",
        "why": "War spillover reaches the Gulf",
        "source": "Al Jazeera", "status": "CONFIRMED",
        "scene": scene_riyadh,
    },
    {
        "region": "WEST AFRICA", "stamp": "3 DEC",
        "title": "Migrant boat sinks, 224 dead",
        "body": "395 aboard, 171 survived; the toll rose to 224 off Nouadhibou.",
        "why": "A year's deadliest boat disaster",
        "source": "OneTurn", "status": "REPORTED",
        "scene": scene_boat,
    },
    {
        "region": "MIDDLE EAST", "stamp": "3 DEC",
        "title": "Eisenkot nears ousting Netanyahu",
        "body": "Coalition deals sealed as the former general closes in on the PM.",
        "why": "Netanyahu faces a challenger",
        "source": "Morning Briefing", "status": "CONFIRMED",
        "scene": scene_knesset,
    },
    {
        "region": "CANADA", "stamp": "3 DEC",
        "title": "AI cyberattack downs export system",
        "body": "Canada takes its export-permit system offline after an AI-driven attack.",
        "why": "AI hits government systems",
        "source": "Morning Briefing", "status": "CONFIRMED",
        "scene": scene_cyber,
    },
    {
        "region": "TECH", "stamp": "3 DEC",
        "title": "Google launches Gemini 4 Live",
        "body": "Real-time AI promised three times faster than before.",
        "why": "The AI race speeds up again",
        "source": "Morning Briefing", "status": "CONFIRMED",
        "scene": scene_gemini,
    },
    {
        "region": "CULTURE", "stamp": "3 DEC",
        "title": "Bad Bunny tops Spotify Wrapped",
        "body": "Most-streamed artist a record fifth time.",
        "why": "A first: five Wrapped crowns",
        "source": "Morning Briefing", "status": "CONFIRMED",
        "scene": scene_bunny,
    },
    {
        "region": "SOUTH ASIA", "stamp": "3 DEC",
        "title": "Flood toll nearly doubles to 5,366",
        "body": "Thousands missing declared dead after August's floods.",
        "why": "Toll nearly doubles after recount",
        "source": "UBStandard", "status": "CONFIRMED",
        "scene": scene_flood,
    },
    {
        "region": "MIDDLE EAST", "stamp": "3 DEC",
        "title": "Storm swamps 20,000 shelters",
        "body": "Rain submerges makeshift shelters for displaced families.",
        "why": "20,000 shelters lost in storm",
        "source": "joyofgreen", "status": "CONFIRMED",
        "scene": scene_storm,
    },
    {
        "region": "SPACE", "stamp": "3 DEC 20:14 UTC",
        "title": "Europa Clipper slingshots past Earth",
        "body": "Closest 3,140 km west of Africa; Jupiter orbit due April 2030.",
        "why": "Last free push to Jupiter",
        "source": "NASA / SciTechDaily", "status": "CONFIRMED",
        "scene": scene_clipper,
    },
    {
        "region": "CENTRAL AFRICA", "stamp": "3 DEC",
        "title": "UN warns of famine in three nations",
        "body": "Famine risk flagged across three African countries.",
        "why": "Three nations at famine risk",
        "source": "10things.news", "status": "REPORTED",
        "scene": scene_famine,
    },
    {
        "region": "CENTRAL AFRICA", "stamp": "3 DEC",
        "title": "350+ civilians killed in east",
        "body": "Killings in the eastern regions over the past three months.",
        "why": "Three months of killings",
        "source": "joyofgreen", "status": "REPORTED",
        "scene": scene_congo,
    },
    {
        "region": "LEBANON", "stamp": "1–3 DEC",
        "title": "UN accuses Israel of war crimes",
        "body": "UN rights chief: credible case of war crimes; Türk urges action.",
        "why": "UN: war crimes case builds",
        "source": "UN OHCHR", "status": "CONFIRMED",
        "scene": scene_un,
    },
]

SMALL_X = [16, 216, 416, 616, 816]
SMALL_Y = [362, 478, 594]
SMALL_W = 192
SMALL_H = 110


def draw_small_cards(d):
    for i, card in enumerate(SMALL_CARDS):
        x = SMALL_X[i % 5]
        y0 = SMALL_Y[i // 5]
        # card body (row 3 has only 4 cards; the 5th slot stays empty)
        d.rectangle([x, y0, x + SMALL_W, y0 + SMALL_H], fill=CARD, outline=CARD_EDGE)
        # scene zone y0..y0+28
        card["scene"](d, x, y0, SMALL_W, 28)
        # status badge: top-right of the scene zone, right edge anchored
        tag_chip_mini(d, x + SMALL_W - 4, y0 + 2, card["status"])
        # eyebrow y0+31
        eyebrow_mini(d, x + 8, y0 + 31, card["region"], card["stamp"])
        # title F(11,True), max 2 lines, row height 12, from y0+43
        for j, line in enumerate(wrap(card["title"], F(11, True), SMALL_W - 16)[:2]):
            d.text((x + 8, y0 + 43 + j * 12), line, font=F(11, True), fill=INK)
        # body F(9), max 2 lines, row height 10, from y0+68
        for j, line in enumerate(wrap(card["body"], F(9), SMALL_W - 16)[:2]):
            d.text((x + 8, y0 + 68 + j * 10), line, font=F(9), fill=SUB)
        # Why row y0+89: prefix bold INK + body purple, one line, truncated
        prefix = "Why: "
        font_b, font_r = F(9, True), F(9)
        avail = (SMALL_W - 16) - font_b.getlength(prefix)
        why_body = trunc(card["why"], font_r, avail)
        d.text((x + 8, y0 + 89), prefix, font=font_b, fill=INK)
        d.text((x + 8 + font_b.getlength(prefix), y0 + 89), why_body,
               font=font_r, fill=WHY_PURPLE)
        # source line, bottom y0+99
        d.text((x + 8, y0 + 99), card["source"], font=F(8), fill=FOOT)



# ---------------------------------------------------------------- worker C (part 1/2): number strip + map
# Contract LAYOUT-V6.md: strip y 712-736 centred; map panel x 16-400,
# y 744-986; sea (225,235,242); land polygons (200,210,220), 4-5 rough
# blobs; 17 numbered dots r=7, coords copied verbatim from the contract.
# Continent shapes: design advice from one Shihuiapi DeepSeek
# deepseek-v4.1-flash-1017 consultation (vertex lists only); the code
# below is written in this session. All 17 dots verified inside a
# polygon; min centre distance 18.0 px (dots 1-8), so r=7 circles never
# overlap.

NUMBER_STRIP = ("25 killed \u00b7 2.05\u00b0C \u00b7 5,366 \u00b7 20,000 shelters "
                "\u00b7 224 dead \u00b7 419\u20134 \u00b7 3,140 km \u00b7 5th time")


def draw_number_strip(d):
    font = F(13, True)
    tw = font.getlength(NUMBER_STRIP)
    d.text(((W - tw) / 2, 714), NUMBER_STRIP, font=font, fill=INK)


SEA = (225, 235, 242)
LAND = (200, 210, 220)

# Numbered dots, contract order, contract pixel coords.
MAP_POINTS = [
    (228, 809),   # 1 Kyiv
    (314, 825),   # 2 Beijing
    (198, 768),   # 3 Arctic
    (121, 827),   # 4 Washington
    (142, 814),   # 5 Chips hearing
    (245, 850),   # 6 Riyadh
    (181, 858),   # 7 Nouadhibou
    (222, 826),   # 8 Jerusalem
    (108, 812),   # 9 Ottawa
    (76, 829),    # 10 California
    (132, 861),   # 11 Puerto Rico
    (282, 845),   # 12 Nepal
    (222, 848),   # 13 Gaza
    (168, 874),   # 14 West of Africa
    (208, 866),   # 15 Sahel
    (223, 894),   # 16 DR Congo
    (246, 828),   # 17 Beirut
]

# Rough continent blobs (absolute canvas coords). Levant trio 8/13/17
# already staggered into a triangle by the contract coords; 5 vs 4 and
# 9 vs 4 are staggered too. Arctic blob reaches y=762 so dot 3 (y=768)
# sits on land, just above the sea rect's top edge.
CONTINENTS = [
    # North America
    [(48, 800), (102, 790), (140, 800), (146, 822), (132, 840),
     (142, 866), (120, 862), (94, 852), (62, 842), (44, 818)],
    # South America
    [(100, 872), (128, 874), (134, 890), (124, 910), (112, 928),
     (98, 916), (94, 894), (96, 880)],
    # Eurasia
    [(174, 798), (236, 786), (316, 794), (356, 810), (346, 836),
     (316, 856), (276, 864), (246, 858), (222, 856), (190, 818)],
    # Africa
    [(166, 852), (196, 848), (226, 854), (238, 870), (230, 894),
     (218, 918), (196, 928), (176, 912), (164, 890), (162, 868)],
    # Arctic blob
    [(182, 768), (196, 762), (212, 766), (216, 778), (204, 786),
     (188, 782), (178, 774)],
]


def draw_map(d):
    d.rectangle([16, 744, 400, 986], fill=CARD, outline=CARD_EDGE)
    d.text((28, 752), "WHERE IT HAPPENED", font=F(11, True), fill=INK)
    # Sea rect: top edge y=768 leaves the title band clear; dot 3 sits
    # on its top edge, its land blob rising just above it.
    d.rectangle([24, 768, 392, 978], fill=SEA)
    for poly in CONTINENTS:
        d.polygon(poly, fill=LAND)
    font = F(9, True)
    for i, (cx, cy) in enumerate(MAP_POINTS, start=1):
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=HEADER)
        label = str(i)
        tw = font.getlength(label)
        d.text((cx - tw / 2, cy - 6), label, font=font, fill=(255, 255, 255))



# ---------------------------------------------------------------- worker C (part 2/2): ALSO list + footer
# Contract LAYOUT-V6.md: ALSO panel x 408-1008, y 744-986; title
# F(13,True); 15 items F(11), row height 14, first item y = panel top
# + 28 = 772, each prefixed with "• ". Last item top y=968, glyph
# bottom ~979 < panel bottom 986, so nothing overflows.
# Footer y 992-1020: Sources left, "Drawn scenes, not photos" right.

ALSO_ITEMS = [
    "US Supreme Court appears divided over state assault-weapons bans",
    "UK to ban schools and hospitals from paying ransomware demands",
    "South Korea top court upholds ex-first lady's 5-year term in jobs-for-gifts case",
    "China holds combat-readiness patrols in East China Sea as tensions with Japan rise",
    "Russian petrol output falls 24% as shortages worsen",
    "Iran vows to break US blockade as economic crisis deepens",
    "Papua New Guinea rejects Bougainville independence bid",
    "Pentagon confirms Chinese space-weapons test",
    "US proposes first definition of ultra-processed foods",
    "Gambia votes with marbles, not ballots, in Saturday's presidential election",
    "Norway's governing party ousts Nobel Peace Prize chair in unprecedented shake-up",
    "Slovakia evacuates Roma settlement after deadly fire, landslide threat",
    "Ford to end vehicle production at Cologne plant in June 2028",
    "Germany prepares \u20ac6.7B package for offensive space capabilities",
    "Trump opens Syria to accept US military assistance",
]

FOOTER_SOURCES = ("Sources: BBC, Al Jazeera, Japan Times, Copernicus/AFP, NASA, "
                  "Morning Briefing, OneTurn, UBStandard, joyofgreen, "
                  "10things.news, SciTechDaily, UN OHCHR")
FOOTER_RIGHT = "Drawn scenes, not photos"


def draw_also(d):
    d.rectangle([408, 744, 1008, 986], fill=CARD, outline=CARD_EDGE)
    d.text((424, 750), "ALSO ON THURSDAY 3 DECEMBER", font=F(13, True), fill=INK)
    font = F(11)
    for i, item in enumerate(ALSO_ITEMS):
        d.text((424, 772 + i * 14), "\u2022 " + item, font=font, fill=INK)


def draw_footer(d):
    right_font = F(10, True)
    right_w = right_font.getlength(FOOTER_RIGHT)
    d.text((1000 - right_w, 1001), FOOTER_RIGHT, font=right_font, fill=INK)
    # Sources at F(10); drop to F(9) only if it would collide with the
    # right-hand text. Measured F(10) width 779 px vs 813 px available,
    # so F(10) is used.
    avail = 1000 - right_w - 24 - 16
    font = F(10) if F(10).getlength(FOOTER_SOURCES) <= avail else F(9)
    d.text((16, 1001), FOOTER_SOURCES, font=font, fill=FOOT)


if __name__ == "__main__":
    main()
