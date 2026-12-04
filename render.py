"""Draw the 4 December 2026 world-news poster from scratch.

The canvas is a square news board: a title band on top, one wide lead
story under it, then a grid of short news cards. Everything is drawn
with smooth vector shapes and system fonts, never pixel art, so the
result stays crisp at full size. Running this file rebuilds the
poster; the contest program itself only publishes entry.png.

Usage: python3 render.py [output-path]  (default entry.png)
"""

import sys

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
EDGE = 24
GAP = 10
COLUMNS = 3

NIGHT = (13, 20, 38)
PANEL = (33, 41, 61)
PANEL_EDGE = (110, 124, 152)
PAPER = (243, 246, 252)
FOG = (168, 182, 205)
GOLD = (252, 211, 106)
LEAD_RED = (183, 28, 28)
LEAD_SOFT = (255, 226, 216)

ACCENTS = [
    (252, 211, 106),
    (125, 211, 252),
    (167, 220, 165),
    (252, 165, 140),
]

DATE_LINE = "4 December 2026"
LEAD_HEAD = "Russia: leaked Macron-Burnham call is real"
LEAD_BODY = (
    "Lavrov says Moscow has every reason to believe the recording "
    "is authentic, as London and Paris deny the leak."
)

STORIES = [
    ("Nvidia CEO grilled", "Senate probes China chip transfers"),
    ("Oil falls $2", "Brent $92.94, WTI $84.36"),
    ("El Nino into 2027", "WMO warns extreme weather risk"),
    ("Rubio warns on Ukraine", "Poland seeks NATO shootdowns"),
    ("Kyiv mall hit", "Russian strikes kill four people"),
    ("UN seeks $2.8B", "Hunger risk in Horn of Africa"),
    ("UAE quits Sudan Quad", "Cites split over peace approach"),
    ("Kim ends China visit", "Meets Xi Jinping on cooperation"),
    ("Tech giants warn AI", "Encryption upgrade urged now"),
    ("India passes bills", "Women's reservation, delimitation"),
    ("Gukesh draws Game 7", "Sindarov holds the champion"),
    ("Turkey quake 5.5", "Corum province struck"),
    ("Gaza shelters flooded", "Winter storms hit displaced"),
    ("Estonia shuts border", "Russia sabotage plots alleged"),
    ("Hormuz standoff", "Iran vows to break blockade"),
    ("Duterte trial", "Ressa testifies at The Hague"),
    ("Israel coalition turmoil", "Six MPs defect from Bennett"),
    ("China space weapon", "October orbital test reported"),
    ("Nepal flood toll", "Thousands missing declared dead"),
    ("Sanders AI emergency", "Declares national emergency"),
    ("Saudi warns Houthis", "Urges UN terrorist label"),
    ("Trump $1.5T military", "Budget to match China sought"),
    ("Newcastle 2-1 Man Utd", "Barnes brace sinks United"),
    ("Barcelona 2-1 Atletico", "Six points clear of Real Madrid"),
]

BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
PLAIN_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def pick_font(size, heavy=False):
    for path in BOLD_PATHS if heavy else PLAIN_PATHS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit_lines(pen, words, font, room, most):
    """Break words into at most `most` lines that fit `room` pixels."""
    lines = []
    current = ""
    for word in words.split():
        trial = word if not current else current + " " + word
        if pen.textlength(trial, font=font) <= room:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) >= most:
                return lines
    if current and len(lines) < most:
        lines.append(current)
    return lines


def paint_header(pen):
    box = [EDGE, EDGE, CANVAS - EDGE, EDGE + 92]
    pen.rounded_rectangle(box, radius=18, fill=PANEL, outline=PANEL_EDGE, width=2)
    pen.text((EDGE + 18, EDGE + 8), "WORLD NEWS", font=pick_font(44, True), fill=PAPER)
    pen.text((EDGE + 18, EDGE + 56), DATE_LINE, font=pick_font(24, True), fill=GOLD)
    count = "%d stories" % (len(STORIES) + 1)
    count_font = pick_font(22)
    width = pen.textlength(count, font=count_font)
    pen.text((CANVAS - EDGE - 18 - width, EDGE + 18), count, font=count_font, fill=FOG)
    return box[3] + GAP


def paint_lead(pen, top):
    box = [EDGE, top, CANVAS - EDGE, top + 138]
    pen.rounded_rectangle(box, radius=18, fill=LEAD_RED)
    pen.text((EDGE + 18, top + 12), "LEAD STORY", font=pick_font(20, True), fill=GOLD)
    pen.text((EDGE + 18, top + 38), LEAD_HEAD, font=pick_font(31, True), fill=PAPER)
    body_font = pick_font(19)
    room = CANVAS - 2 * EDGE - 36
    y = top + 80
    for line in fit_lines(pen, LEAD_BODY, body_font, room, 2):
        pen.text((EDGE + 18, y), line, font=body_font, fill=LEAD_SOFT)
        y += 24
    return box[3] + GAP


def headline_font(pen, words, room):
    """Largest bold size, stepping down, whose headline fits `room`."""
    for size in (18, 17, 16, 15):
        font = pick_font(size, True)
        if pen.textlength(words, font=font) <= room:
            return font
    return pick_font(15, True)


def paint_cards(pen, top):
    rows = (len(STORIES) + COLUMNS - 1) // COLUMNS
    card_w = (CANVAS - 2 * EDGE - (COLUMNS - 1) * GAP) // COLUMNS
    card_h = (CANVAS - EDGE - top - (rows - 1) * GAP) // rows
    sub_font = pick_font(14)
    for index, (head, sub) in enumerate(STORIES):
        col = index % COLUMNS
        row = index // COLUMNS
        x = EDGE + col * (card_w + GAP)
        y = top + row * (card_h + GAP)
        pen.rounded_rectangle(
            [x, y, x + card_w, y + card_h], radius=12, fill=PANEL, outline=PANEL_EDGE
        )
        stripe = ACCENTS[index % len(ACCENTS)]
        pen.rounded_rectangle([x, y, x + 7, y + card_h], radius=3, fill=stripe)
        pen.text((x + 14, y + 8), head, font=headline_font(pen, head, card_w - 24), fill=PAPER)
        sub_y = y + 32
        for line in fit_lines(pen, sub, sub_font, card_w - 24, 2):
            pen.text((x + 14, sub_y), line, font=sub_font, fill=FOG)
            sub_y += 17


def build_poster():
    image = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
    pen = ImageDraw.Draw(image)
    after_header = paint_header(pen)
    after_lead = paint_lead(pen, after_header)
    paint_cards(pen, after_lead)
    return image


def main(argv):
    target = argv[1] if len(argv) > 1 else "entry.png"
    build_poster().save(target, format="PNG")
    print("wrote %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
