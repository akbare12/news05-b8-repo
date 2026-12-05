#!/usr/bin/env python3
"""Render the 5 December 2026 world-news page (family C, big type)."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1600
INK = (11, 46, 53); TEAL = (16, 92, 102); RED = (196, 38, 44)
CREAM = (250, 244, 228); PAPER = (247, 241, 227); AMBER = (242, 178, 62)
DARK = (24, 28, 32); GREY = (92, 96, 98); LINE = (205, 196, 178)
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines

def text_block(draw, xy, text, font, fill, width, leading=None, max_lines=9):
    x, y = xy
    leading = leading or int(font.size * 1.18)
    for line in wrap(draw, text, font, width)[:max_lines]:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y

def fit(draw, text, path, size, width, max_lines):
    while size > 12:
        font = F(path, size)
        if len(wrap(draw, text, font, width)) <= max_lines:
            return font
        size -= 1
    return F(path, size)

def pill(draw, x, y, label, bg, fg=(255, 255, 255)):
    font = F(SANS_B, 15)
    w = int(draw.textlength(label, font=font)) + 20
    draw.rounded_rectangle([x, y, x + w, y + 26], 13, fill=bg)
    draw.text((x + 10, y + 4), label, font=font, fill=fg)
    return x + w + 8

def num_badge(draw, x, y, n, bg=RED):
    draw.ellipse([x, y, x + 38, y + 38], fill=bg, outline=(255, 255, 255), width=3)
    font = F(SANS_B, 20)
    t = str(n); tw = draw.textlength(t, font=font)
    draw.text((x + 19 - tw / 2, y + 7), t, font=font, fill=(255, 255, 255))

HEROES = [
    dict(n=1, kind="ballot", kicker="AFRICA · ELECTION", status="CONFIRMED",
         head="Gambia votes as Barrow seeks a third term",
         deck="1.15 million voters cast marbles for 7 candidates in a defining test of the presidency.",
         why="WHY IT MATTERS: a third term would reshape Gambian democracy."),
    dict(n=2, kind="kyiv", kicker="EUROPE · WAR", status="CONFIRMED",
         head="Russian barrage hits Kyiv and Kaniv overnight",
         deck="123 drones and 25 cruise missiles struck; 4 people were killed in the assault.",
         why="WHY IT MATTERS: air defences and the power grid face fresh strain."),
    dict(n=3, kind="fort", kicker="AMERICAS · JUSTICE", status="CONFIRMED",
         head="Fort Hood: Hasan firing squad set for 1pm CST",
         deck="The scheduled execution would be the first US military execution since 1961. Hasan killed 13 in 2009.",
         why="WHY IT MATTERS: a 65-year pause in military executions may end."),
]

CARDS = [
    dict(n=4, kind="shield", kicker="MIDDLE EAST · DEFENCE", status="REPORTED",
         head="Houthi missile downed over Riyadh, 3rd night",
         deck="Air defences intercepted the missile over the Saudi capital."),
    dict(n=5, kind="jet", kicker="MIDDLE EAST · HORMUZ", status="CLAIM",
         head="US F-16 down near Hormuz off Oman",
         deck="Pilot ejected and was rescued by a drone boat; cause is disputed."),
    dict(n=6, kind="tunnel", kicker="ASIA · DISASTER", status="CONFIRMED",
         head="Fujian tunnel truck fire kills 26",
         deck="Blaze in a Fujian highway tunnel."),
    dict(n=7, kind="mine", kicker="ASIA · ATTACK", status="REPORTED",
         head="Reko Diq mine attack: 5 killed, hostages held",
         deck="About 24-30 hostages, including foreigners, were reported taken."),
    dict(n=8, kind="coin", kicker="GLOBAL · MARKETS", status="REPORTED",
         head="Bitcoin slides below $50k",
         deck="Roughly $41-45k intraday."),
    dict(n=9, kind="pylon", kicker="EUROPE · ENERGY", status="CONFIRMED",
         head="Ukraine faces all-day power cuts",
         deck="Grid strikes forced sweeping outages across the country."),
    dict(n=10, kind="forum", kicker="MIDDLE EAST · DIPLOMACY", status="REPORTED",
         head="Doha Forum opens amid Iran-US stalemate",
         deck="Araghchi attends as diplomacy shows no breakthrough."),
    dict(n=11, kind="tanker", kicker="MIDDLE EAST · SHIPPING", status="REPORTED",
         head="Tankers hit and ablaze off Fujairah",
         deck="Fires were reported near Hormuz off the UAE coast."),
    dict(n=12, kind="dome", kicker="EUROPE · INCIDENT", status="REPORTED",
         head="Sarov explosion kills 5; radiation normal",
         deck="Officials reported normal radiation after the blast."),
    dict(n=13, kind="flags", kicker="MIDDLE EAST · POLITICS", status="REPORTED",
         head="Hezbollah's Qassem launches protest campaign",
         deck="The movement rallies supporters in a new pressure drive."),
]

ALSO = [
    (14, "Farasan pier hit, limited damage reported", "REPORTED"),
    (15, "Kaniv dam hit claim; traffic closed", "CLAIM"),
    (16, "Waltz named White House press secretary", "REPORTED"),
    (17, "China-linked hackers claim Artex breach; China denies", "CLAIM"),
    (18, "Gambia's marbles: how the vote is cast", "CONFIRMED"),
    (19, "Quantum/AI encryption fears hit crypto", "REPORTED"),
    (20, "Reko Diq: 950+ people secured", "REPORTED"),
    (21, "Hormuz cause disputed: friendly-fire vs SAM belief", "CLAIM"),
    (22, "Bolton gets 6 months prison", "4 DEC FINAL"),
    (23, "US jobs fall 6,000 in November", "4 DEC FINAL"),
    (24, "Tunisia migrants: 23 dead", "4 DEC FINAL"),
]

KPIS = [("1.15M", "Gambia voters"), ("4", "killed Kyiv/Kaniv"),
        ("123", "drones launched"), ("26", "dead in Fujian"),
        ("5 + ~30", "Reko Diq toll/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]

def scene(parent, box, kind):
    # Draw on a tile so scene shapes can never spill outside their card.
    tile = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (200, 210, 220))
    draw = ImageDraw.Draw(tile)
    x0, y0 = 0, 0; x1, y1 = tile.size; w, h = x1, y1
    skies = {"ballot": (250, 205, 120), "kyiv": (38, 48, 84), "fort": (196, 214, 226),
              "shield": (24, 34, 64), "jet": (150, 196, 220), "tunnel": (70, 62, 58),
              "mine": (222, 190, 150), "coin": (28, 34, 48), "pylon": (96, 116, 140),
              "forum": (214, 226, 232), "tanker": (120, 170, 200), "dome": (180, 196, 204),
              "flags": (236, 220, 180)}
    draw.rectangle(box, fill=skies.get(kind, (200, 210, 220)))
    ground = y1 - int(h * 0.22)
    if kind == "ballot":
        draw.ellipse([x0 + w * .68, y0 + 14, x0 + w * .68 + 58, y0 + 72], fill=AMBER)
        draw.rectangle([x0, ground, x1, y1], fill=(146, 96, 52))
        for i, c in enumerate([(196, 38, 44), (16, 92, 102), (242, 178, 62)]):
            bx = x0 + 36 + i * (w // 3)
            draw.rounded_rectangle([bx, ground - 74, bx + 92, ground + 26], 8, fill=(250, 244, 228), outline=DARK, width=3)
            draw.rectangle([bx + 22, ground - 62, bx + 70, ground - 52], fill=DARK)
            draw.ellipse([bx + 34, ground - 34, bx + 58, ground - 10], fill=c)
            draw.ellipse([bx + 30, ground - 112, bx + 62, ground - 80], fill=c, outline=DARK, width=2)
    elif kind in ("kyiv", "shield"):
        draw.rectangle([x0, ground, x1, y1], fill=(20, 24, 40))
        for i in range(7):
            bx = x0 + 14 + i * (w // 7); bh = 52 + (i * 37) % 78
            draw.rectangle([bx, ground - bh, bx + w // 9, ground], fill=(52, 64, 96))
            for r in range(3):
                draw.rectangle([bx + 8, ground - bh + 10 + r * 22, bx + 20, ground - bh + 20 + r * 22], fill=AMBER)
        for i in range(4):
            sx, sy = x0 + 30 + i * w // 4, y0 + 18 + (i % 2) * 26
            draw.line([sx, sy, sx + 74, sy + 52], fill=(255, 150, 80), width=5)
            draw.ellipse([sx + 66, sy + 44, sx + 88, sy + 66], fill=(255, 210, 120))
        if kind == "shield":
            draw.arc([x0 + w * .3, y0 + 8, x0 + w * .75, y0 + h * .95], 180, 360, fill=(120, 220, 255), width=7)
    elif kind == "fort":
        draw.rectangle([x0, ground, x1, y1], fill=(150, 140, 96))
        draw.rectangle([x0 + w * .18, ground - 84, x0 + w * .82, ground], fill=(238, 232, 214), outline=DARK, width=3)
        draw.polygon([(x0 + w * .12, ground - 84), (x0 + w * .5, ground - 122), (x0 + w * .88, ground - 84)], fill=(120, 70, 54))
        for i in range(5):
            cx = x0 + w * (.26 + i * .12)
            draw.rectangle([cx, ground - 74, cx + 14, ground - 8], fill=(255, 255, 255), outline=GREY)
        draw.rectangle([x0 + w * .47, ground - 58, x0 + w * .55, ground], fill=INK)
    elif kind == "jet":
        draw.rectangle([x0, ground - 8, x1, y1], fill=(36, 110, 150))
        for i in range(6):
            draw.arc([x0 + i * w // 5, ground + 8, x0 + i * w // 5 + 70, ground + 34], 0, 180, fill=(190, 225, 240), width=3)
        jx, jy = x0 + w * .18, y0 + h * .36
        draw.polygon([(jx, jy), (jx + w * .72, jy + 14), (jx + w * .34, jy + 30), (jx + w * .1, jy + 48)], fill=(70, 82, 96))
        draw.polygon([(jx + w * .3, jy + 12), (jx + w * .48, jy - 24), (jx + w * .58, jy + 14)], fill=(52, 64, 78))
        draw.ellipse([jx + w * .52, jy + 6, jx + w * .68, jy + 20], fill=(170, 220, 245))
        draw.line([x0 + 4, jy + 42, jx - 6, jy + 24], fill=(255, 255, 255), width=5)
    elif kind == "tunnel":
        draw.rectangle(box, fill=(84, 76, 70))
        draw.pieslice([x0 + w * .16, y0 + 8, x0 + w * .84, y1 + h * .5], 180, 360, fill=(30, 28, 28))
        draw.rectangle([x0 + w * .16, y0 + h * .42, x0 + w * .84, y1], fill=(30, 28, 28))
        for i, c in enumerate([(255, 120, 40), (255, 180, 60), (220, 60, 40)]):
            fx = x0 + w * (.36 + i * .13)
            draw.polygon([(fx, ground + 16), (fx + 26, ground - 74 - i * 14), (fx + 52, ground + 16)], fill=c)
        draw.rectangle([x0 + w * .3, ground + 8, x0 + w * .72, ground + 30], fill=(40, 40, 44))
    elif kind == "mine":
        draw.polygon([(x0, ground + 20), (x0 + w * .42, y0 + 22), (x0 + w * .72, ground + 20)], fill=(150, 104, 70))
        draw.polygon([(x0 + w * .45, ground + 20), (x0 + w * .78, y0 + 52), (x1, ground + 20)], fill=(176, 128, 84))
        draw.rectangle([x0, ground + 14, x1, y1], fill=(120, 84, 54))
        draw.rectangle([x0 + w * .36, ground - 34, x0 + w * .52, ground + 18], fill=(52, 40, 32))
        draw.line([x0 + w * .44, ground - 34, x0 + w * .44, y0 + 30], fill=DARK, width=4)
    elif kind == "coin":
        for i in range(9):
            px = x0 + 18 + i * (w - 36) // 8
            py = y0 + h * .3 + (i * 29) % 46 + i * 4
            if i:
                draw.line([prev, (px, py)], fill=(255, 110, 100), width=5)
            prev = (px, py)
        cx, cy, r = x0 + w * .5, y0 + h * .46, min(52, w // 2 - 8)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER, outline=(255, 230, 170), width=6)
        font = F(SANS_B, 62); tw = draw.textlength("B", font=font)
        draw.text((cx - tw / 2, cy - 38), "B", font=font, fill=(120, 74, 10))
    elif kind == "pylon":
        draw.rectangle([x0, ground, x1, y1], fill=(64, 78, 70))
        cx = x0 + w // 2
        draw.line([cx - 52, ground, cx, y0 + 22], fill=DARK, width=6)
        draw.line([cx + 52, ground, cx, y0 + 22], fill=DARK, width=6)
        draw.line([cx - 86, y0 + 44, cx + 86, y0 + 44], fill=DARK, width=6)
        draw.line([cx - 66, y0 + 76, cx + 66, y0 + 76], fill=DARK, width=5)
        for s in (-1, 1):
            draw.line([x0 if s < 0 else x1, y0 + 30, cx + s * 86, y0 + 44], fill=(240, 240, 240), width=3)
        draw.polygon([(cx + 74, y0 + 18), (cx + 44, y0 + 78), (cx + 66, y0 + 78), (cx + 48, y0 + 124), (cx + 96, y0 + 62), (cx + 72, y0 + 62)], fill=(255, 220, 80))
    elif kind == "forum":
        draw.rectangle([x0, ground, x1, y1], fill=(170, 160, 140))
        draw.polygon([(x0 + 24, y0 + 58), (x0 + w // 2, y0 + 14), (x1 - 24, y0 + 58)], fill=TEAL)
        for i in range(6):
            cx = x0 + 40 + i * (w - 80) // 5
            draw.rectangle([cx - 11, y0 + 66, cx + 11, ground], fill=(250, 248, 240), outline=GREY, width=2)
        draw.rectangle([x0 + 24, ground - 8, x1 - 24, ground + 6], fill=TEAL)
    elif kind == "tanker":
        draw.rectangle([x0, ground - 6, x1, y1], fill=(34, 104, 146))
        draw.polygon([(x0 + 28, ground - 28), (x1 - 28, ground - 28), (x1 - 66, ground + 12), (x0 + 62, ground + 12)], fill=(52, 58, 66))
        draw.rectangle([x0 + w * .62, ground - 78, x0 + w * .8, ground - 28], fill=(238, 238, 232))
        for i in range(3):
            fx = x0 + w * (.3 + i * .12)
            draw.polygon([(fx, ground - 28), (fx + 20, ground - 92 - i * 12), (fx + 42, ground - 28)], fill=(255, 130, 44) if i % 2 else (255, 190, 70))
    elif kind == "dome":
        draw.rectangle([x0, ground, x1, y1], fill=(116, 128, 118))
        draw.pieslice([x0 + w * .24, y0 + 26, x0 + w * .76, ground + 70], 180, 360, fill=(236, 240, 242), outline=GREY, width=3)
        draw.rectangle([x0 + w * .24, ground - 34, x0 + w * .76, ground], fill=(214, 220, 222))
        draw.ellipse([x0 + w * .44, y0 + 16, x0 + w * .6, y0 + 62], fill=(150, 150, 150))
        draw.ellipse([x0 + w * .48, y0 + 4, x0 + w * .58, y0 + 34], fill=(180, 180, 180))
    elif kind == "flags":
        draw.rectangle([x0, ground, x1, y1], fill=(150, 124, 92))
        for i, c in enumerate([(196, 38, 44), (16, 92, 102), (242, 178, 62), (196, 38, 44)]):
            fx = x0 + 36 + i * (w - 72) // 3
            draw.line([fx, ground + 18, fx, y0 + 26], fill=DARK, width=5)
            draw.polygon([(fx, y0 + 26), (fx + 64, y0 + 42), (fx, y0 + 62)], fill=c)
        for i in range(8):
            hx = x0 + 30 + i * (w - 60) // 7
            draw.ellipse([hx - 13, ground - 18, hx + 13, ground + 8], fill=(90, 64, 48))

    parent._image.paste(tile, (box[0], box[1]))

def status_color(status):
    return {"CONFIRMED": (22, 122, 74), "REPORTED": (178, 110, 16),
            "CLAIM": (150, 44, 120)}.get(status, GREY)

# Rough land boxes (lon0, lon1, lat0, lat1) for a dot-grid world map.
LAND = [(-168, -140, 55, 72), (-140, -95, 42, 72), (-125, -66, 25, 50),
        (-117, -86, 14, 32), (-82, -60, -10, 10), (-70, -40, -28, 2),
        (-72, -52, -52, -24), (-10, 32, 38, 62), (5, 42, 55, 71),
        (-17, 32, 4, 34), (8, 42, -12, 12), (14, 36, -35, -6),
        (36, 62, 12, 42), (44, 90, 42, 72), (88, 142, 38, 72),
        (68, 90, 8, 36), (92, 122, 6, 34), (112, 154, -38, -12),
        (122, 146, 30, 46), (95, 140, -8, 6)]
# Pins as (story, longitude, latitude).
PINS = [(1, -15, 13, 0, 0), (2, 30, 50, -8, -14), (3, -97, 31, 0, 0),
        (4, 47, 24, -20, 12), (5, 57, 27, 14, -16), (6, 118, 26, 0, 0),
        (7, 61, 29, 34, -4), (9, 34, 47, 16, -8), (10, 51, 25, -2, 20),
        (11, 56, 25, 20, 10), (12, 43, 55, 18, -16), (13, 36, 34, -18, 8)]

def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 14, fill=(196, 222, 232), outline=LINE, width=2)
    draw.text((x0 + 18, y0 + 12), "WHERE IT HAPPENED", font=F(SANS_B, 21), fill=INK)
    draw.text((x0 + 18, y0 + 40), "Pins match story numbers", font=F(SANS, 16), fill=GREY)
    mx0, my0, mx1, my1 = x0 + 16, y0 + 66, x1 - 16, y1 - 14
    for gy in range(my0 + 4, my1, 12):
        lat = 78 - (gy - my0) / (my1 - my0) * 138
        for gx in range(mx0 + 4, mx1, 12):
            lon = -180 + (gx - mx0) / (mx1 - mx0) * 360
            if any(a <= lon <= b and c <= lat <= d_ for a, b, c, d_ in LAND):
                draw.ellipse([gx - 4, gy - 4, gx + 4, gy + 4], fill=(104, 156, 110))
    for n, lon, lat, dx, dy in PINS:
        cx = mx0 + (lon + 180) / 360 * (mx1 - mx0) + dx
        cy = my0 + (78 - lat) / 138 * (my1 - my0) + dy
        draw.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=RED, outline=(255, 255, 255), width=2)
        font = F(SANS_B, 16); t = str(n)
        draw.text((cx - draw.textlength(t, font=font) / 2, cy - 10), t, font=font, fill=(255, 255, 255))

def render(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Masthead: dark teal, giant serif date, cream count box at right.
    d.rectangle([0, 0, W, 148], fill=INK)
    d.rectangle([0, 0, 18, 148], fill=AMBER)
    d.text((42, 16), "SATURDAY  ·  WORLD IN ONE PAGE", font=F(SANS_B, 22), fill=AMBER)
    d.text((40, 44), "5 December 2026", font=F(SERIF, 76), fill=CREAM)
    d.rounded_rectangle([1236, 20, 1564, 128], 14, fill=CREAM)
    d.text((1262, 32), "24 STORIES", font=F(SANS_B, 40), fill=INK)
    d.text((1264, 82), "13 PICTURED · 6 REGIONS", font=F(SANS_B, 20), fill=RED)
    # Red ticker.
    d.rectangle([0, 148, W, 184], fill=RED)
    ticker = "GAMBIA VOTES  |  KYIV BARRAGE  |  FORT HOOD 1PM CST  |  HORMUZ F-16 DOWN  |  BITCOIN BELOW $50K  |  FUJIAN FIRE KILLS 26"
    d.text((42, 156), ticker, font=fit(d, ticker, SANS_B, 21, 1516, 1), fill=(255, 255, 255))
    # KPI strip.
    d.rectangle([28, 196, 1572, 272], fill=(252, 238, 205), outline=LINE, width=2)
    kw = 1544 / 7
    for i, (num, label) in enumerate(KPIS):
        kx = 28 + i * kw
        if i:
            d.line([kx, 206, kx, 262], fill=LINE, width=2)
        nf = fit(d, num, SERIF, 34, kw - 16, 1)
        d.text((kx + (kw - d.textlength(num, font=nf)) / 2, 202), num, font=nf, fill=INK)
        lf = fit(d, label, SANS_B, 15, kw - 12, 2)
        ly = 242
        for line in wrap(d, label, lf, kw - 12)[:2]:
            d.text((kx + (kw - d.textlength(line, font=lf)) / 2, ly), line, font=lf, fill=GREY)
            ly += 17
    # Three big heroes.
    hy, hh, hw = 286, 418, 509
    for i, s in enumerate(HEROES):
        x = 28 + i * (hw + 8)
        d.rounded_rectangle([x, hy, x + hw, hy + hh], 14, fill=(255, 253, 247), outline=LINE, width=2)
        scene(d, (x + 12, hy + 12, x + hw - 12, hy + 180), s["kind"])
        num_badge(d, x + 22, hy + 22, s["n"])
        y = hy + 192
        d.text((x + 20, y), s["kicker"], font=F(SANS_B, 17), fill=TEAL)
        pill(d, x + hw - 148, y - 4, s["status"], status_color(s["status"]))
        y += 30
        hf = fit(d, s["head"], SERIF, 37, hw - 40, 3)
        y = text_block(d, (x + 20, y), s["head"], hf, DARK, hw - 40, int(hf.size * 1.12), 3)
        y += 6
        y = text_block(d, (x + 20, y), s["deck"], F(SANS, 19), (58, 62, 64), hw - 40, 24, 3)
        d.rectangle([x + 14, hy + hh - 52, x + hw - 14, hy + hh - 12], fill=(238, 246, 246))
        text_block(d, (x + 24, hy + hh - 46), s["why"], F(SANS_B, 15), INK, hw - 48, 19, 2)
    # Map left, date-check right (unique geometry for this account).
    draw_map(d, (28, 718, 948, 988))
    d.rounded_rectangle([962, 718, 1572, 988], 14, fill=INK)
    d.text((990, 736), "DATE CHECK", font=F(SANS_B, 30), fill=AMBER)
    dc = ("Leads are 5 December stories. Bolton, US jobs and Tunisia are "
          "4 December finals (22-24), kept out of the leads.")
    y = text_block(d, (990, 778), dc, F(SANS, 21), CREAM, 552, 28, 4)
    dc2 = "Hormuz cause and the Kaniv dam hit are labelled CLAIM, not settled fact."
    text_block(d, (990, y + 12), dc2, F(SANS_B, 20), (255, 214, 150), 552, 27, 3)
    # Ten pictured cards, five across, big type.
    cy, cw, ch = 1002, 299, 160
    for i, s in enumerate(CARDS):
        x = 28 + (i % 5) * (cw + 12); y = cy + (i // 5) * (ch + 12)
        d.rounded_rectangle([x, y, x + cw, y + ch], 12, fill=(255, 253, 247), outline=LINE, width=2)
        scene(d, (x + 10, y + 10, x + 108, y + ch - 10), s["kind"])
        num_badge(d, x + 16, y + 16, s["n"], TEAL)
        tx = x + 120
        d.text((tx, y + 12), s["kicker"].split(" · ")[0], font=F(SANS_B, 14), fill=TEAL)
        hf = fit(d, s["head"], SERIF, 22, cw - 132, 3)
        ty = text_block(d, (tx, y + 34), s["head"], hf, DARK, cw - 132, int(hf.size * 1.1), 3)
        room = max(0, (y + ch - 40 - ty) // 18)
        if room:
            text_block(d, (tx, ty + 3), s["deck"], F(SANS, 14), (70, 74, 76), cw - 132, 18, int(room))
        pill(d, tx, y + ch - 34, s["status"], status_color(s["status"]))
    # Also strip: numbered, three columns.
    ay = 1346
    d.rectangle([28, ay, 1572, ay + 154], fill=(255, 253, 247), outline=LINE, width=2)
    d.text((48, ay + 12), "ALSO TODAY", font=F(SANS_B, 24), fill=RED)
    d.text((250, ay + 16), "numbered · status-labelled", font=F(SANS, 17), fill=GREY)
    for i, (n, title, status) in enumerate(ALSO):
        col, row = i // 4, i % 4
        x = 48 + col * 512; y = ay + 50 + row * 26
        d.ellipse([x, y, x + 24, y + 24], fill=INK)
        font = F(SANS_B, 14); t = str(n)
        d.text((x + 12 - d.textlength(t, font=font) / 2, y + 3), t, font=font, fill=(255, 255, 255))
        tf = fit(d, title, SANS_B, 16, 486, 1)
        d.text((x + 32, y + 2), title, font=tf, fill=DARK)
    # Footer legend.
    d.rectangle([0, 1514, W, H], fill=INK)
    foot = ("Sources: wire and aggregator reports, cross-checked.  "
            "CONFIRMED = established  ·  REPORTED = attributed reports  ·  CLAIM = disputed")
    d.text((42, 1532), foot, font=fit(d, foot, SANS_B, 19, 1516, 1), fill=CREAM)
    d.text((42, 1562), "Saturday 5 December 2026 · 24 stories · 13 pictured · pins match numbers",
           font=F(SANS, 18), fill=AMBER)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img.save(path, optimize=True)
    return path

if __name__ == "__main__":
    render(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    print("entry.png written")
