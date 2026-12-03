#!/usr/bin/env python3
"""Render the Thursday 3 December 2026 news front page (1024x1024).

Draws a dense newspaper front page with Pillow only. All layout, text and
artwork are drawn in code; no photos are used. Output: entry.png next to
this file. Rendering is deterministic: same input, same bytes.

42 verified stories, every one first reported on 3 December 2026 (UTC):
3 lead cards + 10 more cards + 29 one-liners. 14 regions.
"""

import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---- palette ----
CREAM = (246, 241, 227)
PAPER = (252, 249, 240)
NAVY = (16, 28, 58)
NAVY2 = (28, 48, 92)
RED = (178, 34, 34)
DARKRED = (128, 20, 20)
GOLD = (212, 175, 55)
INK = (24, 24, 24)
GREY = (90, 90, 90)
LINE = (120, 110, 88)
TAN = (222, 205, 165)
TAN2 = (205, 186, 140)
BLUE = (52, 96, 168)
TEAL = (32, 128, 128)
GREEN = (46, 125, 50)


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap_text(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None, max_lines=None):
    """Draw lines top-down; returns the y just below the last drawn line."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label, fg, bg):
    """Small rounded confidence/source badge; returns its right edge."""
    fnt = SANS_B(8)
    pad = 4
    w = int(fnt.getlength(label)) + pad * 2
    h = 13
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=bg)
    draw.text((x + pad, y + 2), label, font=fnt, fill=fg)
    return x + w


def num_disc(draw, cx, cy, n, r=11, fill=RED, fg=(255, 255, 255)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    fnt = SANS_B(11)
    tw = fnt.getlength(str(n))
    draw.text((cx - tw / 2, cy - 8), str(n), font=fnt, fill=fg)


# ---------------------------------------------------------------- scenes
# Every scene is a small band of simple Pillow shapes, drawn per card.
# Each one carries a fact: a number, a chart, a label.

def scene_tollbars(d, x, y, w, h):
    """Kyiv toll: bars for Kyiv 10, Kharkiv 6, elsewhere 8 = 24."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 38))
    bars = [("KYIV", 10, (220, 60, 60)), ("KHARKIV", 6, (240, 170, 60)),
            ("REST", 8, (120, 170, 220))]
    bx = x + 196
    for name, v, col in bars:
        bh = int(v * 2.2)
        d.rectangle([bx, y + h - 4 - bh, bx + 26, y + h - 4], fill=col)
        d.text((bx, y + h - 4 - bh - 12), str(v), font=SANS_B(10), fill=(255, 255, 255))
        d.text((bx - 2, y + h - 13), name, font=SANS_B(7), fill=(200, 200, 200))
        bx += 40
    for dx, dy in [(x + 40, y + 16), (x + 78, y + 30)]:
        d.line([dx - 7, dy, dx + 7, dy], fill=(255, 255, 255), width=2)
        d.line([dx, dy - 5, dx, dy + 5], fill=(255, 255, 255), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 80, 80))


def scene_medal(d, x, y, w, h):
    """Nobel medal: gold disc + ribbon."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 110))
    cx, cy = x + w - 70, y + h // 2 + 2
    d.polygon([(cx - 34, y + 2), (cx - 14, y + 2), (cx - 24, cy - 12),
               (cx - 44, cy - 12)], fill=RED)
    d.polygon([(cx + 34, y + 2), (cx + 14, y + 2), (cx + 24, cy - 12),
               (cx + 44, cy - 12)], fill=DARKRED)
    d.ellipse([cx - 22, cy - 18, cx + 22, cy + 22], fill=GOLD, outline=(255, 255, 255), width=2)
    d.text((cx - 4, cy - 8), "N", font=SERIF_B(20), fill=NAVY)


def scene_fire(d, x, y, w, h):
    """Papua unrest: burning building + flame."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 20, 30))
    d.rectangle([x + 210, y + 16, x + 270, y + h - 4], fill=(90, 60, 40))
    for wy in range(y + 22, y + h - 8, 10):
        for wx in range(x + 216, x + 264, 12):
            d.rectangle([wx, wy, wx + 6, wy + 6], fill=(255, 210, 90))
    fx, fy = x + 250, y + 8
    d.polygon([(fx - 16, fy + 10), (fx, fy - 10), (fx + 8, fy + 2),
               (fx + 16, fy + 10)], fill=(255, 140, 0))
    d.polygon([(fx - 9, fy + 10), (fx, fy - 2), (fx + 9, fy + 10)], fill=(255, 220, 60))
    for sx, sy, r in [(x + 290, y + 8, 6), (x + 302, y + 4, 8), (x + 312, y + 10, 5)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 150))


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 110))
    for i in range(5):
        cx = x + 12 + i * 34
        d.rectangle([cx, y + 8, cx + 16, y + h - 4], fill=(235, 230, 215))
    d.rectangle([x + 6, y + 3, x + w - 6, y + 8], fill=(235, 230, 215))
    d.polygon([(x + w / 2 - 24, y + 3), (x + w / 2 + 24, y + 3),
               (x + w / 2, y)], fill=(235, 230, 215))


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(36, 84, 120))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(24, 60, 92))
    d.polygon([(x + 14, y + h - 6), (x + w - 14, y + h - 6),
               (x + w - 30, y + h - 13), (x + 30, y + h - 13)],
              fill=(150, 40, 40))
    for i, col in enumerate([(220, 120, 40), (60, 160, 90), (220, 120, 40)]):
        d.rectangle([x + 34 + i * 40, y + h - 21, x + 34 + i * 40 + 36,
                     y + h - 13], fill=col, outline=(255, 255, 255))
    d.rectangle([x + w - 52, y + 2, x + w - 40, max(y + 8, y + h - 21)],
                fill=(230, 230, 230))


def scene_vote(d, x, y, w, h):
    """Bougainville vote: NO bar (76%) vs YES bar, 3/4 threshold line.
    Fits the 22px mid band: bars sit right of the label chip, no text."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 60, 44))
    bx0, bw = x + 62, w - 72
    d.rectangle([bx0, y + 4, bx0 + int(bw * 81 / 106), y + 10], fill=(220, 60, 60))
    d.rectangle([bx0, y + 13, bx0 + int(bw * 25 / 106), y + 19], fill=(60, 160, 90))
    tx = bx0 + int(bw * 0.75)
    d.line([tx, y + 2, tx, y + 20], fill=GOLD, width=2)


def scene_satellite(d, x, y, w, h):
    """Orbital weapon test: satellite on an orbit ring."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 34))
    for sx, sy in [(x + 30, y + 8), (x + 70, y + 26), (x + 120, y + 6),
                   (x + 170, y + 24)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    d.ellipse([x + 10, y + 4, x + w - 10, y + h - 4], outline=(90, 120, 200), width=1)
    cx, cy = x + w - 60, y + 14
    d.rectangle([cx - 16, cy - 4, cx - 5, cy + 4], fill=(70, 130, 200))
    d.rectangle([cx + 5, cy - 4, cx + 16, cy + 4], fill=(70, 130, 200))
    d.rectangle([cx - 5, cy - 6, cx + 5, cy + 6], fill=(220, 220, 220))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=RED)


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 160, 200))
    d.polygon([(x + 30, y + 8), (x + 90, y + 8), (x + 60, y + 1)], fill=(150, 60, 40))
    d.rectangle([x + 34, y + 8, x + 86, y + h - 8], fill=(240, 225, 200))
    d.rectangle([x + 52, y + 14, x + 68, y + h - 8], fill=(90, 60, 30))
    for wy in (y + h - 7,):
        for wx in range(x + 4, x + w - 10, 22):
            d.arc([wx, wy, wx + 22, wy + 8], 180, 360, fill=(255, 255, 255), width=2)
    for rx in range(x + 8, x + w - 6, 18):
        d.line([rx, y + 1, rx - 4, y + 7], fill=(220, 235, 245), width=2)


def scene_jets(d, x, y, w, h):
    """China-Japan patrols: two jets over a disputed island."""
    d.rectangle([x, y, x + w, y + h], fill=(36, 84, 120))
    d.polygon([(x + 120, y + h - 4), (x + 140, y + h - 16), (x + 168, y + h - 16),
               (x + 190, y + h - 4)], fill=(60, 120, 70))
    d.rectangle([x + 150, y + h - 24, x + 154, y + h - 16], fill=(200, 60, 60))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(24, 60, 92))
    for jx, jy, col in [(x + 30, y + 10, (255, 255, 255)), (x + 90, y + 22, (255, 200, 60))]:
        d.polygon([(jx, jy), (jx + 26, jy + 5), (jx, jy + 10)], fill=col)
        d.polygon([(jx + 8, jy + 2), (jx + 14, jy - 4), (jx + 18, jy + 3)], fill=col)


def scene_building(d, x, y, w, h):
    """Cape Town funeral home: grey block."""
    d.rectangle([x, y, x + w, y + h], fill=(70, 70, 80))
    d.rectangle([x + 16, y + 8, x + 96, y + h - 4], fill=(200, 200, 210))
    for wy in range(y + 14, y + h - 8, 12):
        for wx in range(x + 24, x + 88, 16):
            d.rectangle([wx, wy, wx + 8, wy + 7], fill=(60, 60, 70))
    d.rectangle([x + 50, y + h - 14, x + 64, y + h - 4], fill=(40, 40, 50))


def scene_grain(d, x, y, w, h):
    """Famine: empty bowl + wheat stalk."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 120, 60))
    d.pieslice([x + 30, y + 8, x + 110, y + h - 2], 0, 180, fill=(240, 230, 210))
    d.rectangle([x + 30, y + 8, x + 110, y + 12], fill=(240, 230, 210))
    for wy in range(y + 2, y + 12, 4):
        d.ellipse([x + 140, wy, x + 150, wy + 4], fill=(255, 220, 90))
        d.ellipse([x + 156, wy, x + 166, wy + 4], fill=(255, 220, 90))
    d.line([x + 148, y + 12, x + 148, y + h - 6], fill=(200, 170, 60), width=2)


def scene_label(d, x, y, w, h):
    """Ultra-processed food: a label stamped UPF."""
    d.rectangle([x, y, x + w, y + h], fill=(96, 30, 30))
    d.rectangle([x + 20, y + 4, x + 120, y + h - 4], fill=(255, 255, 255))
    d.text((x + 28, y + 6), "NUTRITION", font=SANS_B(8), fill=INK)
    for i in range(4):
        d.line([x + 28, y + 18 + i * 5, x + 112, y + 18 + i * 5], fill=(150, 150, 150), width=1)
    d.rounded_rectangle([x + 130, y + 8, x + 188, y + h - 8], radius=4,
                        outline=GOLD, width=2)
    d.text((x + 136, y + 10), "UPF", font=SANS_B(13), fill=GOLD)


def scene_basketball(d, x, y, w, h):
    """NBA: hoop + ball, 129-123."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 44))
    d.rectangle([x + 10, y + 4, x + w - 10, y + h - 4], outline=(255, 255, 255), width=2)
    d.rectangle([x + w - 60, y + 6, x + w - 16, y + 10], fill=(255, 255, 255))
    d.arc([x + w - 56, y + 10, x + w - 20, y + 26], 0, 180, fill=(255, 140, 0), width=3)
    cx, cy = x + 60, y + h // 2 + 2
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(255, 140, 0),
              outline=(255, 255, 255), width=2)
    d.line([cx - 13, cy, cx + 13, cy], fill=(255, 255, 255), width=1)
    d.line([cx, cy - 13, cx, cy + 13], fill=(255, 255, 255), width=1)
    d.arc([cx - 13, cy - 13, cx + 13, cy + 13], 300, 60, fill=(255, 255, 255), width=1)


# ---------------------------------------------------------------- content

LEADS = [
    dict(n=1, city="KYIV, UKRAINE", badge="CONFIRMED · AFP / BBC",
         head="Berlin summons envoy as Kyiv toll hits 24",
         deck="German embassy damaged; opera house hit; six die at a "
               "Kharkiv bus station. Why it matters: a second embassy hit "
               "in two days.",
         src="AFP · BBC · Washington Post", scene=scene_tollbars,
         big="24", tag="KILLED · EMBASSY HIT", region="Eastern Europe",
         field="War in Ukraine"),
    dict(n=2, city="OSLO, NORWAY", badge="CONFIRMED · REUTERS",
         head="Nobel chair ousted 8 days before ceremony",
         deck="Labour drops Frydnes with no reason; Stålsett nominated. "
               "Prize goes to Navi Pillay on 10 Dec — the committee's "
               "independence is now in question.",
         src="Reuters · The Independent · CNN", scene=scene_medal,
         big="8 DAYS", tag="TO THE CEREMONY", region="Northern Europe",
         field="Nobel Prize"),
    dict(n=3, city="JAYAPURA, PAPUA", badge="CONFIRMED · REUTERS",
         head="Papua riots toll rises to 10",
         deck="Six dead in Jayapura, four in Nduga; buildings torched in "
               "Wamena and Sorong. Prabowo orders an inquiry as troops "
               "restore order.",
         src="Reuters · Komnas HAM", scene=scene_fire,
         big="10", tag="DEAD · INQUIRY ORDERED", region="SE Asia",
         field="Riots"),
]

MIDS = [
    dict(n=4, city="BRUSSELS", badge="OFFICIAL · GUARDIAN", label="SPREAD?",
         head="Rubio warns Ukraine war could spread",
         deck="NATO ministers split on shooting down missiles over Ukraine; no consensus.",
         src="Guardian · PBS", scene=scene_parliament,
         region="Western Europe", field="NATO"),
    dict(n=5, city="TEHRAN", badge="CLAIM · TIMES OF ISRAEL", label="85.8%",
         head="Iran vows to break US blockade",
         deck="Inflation 85.8%; rial at 305,200 to the dollar; 33 ship strikes in November.",
         src="Times of Israel · Guardian", scene=scene_ship,
         region="Middle East", field="Iran"),
    dict(n=6, city="PORT MORESBY", badge="CONFIRMED · ABC", label="81–25",
         head="PNG rejects Bougainville independence",
         deck="Vote falls short of the three-quarters bar; 97.7% backed independence in 2019.",
         src="ABC · Guardian", scene=scene_vote,
         region="Oceania", field="Referendum"),
    dict(n=7, city="WASHINGTON", badge="OFFICIAL · BBC", label="ORBIT",
         head="Pentagon confirms China space-weapon test",
         deck="October test in low orbit; US admitted its own orbital weapons in September.",
         src="BBC · CNN", scene=scene_satellite,
         region="North America", field="Space"),
    dict(n=8, city="KATHMANDU", badge="CONFIRMED · THE HINDU", label="5,366",
         head="Nepal declares ~4,000 flood missing dead",
         deck="August glacier-collapse floods now the year's deadliest; toll 5,366.",
         src="The Hindu · BBC", scene=scene_flood,
         region="South Asia", field="Floods"),
    dict(n=9, city="BEIJING", badge="REPORTED · SCMP", label="35H",
         head="China flies combat patrols near Japan",
         deck="35-hour coastguard standoff at Senkaku; Tokyo rejects Beijing's claims.",
         src="SCMP · Bloomberg", scene=scene_jets,
         region="East Asia", field="East China Sea"),
    dict(n=10, city="CAPE TOWN", badge="CONFIRMED · BBC", label="122",
         head="122 bodies found in funeral home",
         deck="Police open fraud probe; some bodies were cremated two years ago.",
         src="BBC", scene=scene_building,
         region="Southern Africa", field="Fraud"),
    dict(n=11, city="KHARTOUM", badge="CONFIRMED · AP / UN", label="19M",
         head="UAE quits Sudan Quad; famine warning",
         deck="19m face acute hunger in Sudan; aid $2.8bn short.",
         src="AP · Al Jazeera · UN", scene=scene_grain,
         region="North Africa", field="Famine"),
    dict(n=12, city="WASHINGTON", badge="OFFICIAL · REUTERS", label="1ST",
         head="US defines ultra-processed food",
         deck="First federal definition; RFK Jr says it will shape labels; 30-day consultation.",
         src="Reuters · NYT", scene=scene_label,
         region="North America", field="Food"),
    dict(n=13, city="NEW ORLEANS", badge="CONFIRMED · FIELD LEVEL", label="129–123",
         head="Doncic's 91st triple-double lifts Lakers",
         deck="Lakers beat Pelicans 129–123; Hyland's buzzer-beater lifts Timberwolves.",
         src="Field Level Media", scene=scene_basketball,
         region="North America", field="Basketball"),
]

UTC_STRIP = [
    ("03:18", "Papua toll 10"),
    ("05:05", "Kyiv toll 24"),
    ("06:00", "Nobel chair out"),
    ("MORNING", "Gaza tents flood"),
    ("MIDDAY", "China patrols"),
    ("13:15", "ADP: 76,000 jobs"),
    ("TODAY", "Huang testifies"),
]

NUMBERS = [
    ("24", "killed in Ukraine strikes"),
    ("5,366", "dead in Nepal floods"),
    ("85.8%", "Iran inflation"),
    ("81–25", "PNG rejects Bougainville"),
    ("$3,673", "gold, +2.7%"),
    ("91", "Doncic's triple-doubles"),
]

# 29 one-liners, numbered 14-42. (place, text, source, region, field)
ALSO = [
    ("Gaza", "Storm submerges 20,000 tents sheltering displaced families.", "govt", "Middle East", "Storms"),
    ("Moscow", "Petrol output -24% in Nov, 3.4m to 2.5m tonnes; imports 370,000 t.", "Reuters", "Eastern Europe", "Fuel"),
    ("Hormuz", "LNG tanker Glasgow hit by unknown projectile leaving the strait; crew safe.", "UKMTO", "Gulf", "Shipping"),
    ("Riyadh", "Four hurt as Houthi missile debris falls on a tower.", "Saudi officials", "Gulf", "Missiles"),
    ("West Bank", "IDF demolishes six settlement outposts in a rare crackdown.", "IDF", "Middle East", "Settlements"),
    ("Beirut", "UN finds evidence of Israeli war crimes in Lebanon.", "UN", "Middle East", "War crimes"),
    ("Beirut", "Cabinet sends Hezbollah explosives case to the top court.", "Lebanon govt", "Middle East", "Courts"),
    ("Beijing", "Kim to visit China at Xi's invitation; ties deepen.", "state media", "East Asia", "Summit"),
    ("Jerusalem", "Eisenkot wins 36 Knesset seats; accuses Likud of stalling unity.", "Israeli media", "Middle East", "Elections"),
    ("Warsaw", "Poland ready to send troops to Baltic states without NATO Art. 5 wait.", "Polish govt", "Eastern Europe", "Baltics"),
    ("Warsaw", "Tusk says ex-government wiretapped his calls with Pegasus.", "Tusk", "Eastern Europe", "Spyware"),
    ("Dakar", "Faye threatens to dissolve parliament in budget deadlock.", "Senegal govt", "West Africa", "Politics"),
    ("Bangkok", "Appeals court upholds Thaksin's royal-defamation acquittal.", "Thai court", "SE Asia", "Courts"),
    ("New Delhi", "Modi maps electoral revamp on the road to the 2029 vote.", "Indian media", "South Asia", "Elections"),
    ("Jakarta", "MPR draws VP ballot — Amran #1, Sugiono #2; vote on 11 Dec.", "MPR", "SE Asia", "Elections"),
    ("Washington", "Supreme Court split over assault-rifle bans.", "SCOTUS", "North America", "Courts"),
    ("Markets", "Nvidia -3.2% as Huang faces Senate; Salesforce -10.7% after hours.", "Reuters", "North America", "Stocks"),
    ("Markets", "Gold $3,673 (+2.7%); Brent $95.79; palladium +9.1%.", "TradingView", "North America", "Commodities"),
    ("Washington", "Trump seeks $1.5tn Pentagon budget; Netanyahu urges new offensive.", "reports", "North America", "Defence"),
    ("Balkans", "Siberian cold plunges temperatures to -20°C.", "weather services", "Eastern Europe", "Weather"),
    ("Online", "Telegram launches algorithmic news feed; auto-translation for Premium.", "Telegram", "Gulf", "Social media"),
    ("Online", "Instagram to stop suggesting realistic AI posts without labels.", "Meta", "North America", "AI"),
    ("Seoul", "Exam-cheating ban extended to 10 years after AI scandal.", "S. Korea govt", "East Asia", "Exams"),
    ("Ramallah", "UNESCO lists Palestinian sesame bread as heritage.", "UNESCO", "Middle East", "Heritage"),
    ("Quito", "Espinosa quits the race for UN secretary-general.", "Ecuador govt", "South America", "UN"),
    ("Geneva", "OSCE meets in Switzerland amid Ukraine deadlock.", "OSCE", "Western Europe", "Diplomacy"),
    ("Khartoum", "Sudan army seizes a key Blue Nile area.", "Sudan army", "North Africa", "Sudan war"),
    ("W. Africa", "200+ feared dead after a migrant boat sinks, officials say.", "BBC", "West Africa", "Migration"),
    ("Vienna", "OPEC+ ends meeting with no 2027 targets; Iraq weighs freezing membership.", "Reuters", "Western Europe", "Oil"),
]

DATE_CHECK_LEFT = ("LEFT OUT — NOT 3 DEC: Buffett dies, 96 (1 Dec) · Caine dies, "
    "93 (1 Dec) · British envoy residence hit (1 Dec) · Spain's final results "
    "(30 Nov) · Qatar GP race (30 Nov) · Davis Cup final (30 Nov) · Saudi–Qatar "
    "defence pact (2 Dec) · Black Friday sales.")
DATE_CHECK_NEXT = ("NOT YET — FRI 4 DEC: Europa League night results · US jobs report · "
    "Nobel ceremony (10 Dec) · Indonesia VP vote (11 Dec) · Bougainville "
    "unilateral declaration (2027).")

# lon, lat for the 13 numbered pins
PINS = [
    (30.5, 50.45), (10.75, 59.9), (140.7, -2.5), (4.35, 50.85),
    (51.4, 35.7), (147.15, -9.5), (-77.0, 38.9), (85.3, 27.7),
    (116.4, 39.9), (18.4, -33.9), (32.5, 15.6), (-77.0, 38.9),
    (-90.1, 30.0),
]
# extra dots: lon, lat
DOTS = [
    (34.5, 31.5), (37.6, 55.8), (56.5, 26.5), (46.7, 24.7), (35.2, 31.9),
    (35.5, 33.9), (125.8, 39.0), (35.2, 31.8), (21.0, 52.2), (-17.4, 14.7),
    (100.5, 13.8), (77.2, 28.6), (106.8, -6.2), (127.0, 37.5), (21.0, 42.0),
    (-78.5, -0.2), (6.1, 46.2), (33.5, 11.0), (-17.0, 14.0), (16.4, 48.2),
    (139.7, 35.7),
]


def region_counts():
    c = Counter()
    for card in LEADS + MIDS:
        c[card["region"]] += 1
    for _, _, _, region, _ in ALSO:
        c[region] += 1
    return c


def field_count():
    fields = {card["field"] for card in LEADS + MIDS}
    fields |= {f for _, _, _, _, f in ALSO}
    return len(fields)


# ---------------------------------------------------------------- drawing

def draw_top_bar(d):
    n = len(LEADS) + len(MIDS) + len(ALSO)
    regs = region_counts()
    right = (f"{n} STORIES · {len(regs)} REGIONS · {field_count()} FIELDS · "
             "EVERY ONE FROM THURSDAY 3 DECEMBER 2026")
    d.rectangle([0, 0, W, 20], fill=NAVY)
    d.text((10, 4), "THE WORLD IN ONE DAY", font=SANS_B(11), fill=GOLD)
    fnt = SANS_B(10)
    d.text((W - 10 - fnt.getlength(right), 5), right, font=fnt, fill=(255, 255, 255))


def draw_masthead(d):
    fnt = SERIF_B(54)
    title = "Thursday 3 December 2026"
    d.text(((W - fnt.getlength(title)) / 2, 20), title, font=fnt, fill=NAVY)
    sub = ("Kyiv toll hits 24  ◆  Nobel chair ousted  ◆  "
           "Papua riots reach 10")
    fnt2 = SERIF(17)
    d.text(((W - fnt2.getlength(sub)) / 2, 82), sub, font=fnt2, fill=RED)


def draw_utc_strip(d, y0=106, h=34):
    d.rectangle([8, y0, W - 8, y0 + h], fill=NAVY)
    d.text((14, y0 + 3), "THE DAY", font=SANS_B(10), fill=GOLD)
    d.text((14, y0 + 17), "IN UTC", font=SANS_B(10), fill=GOLD)
    x = 78
    cell_w = (W - 16 - 78) / len(UTC_STRIP)
    for i, (t, txt) in enumerate(UTC_STRIP):
        cx = x + i * cell_w
        if i:
            d.line([cx, y0 + 4, cx, y0 + h - 4], fill=(70, 80, 110), width=1)
        d.text((cx + 6, y0 + 3), t, font=SANS_B(11), fill=GOLD)
        d.text((cx + 6, y0 + 18), txt, font=SANS(10), fill=(255, 255, 255))


def draw_numbers(d, y0=142, h=38):
    cell_w = (W - 16) / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        x = 8 + i * cell_w
        if i:
            d.line([x, y0 + 4, x, y0 + h - 4], fill=LINE, width=1)
        fnt = SERIF_B(24)
        d.text((x + (cell_w - fnt.getlength(num)) / 2, y0 + 2), num,
               font=fnt, fill=NAVY)
        fnt2 = SANS(9)
        d.text((x + (cell_w - fnt2.getlength(cap)) / 2, y0 + 28), cap,
               font=fnt2, fill=GREY)


def draw_lead(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)
    card["scene"](d, x + 2, y + 2, w - 4, 54)
    big_fnt = SERIF_B(28)
    d.text((x + 10, y + 12), card["big"], font=big_fnt, fill=(255, 255, 255))
    tag_fnt = SANS_B(9)
    tag_x = x + 10 + big_fnt.getlength(card["big"]) + 8
    d.text((tag_x, y + 24), card["tag"], font=tag_fnt, fill=(255, 255, 255))
    my = y + 58
    num_disc(d, x + 14, my + 7, card["n"], r=10)
    d.text((x + 28, my), card["city"], font=SANS_B(10), fill=NAVY)
    badge(d, x + w - 8 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255), NAVY)
    lines = wrap_text(card["head"], SERIF_B(19), w - 20)
    y2 = text_block(d, x + 10, my + 18, lines, SERIF_B(19), INK, leading=19,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(11), w - 20)
    y2 = text_block(d, x + 10, y2 + 2, deck, SANS(11), (50, 50, 50),
                    leading=11, max_lines=3)
    d.text((x + 10, y + h - 12), card["src"], font=SANS(9), fill=GREY)


def draw_mid(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    card["scene"](d, x + 1, y + 1, w - 2, 22)
    lab_fnt = SANS_B(10)
    lab_w = int(lab_fnt.getlength(card["label"])) + 10
    d.rounded_rectangle([x + 4, y + 4, x + 4 + lab_w, y + 19], radius=4,
                        fill=(12, 16, 34))
    d.text((x + 9, y + 6), card["label"], font=lab_fnt, fill=(255, 255, 255))
    my = y + 25
    num_disc(d, x + 11, my + 6, card["n"], r=9)
    d.text((x + 24, my), card["city"], font=SANS_B(8), fill=NAVY)
    badge(d, x + w - 6 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255),
          RED if card["badge"].startswith("REPORTED") else NAVY)
    lines = wrap_text(card["head"], SANS_B(11), w - 12)
    y2 = text_block(d, x + 6, my + 13, lines, SANS_B(11), INK, leading=10,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(9), w - 12)
    text_block(d, x + 6, y2 + 1, deck, SANS(9), (60, 60, 60), leading=9,
               max_lines=2)


def draw_map_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED — pin = story number",
           font=SANS_B(11), fill=NAVY)
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 88
    d.rectangle([mx, my, mx + mw, my + mh], fill=(232, 226, 205),
                outline=LINE, width=1)

    def to_xy(lon, lat):
        px = mx + (lon + 180) / 360.0 * mw
        py = my + (75 - lat) / 130.0 * mh
        return px, py

    def blob(points, fill):
        d.polygon([(mx + px / 480.0 * mw, my + py / 300.0 * mh)
                   for px, py in points], fill=fill, outline=(150, 135, 100))

    blob([(20, 60), (60, 30), (110, 25), (150, 45), (140, 80), (120, 110),
          (90, 130), (60, 120), (30, 100)], TAN)                       # N America
    blob([(88, 148), (128, 142), (152, 168), (148, 205), (132, 248),
          (114, 258), (100, 222), (86, 182)], TAN)                    # S America
    blob([(225, 70), (255, 55), (280, 70), (275, 95), (250, 105),
          (230, 95)], TAN)                                              # Europe
    blob([(222, 62), (232, 52), (238, 62), (230, 74)], TAN)            # UK
    blob([(252, 38), (262, 30), (270, 38), (262, 52)], TAN)            # Scandinavia
    blob([(235, 120), (275, 115), (295, 140), (285, 185), (260, 210),
          (240, 180), (228, 145)], TAN2)                                # Africa
    blob([(285, 60), (340, 30), (420, 35), (460, 70), (440, 110),
          (400, 130), (360, 120), (330, 140), (310, 110), (290, 85)], TAN)  # Asia
    blob([(330, 120), (345, 125), (340, 150), (328, 150)], TAN2)      # India
    blob([(380, 130), (400, 135), (395, 155), (378, 150)], TAN2)      # SE Asia
    blob([(400, 215), (440, 210), (450, 235), (420, 250), (395, 235)], TAN2)  # Oceania
    blob([(415, 218), (425, 214), (428, 224), (418, 228)], TAN2)      # New Zealand

    for gx in range(1, 6):
        gx0 = mx + gx * mw / 6
        d.line([gx0, my, gx0, my + mh], fill=(210, 200, 170), width=1)
    for gy in range(1, 4):
        gy0 = my + gy * mh / 4
        d.line([mx, gy0, mx + mw, gy0], fill=(210, 200, 170), width=1)

    for lon, lat in DOTS:
        px, py = to_xy(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TEAL)
    PIN_NUDGE = {1: (-13, -9), 2: (8, -8), 3: (-14, -10), 4: (-12, -7),
                 5: (-9, 8), 6: (9, -9), 7: (-12, -10), 8: (-9, -11),
                 9: (12, -9), 10: (11, 9), 12: (12, 8), 13: (3, 11)}
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = to_xy(lon, lat)
        dx, dy = PIN_NUDGE.get(i, (0, 0))
        num_disc(d, px + dx, py + dy, i, r=9)

    regs = region_counts()
    order = ["Eastern Europe", "Western Europe", "Northern Europe",
             "Middle East", "Gulf", "North Africa", "Southern Africa",
             "West Africa", "East Asia", "South Asia", "SE Asia",
             "Oceania", "North America", "South America"]
    parts = [f"{name} {regs[name]}" for name in order if regs.get(name)]
    ly = y + h - 58
    d.text((x + 8, ly), "REGIONS — stories per region:", font=SANS_B(9), fill=NAVY)
    d.text((x + 8, ly + 13), "  ·  ".join(parts[:7]), font=SANS(9), fill=INK)
    d.text((x + 8, ly + 26), "  ·  ".join(parts[7:]), font=SANS(9), fill=INK)
    d.text((x + 8, ly + 42),
           "● numbered pin = one of the 13 card stories   ● dot = one of the 29 more",
           font=SANS(8), fill=GREY)


def draw_also_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "ALSO ON THURSDAY — 29 MORE STORIES",
           font=SANS_B(11), fill=NAVY)
    d.text((x + w - 8 - SANS(9).getlength("nos. 14–42"), y + 6),
           "nos. 14–42", font=SANS(9), fill=GREY)
    col_w = (w - 24) // 2
    fnt = SANS(8)
    fnt_b = SANS_B(8)
    top = y + 24
    per_col = 15
    for col in range(2):
        items = ALSO[col * per_col:(col + 1) * per_col]
        cy = top
        for k, (place, text, src, _region, _field) in enumerate(items):
            n = 14 + col * per_col + k
            d.text((x + 8 + col * (col_w + 8), cy), f"{n}.",
                   font=fnt_b, fill=RED)
            tx = x + 30 + col * (col_w + 8)
            full = f"{place}: {text} — {src}"
            lines = wrap_text(full, fnt, col_w - 24)
            cy = text_block(d, tx, cy, lines, fnt, INK, leading=9,
                            max_lines=2)
    d.text((x + 8, y + h - 14),
           "Every story first reported on Thursday 3 December 2026 (UTC).",
           font=SANS(8), fill=GREY)


def draw_date_check(d, y0, h):
    d.rectangle([8, y0, W - 8, y0 + h], outline=RED, width=2)
    d.rectangle([8, y0, 96, y0 + h], fill=RED)
    d.text((14, y0 + 4), "DATE", font=SANS_B(11), fill=(255, 255, 255))
    d.text((14, y0 + 16), "CHECK", font=SANS_B(11), fill=(255, 255, 255))
    fnt = SANS(8)
    l1 = wrap_text(DATE_CHECK_LEFT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 3, l1, fnt, INK, leading=10, max_lines=2)
    l2 = wrap_text(DATE_CHECK_NEXT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 25, l2, fnt, INK, leading=10, max_lines=2)


def draw_footer(d, y0):
    d.text((8, y0), "CONFIRMED 2+ outlets  ·  OFFICIAL on the record  ·  "
                    "REPORTED one outlet  ·  CLAIM one side's word",
           font=SANS_B(9), fill=NAVY)
    right = "Times UTC · c. = approximate · pictures and map drawn in code, not photos"
    fnt = SANS(9)
    d.text((W - 8 - fnt.getlength(right), y0), right, font=fnt, fill=GREY)


def main():
    n = len(LEADS) + len(MIDS) + len(ALSO)
    regs = region_counts()
    assert n == 42, f"story count {n} != 42"
    assert sum(regs.values()) == 42, f"region counts sum {sum(regs.values())}"
    assert len(regs) == 14, f"regions {len(regs)} != 14"
    assert len(PINS) == 13 and len(ALSO) == 29
    print(f"stories={n} regions={len(regs)} fields={field_count()} "
          f"drawn={len(LEADS) + len(MIDS)}")
    print("regions:", dict(regs))

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    draw_top_bar(d)
    draw_masthead(d)
    draw_utc_strip(d)
    draw_numbers(d)

    lead_w, lead_h = 328, 170
    for i, card in enumerate(LEADS):
        draw_lead(d, card, 8 + i * (lead_w + 8), 182, lead_w, lead_h)

    d.text((8, 354), "THE DAY IN TEN MORE — Thursday's other big stories, across fourteen regions",
           font=SANS_B(12), fill=NAVY)
    d.text((W - 8 - SANS(9).getlength("10 stories · 14 regions"), 356),
           "10 stories · 14 regions", font=SANS(9), fill=GREY)
    mid_w, mid_h = 198, 78
    for i, card in enumerate(MIDS):
        row, col = divmod(i, 5)
        draw_mid(d, card, 8 + col * (mid_w + 7), 368 + row * (mid_h + 3),
                 mid_w, mid_h)

    draw_map_panel(d, 8, 530, 500, 418)
    draw_also_panel(d, 516, 530, 500, 418)

    draw_date_check(d, 954, 48)
    draw_footer(d, 1006)

    img.save(OUT_PATH, format="PNG")
    print("wrote", OUT_PATH)


if __name__ == "__main__":
    main()
