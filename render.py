#!/usr/bin/env python3
"""Compose the front page for Sunday 6 December 2026 and save it.

This is the build-time half of the entry.  Running it produces
``entry.png``, a 1024x1024 broadsheet; ``main.py`` then treats that
file as frozen and only ever copies it, so the graded artefact is
stable no matter how often the entrypoint runs.

Page plan, top to bottom: a masthead naming the day, one wide lead
panel for the F-16 lost over the Strait of Hormuz, three equal story
cards (the Fujian tunnel fire, the Fort Hood execution, the Reko Diq
mine attack), a dark ticker with six shorter items, and a one-line
footer.  Everything is drawn with Pillow from fixed coordinates: no
clock, no randomness, no network.
"""

import glob, math, os

from PIL import Image as _Image, ImageDraw as _Draw, ImageFont as _Font

Image, ImageDraw, ImageFont = _Image, _Draw, _Font

CANVAS = 1024
MARGIN = 40
INNER_W = CANVAS - MARGIN * 2

COLOURS = {
    "paper": (249, 246, 237),
    "text": (24, 22, 19),
    "grey": (104, 97, 84),
    "accent": (172, 34, 26),
    "rule": (64, 60, 50),
    "card_bg": (236, 231, 219),
    "dusk_top": (24, 28, 54),
    "dusk_mid": (72, 52, 74),
    "dusk_low": (198, 110, 52),
    "sea": (28, 44, 66),
    "sea_line": (74, 102, 128),
    "hull": (16, 18, 24),
    "ember": (240, 128, 42),
    "ember_hot": (252, 190, 84),
    "ember_pale": (255, 236, 176),
    "smoke": (150, 142, 128),
    "gold": (202, 154, 48),
    "band": (30, 28, 25),
    "band_text": (238, 234, 224),
    "flag_red": (204, 42, 32),
    "flag_blue": (34, 74, 166),
    "white": (255, 255, 255),
    "tunnel": (22, 20, 26),
    "tunnel_wall": (58, 54, 62),
    "road": (40, 38, 44),
    "desert": (196, 158, 104),
    "desert_dark": (146, 108, 66),
    "court": (196, 192, 180),
    "court_dark": (120, 116, 104),
}


def find_font(patterns, size):
    """First installed font matching any glob in *patterns*."""
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


class Fonts:
    """Lazy font book: serif for headlines, sans for the furniture."""

    SERIF_DIR = "/usr/share/fonts/truetype/*/"
    KINDS = {
        "head": ("*Serif*Bold*.ttf", "*serif*bold*.ttf"),
        "body": ("*Serif*.ttf", "*serif*.ttf"),
        "label": ("*Sans*Bold*.ttf", "*sans*bold*.ttf"),
        "plain": ("*Sans*.ttf", "*sans*.ttf"),
    }

    def __init__(self):
        self.cache = {}

    def __call__(self, kind, size):
        key = kind + ":" + str(size)
        if key not in self.cache:
            pats = [self.SERIF_DIR + p for p in self.KINDS[kind]]
            self.cache[key] = find_font(pats, size)
        return self.cache[key]


def split_lines(draw, words, font, max_w):
    """Pack *words* into lines no wider than *max_w* pixels."""
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def flame(draw, cx, cy, scale):
    """A flame as three stacked ellipses, widest at the bottom."""
    for dy, rw, rh, colour in (
            (16, 27, 20, COLOURS["ember"]),
            (2, 19, 17, COLOURS["ember_hot"]),
            (-12, 10, 13, COLOURS["ember_pale"])):
        draw.ellipse([cx - rw * scale, cy + dy * scale - rh * scale,
                      cx + rw * scale, cy + dy * scale + rh * scale],
                     fill=colour)


class Page:
    def __init__(self):
        self.img = Image.new("RGB", (CANVAS, CANVAS), COLOURS["paper"])
        self.d = ImageDraw.Draw(self.img)
        self.fonts = Fonts()

    # -- shared bits -------------------------------------------------
    def centred_text(self, y, text, font, colour):
        w = self.d.textlength(text, font=font)
        self.d.text((MARGIN + (INNER_W - w) / 2, y), text,
                    font=font, fill=colour)

    def rule(self, y, width=3):
        self.d.line([MARGIN, y, CANVAS - MARGIN, y],
                    fill=COLOURS["rule"], width=width)

    # -- sections ----------------------------------------------------
    def masthead(self):
        self.centred_text(16, "THE WORLD", self.fonts("head", 78),
                          COLOURS["text"])
        self.rule(114)
        self.centred_text(126, "SUNDAY  ·  6 DECEMBER 2026",
                          self.fonts("label", 31), COLOURS["accent"])
        self.rule(172)
        self.centred_text(182, "One day's world news, in one image",
                          self.fonts("plain", 19), COLOURS["grey"])

    def lead_scene(self, x0, y0, x1, y1):
        """Dusk over the Strait of Hormuz: a burning tanker, a jet
        overhead, a small drone boat on the water."""
        d = self.d
        w, h = x1 - x0, y1 - y0
        horizon = y0 + h * 0.52
        d.rectangle([x0, y0, x1, horizon], fill=COLOURS["dusk_top"])
        d.rectangle([x0, y0 + h * 0.30, x1, horizon],
                    fill=COLOURS["dusk_mid"])
        d.rectangle([x0, horizon - 14, x1, horizon],
                    fill=COLOURS["dusk_low"])
        d.rectangle([x0, horizon, x1, y1], fill=COLOURS["sea"])
        # low sun, half-sunk at the horizon
        sx, sy = x0 + w * 0.20, horizon - 6
        d.ellipse([sx - 26, sy - 26, sx + 26, sy + 26],
                  fill=COLOURS["ember_pale"])
        # a few fixed stars high in the sky
        for i in range(12):
            px = x0 + (i * 83) % int(w - 10) + 5
            py = y0 + (i * 17) % int(h * 0.24) + 6
            if i % 3:
                d.ellipse([px - 2, py - 2, px + 2, py + 2],
                          fill=(216, 219, 233))
        # jet silhouette, top right
        jx, jy = x0 + w * 0.74, y0 + h * 0.16
        d.polygon([(jx - 34, jy), (jx + 30, jy - 4), (jx + 44, jy),
                   (jx + 30, jy + 5), (jx - 34, jy + 4)],
                  fill=COLOURS["hull"])
        d.polygon([(jx - 6, jy - 3), (jx + 6, jy - 16), (jx + 12, jy - 3)],
                  fill=COLOURS["hull"])
        d.polygon([(jx - 6, jy + 3), (jx + 4, jy + 14), (jx + 10, jy + 3)],
                  fill=COLOURS["hull"])
        # tanker, centre right, riding low with a fire amidships
        tx0, tx1 = x0 + w * 0.44, x0 + w * 0.90
        deck = horizon + h * 0.10
        d.polygon([(tx0, deck), (tx1, deck), (tx1 - 14, deck + 26),
                   (tx0 + 8, deck + 26)], fill=COLOURS["hull"])
        d.rectangle([tx1 - 78, deck - 26, tx1 - 34, deck],
                    fill=COLOURS["hull"])
        d.rectangle([tx1 - 70, deck - 38, tx1 - 42, deck - 26],
                    fill=COLOURS["hull"])
        fx = (tx0 + tx1) / 2 - 30
        flame(d, fx, deck - 26, 1.15)
        # smoke column over the fire
        for i, r in enumerate((16, 21, 26)):
            d.ellipse([fx - r + i * 6, deck - 78 - i * 22,
                       fx + r + i * 6, deck - 46 - i * 22],
                      fill=COLOURS["smoke"])
        # drone boat, small, bottom left of the sea
        bx, by = x0 + w * 0.10, y1 - 26
        d.polygon([(bx, by), (bx + 64, by), (bx + 56, by + 12),
                   (bx + 8, by + 12)], fill=(200, 204, 210))
        d.line([bx + 32, by, bx + 32, by - 18], fill=(200, 204, 210),
               width=3)
        d.ellipse([bx + 28, by - 24, bx + 36, by - 16],
                  fill=COLOURS["ember_hot"])
        # wave lines
        for i in range(5):
            wy = horizon + 16 + i * 14
            d.line([x0 + 12 + (i % 2) * 30, wy, x1 - 12 - (i % 2) * 30,
                    wy], fill=COLOURS["sea_line"], width=2)

    def lead(self):
        top, scene_h = 224, 150
        self.d.rectangle([MARGIN, top, CANVAS - MARGIN, 544],
                         outline=COLOURS["rule"], width=2)
        self.lead_scene(MARGIN + 2, top + 2, CANVAS - MARGIN - 2,
                        top + scene_h)
        y = top + scene_h + 12
        self.d.text((MARGIN + 14, y), "THE GULF  ·  LEAD STORY",
                    font=self.fonts("label", 20), fill=COLOURS["accent"])
        head = self.fonts("head", 36)
        y += 28
        for line in split_lines(
                self.d,
                "Jet down over Hormuz as Gulf war widens".split(),
                head, INNER_W - 28):
            self.d.text((MARGIN + 14, y), line, font=head,
                        fill=COLOURS["text"])
            y += 44
        deck = ("F-16 lost near the strait; the pilot is rescued by "
                "a drone boat off Oman. Iran blames friendly fire; "
                "five tankers burn and a missile aimed at Riyadh "
                "is downed.")
        body = self.fonts("plain", 19)
        for line in split_lines(self.d, deck.split(), body,
                                INNER_W - 28):
            self.d.text((MARGIN + 14, y), line, font=body,
                        fill=COLOURS["grey"])
            y += 26

    # -- card scenes ---------------------------------------------------
    def scene_tunnel(self, d, x0, y0, x1, y1):
        """A road tunnel mouth at night, fire glowing inside."""
        d = self.d
        d.rectangle([x0, y0, x1, y1], fill=COLOURS["tunnel"])
        w, h = x1 - x0, y1 - y0
        cx = (x0 + x1) / 2
        # tunnel mouth: a dark arch with a lit rim
        d.pieslice([cx - w * 0.34, y0 + h * 0.10, cx + w * 0.34,
                    y1 - 4], 180, 360, fill=COLOURS["tunnel_wall"])
        d.pieslice([cx - w * 0.27, y0 + h * 0.20, cx + w * 0.27,
                    y1 - 4], 180, 360, fill=(10, 9, 12))
        flame(d, cx, y1 - h * 0.42, 0.9)
        # road leading out, with a dashed centre line
        d.polygon([(cx - w * 0.30, y1), (cx + w * 0.30, y1),
                   (cx + w * 0.10, y1 - h * 0.34),
                   (cx - w * 0.10, y1 - h * 0.34)],
                  fill=COLOURS["road"])
        for i in range(3):
            yy = y1 - 8 - i * 12
            d.line([cx - 2, yy, cx + 2, yy], fill=COLOURS["gold"],
                   width=3)

    def scene_court(self, d, x0, y0, x1, y1):
        """A courthouse front with a flag at half-mast."""
        d = self.d
        d.rectangle([x0, y0, x1, y1], fill=COLOURS["court"])
        w, h = x1 - x0, y1 - y0
        base = y0 + h * 0.86
        # pediment
        d.polygon([(x0 + 8, y0 + 22), (x1 - 8, y0 + 22),
                   ((x0 + x1) / 2, y0 + 4)], fill=COLOURS["court_dark"])
        d.rectangle([x0 + 8, y0 + 22, x1 - 8, y0 + 30],
                    fill=COLOURS["court_dark"])
        # three columns
        for i in range(3):
            cx = x0 + w * (0.22 + i * 0.28)
            d.rectangle([cx - 9, y0 + 30, cx + 9, base],
                        fill=COLOURS["white"])
            d.rectangle([cx - 13, base - 6, cx + 13, base],
                        fill=COLOURS["court_dark"])
        d.rectangle([x0, base, x1, y1], fill=COLOURS["court_dark"])
        # flagpole with the flag lowered to half-mast
        px = x0 + w * 0.82
        d.line([px, y0 + 6, px, base], fill=COLOURS["text"], width=3)
        fw, fh = w * 0.30, h * 0.26
        fx, fy = px - fw - 3, y0 + h * 0.34
        for s in range(7):
            colour = COLOURS["flag_red"] if s % 2 == 0 else COLOURS["white"]
            d.rectangle([fx, fy + fh * s / 7, fx + fw,
                         fy + fh * (s + 1) / 7], fill=colour)
        d.rectangle([fx, fy, fx + fw * 0.42, fy + fh * 4 / 7],
                    fill=COLOURS["flag_blue"])

    def scene_mine(self, d, x0, y0, x1, y1):
        """A desert mine at dusk: headframe, mountains, low sun."""
        d = self.d
        d.rectangle([x0, y0, x1, y1], fill=(232, 204, 158))
        w, h = x1 - x0, y1 - y0
        # low sun
        sx, sy = x0 + w * 0.78, y0 + h * 0.22
        d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14],
                  fill=COLOURS["ember_pale"])
        # mountains
        d.polygon([(x0, y1 - h * 0.34), (x0 + w * 0.30, y0 + h * 0.18),
                   (x0 + w * 0.58, y1 - h * 0.34)],
                  fill=COLOURS["desert_dark"])
        d.polygon([(x0 + w * 0.42, y1 - h * 0.34),
                   (x0 + w * 0.72, y0 + h * 0.26),
                   (x1, y1 - h * 0.34)], fill=(168, 128, 84))
        # desert floor
        d.rectangle([x0, y1 - h * 0.34, x1, y1],
                    fill=COLOURS["desert"])
        # headframe: two slanted legs, crossbeam, wheel
        hx = x0 + w * 0.30
        top_y = y0 + h * 0.14
        foot_y = y1 - h * 0.06
        d.line([hx - 26, foot_y, hx - 10, top_y], fill=COLOURS["hull"],
               width=5)
        d.line([hx + 26, foot_y, hx + 10, top_y], fill=COLOURS["hull"],
               width=5)
        d.line([hx - 16, top_y, hx + 16, top_y],
               fill=COLOURS["hull"], width=5)
        d.ellipse([hx - 11, top_y - 11, hx + 11, top_y + 11],
                  outline=COLOURS["hull"], width=4)
        d.line([hx, top_y + 11, hx, foot_y - 18],
               fill=COLOURS["hull"], width=3)
        # a small spoil heap and a shed
        d.polygon([(x0 + w * 0.62, foot_y), (x0 + w * 0.74, foot_y - 22),
                   (x0 + w * 0.86, foot_y)], fill=COLOURS["desert_dark"])
        d.rectangle([x0 + w * 0.60, foot_y - 14, x0 + w * 0.70,
                     foot_y], fill=COLOURS["hull"])

    def cards(self):
        top, bottom = 560, 856
        gap = 15
        width = (INNER_W - gap * 2) // 3
        stories = (
            ("FUJIAN, CHINA", "Tunnel fire kills 26",
             "A truck fire traps drivers in the Jikeng Tunnel — "
             "the deadliest road tunnel fire yet.",
             self.scene_tunnel),
            ("UNITED STATES", "Fort Hood shooter executed",
             "Nidal Hasan dies by firing squad — the first US "
             "soldier executed in 65 years.", self.scene_court),
            ("PAKISTAN", "Mine attack kills 8",
             "Gunmen hit Barrick's Reko Diq mine; an Australian "
             "and two South Africans among the dead.",
             self.scene_mine),
        )
        for i, (kicker, headline, deck, scene) in enumerate(stories):
            x0 = MARGIN + i * (width + gap)
            x1 = x0 + width
            self.d.rectangle([x0, top, x1, bottom],
                             outline=COLOURS["rule"], width=2)
            scene(self.d, x0 + 2, top + 2, x1 - 2, top + 100)
            tx, tw = x0 + 11, width - 22
            kick_font = self.fonts("label", 14)
            kick = kicker
            while (self.d.textlength(kick, font=kick_font) > tw
                   and len(kick) > 4):
                kick = kick[:-1]
            self.d.text((tx, top + 110), kick, font=kick_font,
                        fill=COLOURS["accent"])
            y = top + 132
            head_font = self.fonts("head", 21)
            for line in split_lines(self.d, headline.split(),
                                    head_font, tw)[:2]:
                self.d.text((tx, y), line, font=head_font,
                            fill=COLOURS["text"])
                y += 26
            deck_font = self.fonts("plain", 14)
            for line in split_lines(self.d, deck.split(),
                                    deck_font, tw)[:3]:
                self.d.text((tx, y), line, font=deck_font,
                            fill=COLOURS["grey"])
                y += 18

    def ticker(self):
        top, bottom = 868, 956
        self.d.rectangle([MARGIN, top, CANVAS - MARGIN, bottom],
                         fill=COLOURS["band"])
        self.d.text((MARGIN + 14, top + 9), "ALSO TODAY",
                    font=self.fonts("label", 20),
                    fill=COLOURS["ember_hot"])
        items = ("Waltz named press secretary  ·  France halves "
                 "Russian visas  ·  600,000 Russian troops killed, "
                 "UK says  ·  Lula lesion removed  ·  Man Utd end "
                 "winless run  ·  Gaza camps flood")
        font = self.fonts("plain", 18)
        y = top + 36
        for line in split_lines(self.d, items.split(), font,
                                INNER_W - 28):
            self.d.text((MARGIN + 14, y), line, font=font,
                        fill=COLOURS["band_text"])
            y += 22

    def footer(self):
        self.centred_text(
            968,
            "THE WORLD  ·  SUNDAY 6 DECEMBER 2026  ·  Hormuz  ·  "
            "Fujian  ·  Fort Hood  ·  Reko Diq  ·  Riyadh",
            self.fonts("plain", 16), COLOURS["grey"])

    def render(self, path):
        self.masthead()
        self.lead()
        self.cards()
        self.ticker()
        self.footer()
        self.img.save(path, format="PNG", optimize=True)
        return os.path.getsize(path)


def build():
    folder = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(folder, "entry.png")
    size = Page().render(target)
    print("wrote %s (%d bytes)" % (target, size))


if __name__ in ("__main__",): build()
