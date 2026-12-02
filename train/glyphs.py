"""Neuronte's character sets and the target fields the net learns.

A glyph is a list of shapes in cell units, x 0..1 across the cell and y
0..2 down it, applied in order to an empty field:

    ("seg", x0, y0, x1, y1, r)   add a pen stroke of radius r (None: the default pen)
    ("poly", [(x, y), ...])      add a filled polygon
    ("cut", shape)               take a shape away

Tiers:

    ascii    U+0020..U+007E, from font/strokes.txt.
    box      box drawing U+2500..U+257F, made here from the Unicode names.
    block    block elements U+2580..U+259F but the shades, from the names.
    shade    the shades U+2591..U+2593, as dither patterns.
    braille  U+2800..U+28FF, made here from the dot bits.
    mosaic   sextants U+1FB00..U+1FB3B, by rule; octants U+1CD00..U+1CDE5,
             from font/octants.txt, which train/mosaics.py makes from
             Unicode's data; and the 8 octant patterns encoded elsewhere
             (SUBSTITUTES). Filled cells of a 2 x 3 or 2 x 4 lattice.
    symbol   the symbols in font/symbols.txt and five asterisks made here.
    accent   Latin-1 letters U+00C0..U+00FF, Latin Extended-A
             U+0100..U+017F and the spacing marks, made here from an
             ASCII letter and the marks in font/marks.txt, by the Unicode
             decomposition, or taken from font/letters.txt.
    tsymbol  the terminal symbols split-v9 adds (TERMINAL_SYMBOLS): drawn
             in font/symbols.txt below its terminal heading, and the
             superscript and subscript digits, two fractions and two
             ordinals made here from strokes.txt's digits and letters.
    tgreek   the letters split-v9 adds (TERMINAL_LETTERS): Greek with tonos
    tcyrillic and dialytika, and Cyrillic beyond Russian, made like the
             accent tier from a letter and a mark, or taken from
             font/letters.txt. The symbol and accent tiers leave both
             lists out, so every set trained before is unchanged.
    tmath    the arrows and mathematical operators of neuronte-term-math-v1:
             drawn in font/term-math.txt, and the families train/term_glyphs.py
             makes from those and from the trained symbols. tmath12, tmath10
             and tmath8 are the same characters as three training sets, in
             the order of font/term-math-partition.json: families of about
             the same ink edge, 12, 10 and 8 characters to a group net.
    tding    the Miscellaneous Symbols and Dingbats of
             neuronte-term-dingbat-v1, drawn in font/term-ding.txt and made
             by train/term_glyphs.py the same way; tding12, tding10 and
             tding8 are its training sets, in the order of
             font/term-ding-partition.json.
    tsym     the punctuation, currency, letterlike symbols, number forms,
             technical symbols and geometric shapes of
             neuronte-term-symbol-v1, drawn in font/term-sym.txt and made by
             train/term_glyphs.py the same way; tsym12, tsym10 and tsym8 are
             its training sets, in the order of font/term-sym-partition.json.
    tl...    the letters neuronte-term-latin-v1 adds, one tier for each
             line name of font/term-latin.txt (tlvu, tlgl and so on): a
             letter drawn before with one to three marks of
             font/marks.txt, by the Unicode decomposition, and the Greek
             marks alone. Two marks above are stacked; Greek capitals
             take their marks before the letter. No set made before
             holds any of them.
    tlet...  the letters neuronte-term-letters-v1 adds, one tier for each
             set line of font/term-letters.txt (tletlu, tletcl and so on):
             new letters of Latin, Greek and Cyrillic, made by
             train/term_letters.py from the strokes drawn before (turned,
             mirrored, made small, with a hook, a bar or a tail) or drawn
             in that file. No set made before holds any of them.
    tscr...  the characters of the term-scripts bundles, one tier for
             each set of font/term-scripts.txt: the double-struck,
             sans-serif and monospace alphabets (tscrm...) and the rest
             train/term_scripts.py describes. No set made before holds
             any of them.
    trst...  the characters neuronte-term-rest-v1 adds, one tier for each
             set of font/term-rest.txt (trsth, trstl and so on): Hebrew
             letters and presentation forms, Lao letters and vowel signs,
             and one-colour faces and moon phases, drawn there or made by
             train/term_rest.py. NAMErI is group net I of set NAME alone.
    tchr...  the symbols neuronte-kilix-chrome-v1 holds, one tier for each
             set of font/kilix-chrome.txt: the bell mark, title bar
             buttons, widget symbols, the battery and weather, drawn
             there or made by train/kilix_chrome.py.
    tchw...  the symbols neuronte-kilix-chrome-v2 holds, one tier for each
             set of font/kilix-chrome-2.txt: the same symbols and the sun
             and the cloud, drawn for a box of two cells (the bell for
             one), put in the cell by train/kilix_chrome2.py.
    twd...   the wide characters of the neuronte-wide bundles, drawn for a
             box of two cells by train/wide.py: twdf the fullwidth forms,
             twds the signs, emoticons and transport, twdp Miscellaneous
             Symbols and Pictographs, twdu the supplements. One tier for
             each set; NAMErI is group net I of set NAME alone; wideforms,
             widesymbols, widepict and widesupp are the four bundles.
    ui1      the desktop face, printable ASCII and U+2026, from
    ...      font/ui-EM.txt, one file for every em from 1 to 128 except
    ui128    44. Stems are one pixel wide through 16, two from 17
             through 26, and three from 27. Each inked pixel is a round
             dot, joined to the inked pixel beside it and the one below.
             The 8 px face: baseline row 6, x-height row 2, UI_TOP 5.
    ui3i     the italic of that face, from font/ui-3-italic.txt and so
    ...      on, at every integer size from 3 through 32
    ui32i    pixels. The same pixels, sheared on the grid so the top sits
             to the right of the bottom, with the advance widened to fit.
    uilarge  the same face above 32 pixels, from font/ui-large.txt: the
             first-pass strokes, drawn once for every em and blended, with
             a pen 3/32 em wide, the 32 px drawing's three-pixel stem.

Sets, each a list of tiers: ascii; draw (box, block, shade, braille);
symbol; accent; full, which is all of those; tsymbol, tgreek,
tcyrillic, tletter (the two scripts) and terminal (all three); and three sets for choosing
how the mosaics join the bundle: pixel (block, mosaic), pixelbraille
(block, mosaic, braille) and boxshade (box, shade); the sets of
font/term-latin.txt, each its tier alone, and termlatin, all of them; the sets of
font/term-letters.txt, each its tier alone, and termletters, all of them; the sets of
font/term-scripts.txt, each its tier alone, and termmathalpha, termsyllabics and
termscripts, each all the sets of its bundle. The sets ui1 to
ui128, except ui44, the italic sets ui3i to ui32i, and uilarge, are each their
tier alone. tmath, tsym and tding are their tiers; tmath12, tmath10 and
tmath8 divide the first, and the sets of the others are named the same way.
The desktop sets share their scalars with ascii and with each other, so
they join no other set, and their nets no bundle.
Each has a pen of its own, in PENS: a little over one pixel wide at its em
for pixel faces, and 3/32 em for uilarge.

field() gives the target: the signed distance to the ink edge, positive
inside, divided by tau and clamped to -1..1, at grid nodes 1/n cell width
apart. Lines and blocks that meet the cell edge run on past it, so
neighbouring cells join.

Powerline (U+E0A0..U+E0A3, U+E0B0..U+E0BF, U+E0D6, U+E0D7) and progress
(U+EE00..U+EE0B) are made here by rule, the way the blocks are. Each is
one foreground layer. Separators and bar pieces run past the cell edge
so neighbours join. colour_icons() adds them to the drawings in
font/icons.txt.

python3 train/glyphs.py lists the full set and checks it.
"""
import math
import os
import re
import sys
import unicodedata

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strokes  # noqa: E402
import term_scripts  # noqa: E402

OCTANTS = os.path.join(strokes.ROOT, "font", "octants.txt")


def _desktop_top(em):
    """Cell row of a desktop face's first pixel row.

    The path baseline sits at round(7 * (em - stem) / 9), and the ink
    baseline is stem - 1 rows below that. UI_TOP puts that ink baseline
    on cell row (135 * em) // 100. Sizes 18 and 20 were fitted by hand,
    one row higher than this rule. The 8 and 9 px faces were drawn on
    their own and land where the rule puts them. 44 is drawn on a branch
    of its own and is left out here.
    """
    stem = 1 if em <= 16 else 2 if em <= 26 else 3
    k = (em - stem) / 9
    baseline = round(7 * k) + stem - 1
    return (135 * em) // 100 - baseline


_HAND_TOP = {18: 10, 20: 11}  # hand-fitted; the rule above is one row lower
UI_TOP = {em: _HAND_TOP.get(em, _desktop_top(em))
          for em in range(1, 129) if em != 44}
# 8 px drawing rows: baseline 6, x-height 2. With UI_TOP 5 the baseline is cell row 11.
UI = {em: os.path.join(strokes.ROOT, "font", f"ui-{em}.txt") for em in UI_TOP}
UI_ITALIC = {em: os.path.join(strokes.ROOT, "font", f"ui-{em}-italic.txt")
             for em in range(3, 33)}  # 1/2 px cannot express a distinct slant
PEN = 0.075                 # the pen radius, in cell widths
PENS = {f"ui{em}": 0.55 / em for em in UI_TOP}  # sets drawn with another: 1.1 pixels wide at their em
PENS.update({f"ui{em}i": 0.55 / em for em in UI_ITALIC})  # the italic uses the same pen
UI_LARGE = os.path.join(strokes.ROOT, "font", "ui-large.txt")
LARGE_FROM = 33             # the least em drawn by uilarge; below it, a pixel face for each em
LARGE_INK = (0.6, 1.6)      # where uilarge's ink lies in the cell, in em, top to bottom
LARGE_BASELINE = 1.35       # the centre of uilarge's baseline strokes, in em down the cell
PENS["uilarge"] = 3 / 64    # 3/32 em wide, three pixels at 32
PENS["uilargex"] = PENS["uilarge"]  # uilarge and its composed Latin-1 letters
PENS["uilargel1"] = PENS["uilarge"]  # those letters alone, to train beside uilarge's nets
UI_LARGE_SIGNS = os.path.join(strokes.ROOT, "font", "ui-large-latin1-signs.txt")  # the other 38 of Latin-1
PENS["uilargel1s"] = PENS["uilarge"]  # those 38 alone, to train beside the nets above
PENS["uilargexx"] = PENS["uilarge"]  # uilarge, its composed letters and the 38: all of Latin-1
PENS["uilargems"] = PENS["uilarge"]  # Neuronte Sans Metric's strokes (train/metric_sans.py), the same pen
# Latin-1 of the pixel faces 1-16 px (font/ui-EM-latin1.txt, italic 3-16 px
# font/ui-EM-latin1-italic.txt): set uiEMl1 / uiEMl1i is U+00A0..U+00FF alone,
# to train beside the face's unchanged ASCII nets.
UI_LATIN1 = {em: os.path.join(strokes.ROOT, "font", f"ui-{em}-latin1.txt") for em in range(1, 17)}
UI_LATIN1_ITALIC = {em: os.path.join(strokes.ROOT, "font", f"ui-{em}-latin1-italic.txt") for em in range(3, 17)}
PENS.update({f"ui{em}l1": 0.55 / em for em in UI_LATIN1})
PENS.update({f"ui{em}l1i": 0.55 / em for em in UI_LATIN1_ITALIC})
# Neuronte Sans Metric (lane metric-sans): Helvetica's advances, the faces redrawn
# to its proportions. uilargems is train/metric_sans.py's strokes (33 px up and
# the scaled 17-32 px face); uiEMms and uiEMmsi are font/metric-sans-EM(-italic).txt.
UI_METRIC = {em: os.path.join(strokes.ROOT, "font", f"metric-sans-{em}.txt") for em in range(1, 17)}
UI_METRIC_ITALIC = {em: os.path.join(strokes.ROOT, "font", f"metric-sans-{em}-italic.txt") for em in range(3, 17)}
PENS.update({f"ui{em}ms": 0.55 / em for em in UI_METRIC})
PENS.update({f"ui{em}msi": 0.55 / em for em in UI_METRIC_ITALIC})
# Its drawn bold 9-16 px (font/metric-sans-EM-bold(-italic).txt, tools/make-metric-sans-bold.py):
# sets uiEMmsb and uiEMmsbi, drawn with bold = 0 from their own files.
UI_METRIC_BOLD = {em: os.path.join(strokes.ROOT, "font", f"metric-sans-{em}-bold.txt") for em in range(9, 17)}
UI_METRIC_BOLD_ITALIC = {em: os.path.join(strokes.ROOT, "font", f"metric-sans-{em}-bold-italic.txt") for em in range(9, 17)}
PENS.update({f"ui{em}msb": 0.55 / em for em in UI_METRIC_BOLD})
PENS.update({f"ui{em}msbi": 0.55 / em for em in UI_METRIC_BOLD_ITALIC})
# Its greyscale faces at 8-16 px (train/metric_sans_grey.py): the large strokes hinted
# onto each binary face, drawn with a one-pixel pen. Sets uiEMmsg and uiEMmsgi.
UI_METRIC_GREY = range(8, 17)
PENS.update({f"ui{em}msg": 0.5 / em for em in UI_METRIC_GREY})
PENS.update({f"ui{em}msgi": 0.5 / em for em in UI_METRIC_GREY})
PAD = 0.25                  # how far edge lines and blocks run past the cell
LIGHT, HEAVY = 0.06, 0.12   # half widths of box lines, in cell widths
DOUBLE = 0.19               # offset of each line of a double line from its centre line
CX, CY = 0.5, 1.0           # where box lines meet
BRAILLE_R = 0.11            # Braille dot radius; the dots sit on a lattice 0.5 apart
CENTRE = 0.975              # the maths line, where the asterisks sit
FAR = -10.0                 # the field of an empty glyph


def rect(x0, y0, x1, y1):
    return ("poly", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


# Box drawing: lines from the centre to each side.

SIDES = ("up", "right", "down", "left")
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
ACROSS = {"up": ("left", "right"), "down": ("left", "right"),
          "left": ("up", "down"), "right": ("up", "down")}
KIND = {"LIGHT": 1, "SINGLE": 1, "HEAVY": 2, "DOUBLE": 3}
REACH = {0: 0.0, 1: LIGHT, 2: HEAVY, 3: DOUBLE + LIGHT}  # half width across each kind
DIRS = {"UP": ("up",), "DOWN": ("down",), "LEFT": ("left",), "RIGHT": ("right",),
        "VERTICAL": ("up", "down"), "HORIZONTAL": ("left", "right")}


def _side(side, half, reach):
    """A bar of half width `half` from the far edge to `reach` past the centre."""
    if side == "left":
        return rect(-PAD, CY - half, CX + reach, CY + half)
    if side == "right":
        return rect(CX - reach, CY - half, 1 + PAD, CY + half)
    if side == "up":
        return rect(CX - half, -PAD, CX + half, CY + reach)
    return rect(CX - half, CY - reach, CX + half, 2 + PAD)


def junction(arms):
    """Shapes for arms {side: 1 light, 2 heavy, 3 double} meeting at the centre.

    A line runs past the centre to the far side of the arms across it.
    Where there are none, it runs on into an opposite arm at least as
    heavy, so the two leave no seam. A double line is a wide bar with a
    channel cut along it; channels of doubles that meet join, and single
    lines are added after the cut, so they cross a double.
    """
    outer, channel, single = [], [], []
    inner = DOUBLE - LIGHT
    for side, kind in arms.items():
        across = [arms.get(s, 0) for s in ACROSS[side]]
        reach = max(REACH[k] for k in across)
        opp = arms.get(OPPOSITE[side], 0)
        if kind == 3:
            outer.append(_side(side, DOUBLE + LIGHT, max(reach, DOUBLE + LIGHT if opp == 3 else 0)))
            channel.append(_side(side, inner, inner if 3 in across else max(reach, inner if opp == 3 else 0)))
        else:
            half = REACH[kind]
            single.append(_side(side, half, max(reach, half if REACH[opp] >= half else 0)))
    return outer + [("cut", c) for c in channel] + single


def arms_of(words):
    """Arms from a name such as LIGHT DOWN AND RIGHT, DOWN LIGHT AND RIGHT
    HEAVY or LIGHT LEFT AND HEAVY RIGHT. A weight word either follows its
    directions or leads them."""
    arms, pending, lead = {}, [], None

    def give(dirs, kind):
        for d in dirs:
            if d in arms:
                raise ValueError(f"{d} given twice in {' '.join(words)}")
            arms[d] = kind

    for w in words:
        if w in KIND:
            if pending and lead is None:  # DOWN LIGHT: the weight follows
                give(pending, KIND[w])
            else:                         # LIGHT DOWN: the weight leads
                if pending:
                    give(pending, lead)
                lead = KIND[w]
            pending = []
        elif w in DIRS:
            pending += DIRS[w]
        elif w != "AND":
            raise ValueError(f"unknown word {w} in {' '.join(words)}")
    if pending:
        if lead is None:
            raise ValueError(f"no weight for {pending} in {' '.join(words)}")
        give(pending, lead)
    return arms


def dashes(vertical, n, half):
    """n dashes, each 0.6 of its period and centred in it, so a row of
    cells keeps the rhythm."""
    length = 2.0 if vertical else 1.0
    period = length / n
    out = []
    for k in range(n):
        a, b = (k + 0.2) * period, (k + 0.8) * period
        out.append(rect(CX - half, a, CX + half, b) if vertical else rect(a, CY - half, b, CY + half))
    return out


def arc(v, h):
    """A quarter circle of radius 0.5 joining the v (up/down) arm to the
    h (left/right) arm, with straight runs past the cell edge."""
    sx, sy = (1 if h == "RIGHT" else -1), (1 if v == "DOWN" else -1)
    r = 0.5
    cx, cy = CX + r * sx, CY + r * sy
    a0 = math.atan2(0, -r * sx)
    a1 = math.atan2(-r * sy, 0)
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    elif a0 - a1 > math.pi:
        a1 += 2 * math.pi
    pts = [(CX, CY + sy * (1 + PAD))]
    pts += [(cx + r * math.cos(a0 + (a1 - a0) * i / 9), cy + r * math.sin(a0 + (a1 - a0) * i / 9))
            for i in range(10)]
    pts.append((CX + sx * (0.5 + PAD), CY))
    return [("seg", *pts[i], *pts[i + 1], LIGHT) for i in range(len(pts) - 1)]


def diagonal(x0, y0, x1, y1):
    e = 0.15
    dx, dy = x1 - x0, y1 - y0
    return [("seg", x0 - e * dx, y0 - e * dy, x1 + e * dx, y1 + e * dy, LIGHT)]


def box(ch):
    words = unicodedata.name(ch).split()
    assert words[:2] == ["BOX", "DRAWINGS"], ch
    words = words[2:]
    if "DASH" in words:
        n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[words[1]]
        return dashes(words[-1] == "VERTICAL", n, REACH[KIND[words[0]]])
    if "ARC" in words:
        return arc(words[2], words[4])
    if "DIAGONAL" in words:
        if words[-1] == "CROSS":
            return diagonal(1, 0, 0, 2) + diagonal(0, 0, 1, 2)
        if words[2:4] == ["UPPER", "RIGHT"]:
            return diagonal(1, 0, 0, 2)
        return diagonal(0, 0, 1, 2)
    return junction(arms_of(words))


# Block elements.

NUM = {"ONE": 1, "THREE": 3, "FIVE": 5, "SEVEN": 7}
DEN = {"EIGHTH": 8, "EIGHTHS": 8, "QUARTER": 4, "QUARTERS": 4}


def quadrant(name):
    """The 2 x 2 lattice bits of a QUADRANT ... name."""
    cell = {("UPPER", "LEFT"): 1, ("UPPER", "RIGHT"): 2, ("LOWER", "LEFT"): 4, ("LOWER", "RIGHT"): 8}
    return sum(cell[tuple(q.split())] for q in name[len("QUADRANT "):].split(" AND "))


def block(ch):
    name = unicodedata.name(ch)
    words = name.split()
    if name == "FULL BLOCK":
        return [rect(-PAD, -PAD, 1 + PAD, 2 + PAD)]
    if words[0] == "QUADRANT":
        return lattice(quadrant(name), 2)
    assert words[-1] == "BLOCK", name
    frac = 0.5 if words[1] == "HALF" else NUM[words[1]] / DEN[words[2]]
    return [{"UPPER": rect(-PAD, -PAD, 1 + PAD, 2 * frac),
             "LOWER": rect(-PAD, 2 - 2 * frac, 1 + PAD, 2 + PAD),
             "LEFT": rect(-PAD, -PAD, frac, 2 + PAD),
             "RIGHT": rect(1 - frac, -PAD, 1 + PAD, 2 + PAD)}[words[0]]]


def shade(ch):
    """Light, medium and dark shade: squares a quarter cell width across
    on a lattice that tiles across cells, 25, 50 and 75 percent ink."""
    q = 0.25
    level = {0x2591: 1, 0x2592: 2, 0x2593: 3}[ord(ch)]

    def square(x0, y0):
        x1, y1 = x0 + q, y0 + q
        # a square on the cell edge runs past it, so neighbours join
        return rect(-PAD if x0 <= 0 else x0, -PAD if y0 <= 0 else y0,
                    1 + PAD if x1 >= 1 else x1, 2 + PAD if y1 >= 2 else y1)

    if level == 2:
        return [square(i * q, j * q) for i in range(4) for j in range(8) if (i + j) % 2 == 0]
    holes = [rect(0.125 + 0.5 * i, 0.125 + 0.5 * j, 0.375 + 0.5 * i, 0.375 + 0.5 * j)
             for i in range(2) for j in range(4)]
    if level == 1:
        return holes
    return [rect(-PAD, -PAD, 1 + PAD, 2 + PAD)] + [("cut", h) for h in holes]


SHADES = (0x2591, 0x2592, 0x2593)


# Braille: bit k raises dot k + 1. Dots 1-3 and 7 are the left column,
# 4-6 and 8 the right, top to bottom.

DOTS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]


def braille(bits):
    out = []
    for k, (c, r) in enumerate(DOTS):
        if bits >> k & 1:
            x, y = 0.25 + 0.5 * c, 0.25 + 0.5 * r
            out.append(("seg", x, y, x, y, BRAILLE_R))
    return out


# Mosaics: the filled cells of a lattice two cells across and 3 or 4
# down, numbered 1 2 / 3 4 / ... by row; bit n - 1 is cell n. Rows are
# thirds or quarters of the cell height, exactly, not snapped to pixels.

# The octant patterns Unicode encodes outside U+1CD00..U+1CDE5 and not
# among the block elements. train/mosaics.py checks them against
# Unicode's names.
SUBSTITUTES = {
    0x1FB82: 0b00000011,  # upper one quarter
    0x1FB85: 0b00111111,  # upper three quarters
    0x1FBE6: 0b00010100,  # middle left one quarter
    0x1FBE7: 0b00101000,  # middle right one quarter
    0x1CEA0: 0b10000000,  # right half lower one quarter
    0x1CEA3: 0b01000000,  # left half lower one quarter
    0x1CEA8: 0b00000001,  # left half upper one quarter
    0x1CEAB: 0b00000010,  # right half upper one quarter
}


def lattice(bits, rows):
    """The filled cells as rectangles. Each run of rows with the same
    filled columns is one rectangle. A run reaches PAD into the row next
    to it when that row is filled across all of the run's columns, so the
    union has no seam and no ink falls in an empty cell. Edges on the
    cell's border run past it, so neighbouring cells join."""
    h = 2 / rows
    span = [bits >> (2 * r) & 3 for r in range(rows)]  # 1 left, 2 right, 3 both
    out, r = [], 0
    while r < rows:
        s, top = span[r], r
        while r + 1 < rows and span[r + 1] == s:
            r += 1
        if s:
            y0 = -PAD if top == 0 else h * top - (PAD if span[top - 1] & s == s else 0)
            y1 = 2 + PAD if r == rows - 1 else h * (r + 1) + (PAD if span[r + 1] & s == s else 0)
            out.append(rect(-PAD if s & 1 else 0.5, y0, 1 + PAD if s & 2 else 0.5, y1))
        r += 1
    return out


def sextant(cp):
    """(bits, 3) for U+1FB00..U+1FB3B: patterns 1..62 in order, leaving out
    the left and right halves, 21 and 42, which are block elements."""
    p = cp - 0x1FB00 + 1
    p += p >= 21
    p += p >= 42
    return p, 3


def octants():
    """{code point: bits} from font/octants.txt."""
    out = {}
    with open(OCTANTS, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#")[0].split()
            if not line:
                continue
            cp, cells = int(line[0][2:], 16), line[1]
            out[cp] = sum(1 << (int(d) - 1) for d in cells)
    if len(out) != 230 or set(out) != set(range(0x1CD00, 0x1CDE6)):
        raise ValueError("octants.txt must hold exactly U+1CD00..U+1CDE5")
    return out


def mosaics():
    """{code point: (bits, rows)} for the mosaic tier."""
    out = {cp: sextant(cp) for cp in range(0x1FB00, 0x1FB3C)}
    out.update({cp: (bits, 4) for cp, bits in octants().items()})
    out.update({cp: (bits, 4) for cp, bits in SUBSTITUTES.items()})
    return out


# Asterisks.

def teardrop(ang, length, tip):
    """A spoke from the centre, sharp at the centre and round at the tip."""
    a = math.radians(ang)
    cx, cy = 0.5 + length * math.cos(a), CENTRE + length * math.sin(a)
    b = math.acos(tip / length)
    a0, a1 = a + math.pi + b, a + 3 * math.pi - b
    arc_pts = [(cx + tip * math.cos(a0 + (a1 - a0) * i / 16), cy + tip * math.sin(a0 + (a1 - a0) * i / 16))
               for i in range(17)]
    return ("poly", [(0.5, CENTRE)] + arc_pts)


def spokes(n, length, tip, start=-90.0):
    hub = ("seg", 0.5, CENTRE, 0.5, CENTRE, tip * 0.8)
    return [teardrop(start + 360.0 * k / n, length, tip) for k in range(n)] + [hub]


def star(points, outer, inner):
    pts = []
    for k in range(2 * points):
        a = math.radians(-90 + 180.0 * k / points)
        r = outer if k % 2 == 0 else inner
        pts.append((0.5 + r * math.cos(a), CENTRE + r * math.sin(a)))
    return [("poly", pts)]


def asterisks():
    return {
        "✢": spokes(4, 0.28, 0.1),
        "✳": [("seg", 0.5, CENTRE, 0.5 + 0.33 * math.cos(math.radians(45 * k)),
                    CENTRE + 0.33 * math.sin(math.radians(45 * k)), 0.06) for k in range(8)],
        "✶": star(6, 0.42, 0.42 / math.sqrt(3)),
        "✻": spokes(6, 0.295, 0.085),
        "✽": spokes(8, 0.3, 0.08),
    }


# The desktop face, drawn as pixels.

def pixel_face(em, path=None):
    """{char: (advance in pixels, rows)} from a desktop-face file. A row
    is a string of . and #, starting at the pen. path defaults to
    font/ui-EM.txt; the italic files are font/ui-EM-italic.txt."""
    src = UI[em] if path is None else path
    out, ch = {}, None
    with open(src, encoding="utf-8") as fh:
        for num, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")
            # A bare "#" before the first character is a comment. Once a
            # character is open it is a one-pixel row: the line "#" is
            # the only way to write a row that is a single inked pixel.
            if line.startswith("# ") or not line or (line == "#" and ch is None):
                continue
            if " " in line:
                name, _, adv = line.partition(" ")
                ch = chr(int(name[2:], 16)) if name.startswith("U+") else name
                if len(ch) != 1 or ch in out or not adv.isdigit() or not 1 <= int(adv) < 2 * em:
                    raise ValueError(f"{src}:{num}: bad or repeated character line {line!r}")
                out[ch] = (int(adv), [])
            elif ch is None or set(line) - set(".#") or len(line) > em:
                raise ValueError(f"{src}:{num}: a row is . and #, at most {em} of them")
            else:
                out[ch][1].append(line)
    for ch, (adv, rows) in out.items():
        if len(rows) != em or len({len(r) for r in rows}) != 1:
            raise ValueError(f"{src}: U+{ord(ch):04X} is not {em} rows of one length")
    return out


def traced(rows, em):
    """Pen strokes for a pixel drawing, in cell units. Each inked pixel is
    joined to the inked pixel on its right and the one below. A pixel with
    neither is a dot. Pixels that touch only at a corner are not joined:
    a slanted stroke would half cover the clear pixels beside it."""
    ink = {(c, r) for r, row in enumerate(rows) for c, v in enumerate(row) if v == "#"}

    def at(c, r):
        return (c + 0.5) / em, (UI_TOP[em] + r + 0.5) / em

    out, joined = [], set()
    for c, r in sorted(ink):
        for q in ((c + 1, r), (c, r + 1)):
            if q in ink:
                out.append(("seg", *at(c, r), *at(*q), None))
                joined.update(((c, r), q))
    return out + [("seg", *at(c, r), *at(c, r), None) for c, r in sorted(ink - joined)]


def large_rows(em):
    """(top, rows, baseline) of uilarge at an em of em pixels: the first
    cell row of its ink, how many rows from there hold ink, and the last
    of those rows that the baseline strokes cover more than half, counted
    from top. A desktop that draws by a pixel face's UI_TOP and baseline
    row uses these instead above 32 pixels."""
    if em < LARGE_FROM:
        raise ValueError(f"uilarge starts at {LARGE_FROM} pixels, not {em}")
    top = math.floor(LARGE_INK[0] * em)
    base = (LARGE_BASELINE + PENS["uilarge"]) * em  # the bottom edge of the baseline strokes
    return top, math.ceil(LARGE_INK[1] * em) - top, math.floor(base - 0.5) - top


# Composed letters.
LETTERS = os.path.join(strokes.ROOT, "font", "letters.txt")
MARKS = os.path.join(strokes.ROOT, "font", "marks.txt")
ABOVE = {0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x30A, 0x30B, 0x30C, 0x312}
BELOW = {0x326, 0x327, 0x328}
RAISE = 0.23           # how far marks above move up for a capital
SHORT_TOP = 0.58       # where a capital, or an ascender, under a mark now starts
BASELINE, XHEIGHT = 1.5, 0.8
# Marks drawn differently on some letters, as fonts commonly do.
CARON_BESIDE = {"d": 0.89, "l": 0.72, "t": 0.66, "L": 0.45}   # caron as a comma beside the stem, at x
COMMA_BELOW = set("GKLNRknlr")                                # cedilla as a comma below
TURNED_COMMA = {"g"}                                          # cedilla as a turned comma above
DOTLESS = {"i": "\u0131", "j": "\u0237"}
# The spacing marks, alone in the cell, and the mark each one is.
SPACING = {0xA8: 0x308, 0xAF: 0x304, 0xB4: 0x301, 0xB8: 0x327, 0x2C6: 0x302, 0x2C7: 0x30C,
           0x2D8: 0x306, 0x2D9: 0x307, 0x2DA: 0x30A, 0x2DB: 0x328, 0x2DC: 0x303, 0x2DD: 0x30B}
CENTRE_X = {"\u0131": 0.5, "\u0237": 0.65, "J": 0.6, "l": 0.5}  # where marks above centre


def points(shapes):
    for sh in shapes:
        sh = sh[1] if sh[0] == "cut" else sh
        if sh[0] == "seg":
            yield sh[1], sh[2]
            yield sh[3], sh[4]
        else:
            yield from sh[1]


def moved(shapes, f):
    """The shapes with every point (x, y) sent to f(x, y)."""
    out = []
    for sh in shapes:
        if sh[0] == "cut":
            out.append(("cut", moved([sh[1]], f)[0]))
        elif sh[0] == "seg":
            (x0, y0), (x1, y1) = f(sh[1], sh[2]), f(sh[3], sh[4])
            out.append(("seg", x0, y0, x1, y1, sh[5]))
        else:
            out.append(("poly", [f(x, y) for x, y in sh[1]]))
    return out


def shortened(shapes, capital):
    """Room for a mark above: a capital is scaled down onto the baseline
    from SHORT_TOP; a lowercase letter's ascender is squeezed into
    SHORT_TOP..x-height and the rest left alone."""
    top = min((y for _, y in points(shapes)), default=SHORT_TOP)
    if top >= SHORT_TOP:
        return shapes
    if capital:
        k = (BASELINE - SHORT_TOP) / (BASELINE - top)
        return moved(shapes, lambda x, y: (x, BASELINE - (BASELINE - y) * k))
    k = (XHEIGHT - SHORT_TOP) / (XHEIGHT - top)
    return moved(shapes, lambda x, y: (x, XHEIGHT - (XHEIGHT - y) * k if y < XHEIGHT else y))


def bottom_x(shapes, right=False):
    """Where a mark below hangs: the middle of the lowest points, or the
    rightmost of them."""
    pts = list(points(shapes))
    low = max(y for _, y in pts)
    xs = [x for x, y in pts if y > low - 0.005]
    return max(xs) if right else (min(xs) + max(xs)) / 2


def with_mark(letter, mark, base, marks, centre_x=CENTRE_X):
    """The shapes of letter (None for a spacing mark alone) with mark."""
    capital = letter is not None and letter.isupper()
    if letter in CARON_BESIDE and mark == 0x30C:
        mark, at = 0x315, CARON_BESIDE[letter]
    elif letter in COMMA_BELOW and mark == 0x327:
        mark = 0x326
    elif letter in TURNED_COMMA and mark == 0x327:
        mark = 0x312
    if letter in DOTLESS and mark in ABOVE:
        letter = DOTLESS[letter]
    shapes = [] if letter is None else base[letter]
    if mark in ABOVE:
        shapes = shortened(shapes, capital)
        if letter is None:
            at = 0.5
        elif letter in centre_x:
            at = centre_x[letter]
        else:
            xs = [x for x, _ in points(shapes)]
            at = (min(xs) + max(xs)) / 2
        dy = -RAISE if capital else 0.0
    elif mark in BELOW:
        at = 0.5 if letter is None else bottom_x(shapes, right=mark == 0x328)
        dy = 0.0
    else:
        dy = 0.0  # beside the stem, at the x chosen above
    dx = at - 0.5
    return shapes + moved(marks[mark], lambda x, y: (x + dx, y + dy))


def accents():
    """{char: shapes} for the accent tier."""
    base = strokes.parse(strokes.STROKES)
    letters = strokes.parse(LETTERS)
    base.update(letters)
    marks = {ord(c): m for c, m in strokes.parse(MARKS).items()}
    out = {c: g for c, g in letters.items() if ord(c) not in TERMINAL}
    del out["\u0237"]  # dotless j is a base, not in the set: it is Latin Extended-B
    wanted = [c for c in range(0xC0, 0x180) if c != 0xD7] + sorted(SPACING)
    for c in wanted:
        ch = chr(c)
        if ch in out:
            continue
        nfd = unicodedata.normalize("NFD", ch)
        if c in SPACING:
            letter, mark = None, SPACING[c]
        elif len(nfd) == 2 and nfd[0] in base and ord(nfd[1]) in marks:
            letter, mark = nfd[0], ord(nfd[1])
        else:
            raise ValueError(f"U+{c:04X} {unicodedata.name(ch)}: no rule; draw it in letters.txt")
        out[ch] = with_mark(letter, mark, base, marks)
    return out


# The terminal characters split-v9 adds, in code point order. The symbol and
# accent tiers leave them out; tsymbol, tgreek and tcyrillic are made of exactly these.
TERMINAL_SYMBOLS = tuple(sorted(
    [0x2713, 0x2715, 0x2716, 0x2717, 0x2718, 0x2611] +
    [0x2194, 0x2195, 0x2196, 0x2198, 0x2199, 0x21A9, 0x21AA, 0x21B5, 0x21D0, 0x21D1, 0x21D2, 0x21D3, 0x21D4,
     0x279C, 0x27A4, 0x25B6, 0x25C0, 0x25B4, 0x25C2] +
    [0x25E6, 0x2023, 0x25CB, 0x25C7, 0x25A0, 0x25A1, 0x25AA, 0x25AB, 0x2605, 0x2606] +
    [0xB1, 0x2212, 0x2264, 0x2265, 0x2260] +
    [0xA2, 0xA3, 0xA5, 0x20AC, 0x20BD, 0x20B4, 0xB5, 0xAE, 0x2122] +
    [0x2070, 0xB9, 0xB2, 0xB3] + list(range(0x2074, 0x207A)) + list(range(0x2080, 0x208A)) + [0xBC, 0xBE, 0xAA, 0xBA] +
    [0x2039, 0xAB, 0xBB, 0x2020, 0x2021, 0xA7, 0xB6, 0xA1, 0xBF, 0xA6, 0xAC, 0x201E] +
    [0x221E, 0x221A, 0x2211, 0x220F, 0x222B, 0x2202, 0x2206, 0x2207, 0x2208, 0x2209,
     0x2229, 0x222A, 0x2282, 0x2283, 0x2286, 0x2287, 0x2227, 0x2228] +
    [0x2387, 0x2630, 0x23CE, 0x2318, 0x2325, 0x21E7, 0x2303, 0x23F1, 0x26A0, 0x2116]))
TERMINAL_LETTERS = tuple(sorted(
    [0x386, 0x388, 0x389, 0x38A, 0x38C, 0x38E, 0x38F, 0x390, 0x3AA, 0x3AB,
     0x3AC, 0x3AD, 0x3AE, 0x3AF, 0x3B0, 0x3CA, 0x3CB, 0x3CC, 0x3CD, 0x3CE] +
    [0x400] + list(range(0x402, 0x410)) + [0x450] + list(range(0x452, 0x460)) + [0x490, 0x491]))
TERMINAL = frozenset(TERMINAL_SYMBOLS + TERMINAL_LETTERS)
TERMINAL_GREEK = tuple(c for c in TERMINAL_LETTERS if c < 0x400)
TERMINAL_CYRILLIC = tuple(c for c in TERMINAL_LETTERS if c >= 0x400)

# Scaled digits and letters. Strokes.txt's digits fill x 0.2..0.8 and y
# 0.4..1.5; each copy keeps the pen, so it is a little bolder for its size.
SUPERSCRIPT = {0x2070: "0", 0xB9: "1", 0xB2: "2", 0xB3: "3", **{0x2070 + d: str(d) for d in range(4, 10)}}
SUBSCRIPT = {0x2080 + d: str(d) for d in range(10)}
SCRIPT_SCALE, SUPER_TOP, SUB_TOP = 0.55, 0.36, 1.04
FRACTIONS = {0xBC: "14", 0xBE: "34"}     # numerator, denominator, laid out as U+00BD
FRACTION_SCALE = 0.5
ORDINALS = {0xAA: "a", 0xBA: "o"}        # raised, smaller, underlined
ORDINAL_SCALE = 0.6
# Where marks above centre on Greek and Cyrillic smalls whose ends lean.
TERMINAL_CENTRE_X = {**CENTRE_X, "\u03b1": 0.47, "\u03b9": 0.44, "\u03b5": 0.53}
TERMINAL_DOTLESS = {"\u0456": "\u0131"}  # Ukrainian i takes its marks on the dotless i
# A Greek capital with tonos, as monotonic Greek sets it: the letter narrowed
# to the right of the cell, the tonos, a narrowed acute, before it at cap top.
TONOS_RIGHT, TONOS_SQUEEZE, TONOS_X, TONOS_NARROW, TONOS_DY = 0.97, 0.72, 0.145, 0.6, 0.07


def _scaled(shapes, k, cx, top, src_top=0.4):
    return moved(shapes, lambda x, y: (cx + (x - 0.5) * k, top + (y - src_top) * k))


def terminal_symbols():
    """{char: shapes} for the tsymbol tier."""
    drawn = strokes.parse(strokes.SYMBOLS)
    digits = strokes.parse(strokes.STROKES)
    out = {c: g for c, g in drawn.items() if ord(c) in TERMINAL}
    made = {}
    for cp, d in SUPERSCRIPT.items():
        made[chr(cp)] = _scaled(digits[d], SCRIPT_SCALE, 0.5, SUPER_TOP)
    for cp, d in SUBSCRIPT.items():
        made[chr(cp)] = _scaled(digits[d], SCRIPT_SCALE, 0.5, SUB_TOP)
    for cp, (num, den) in FRACTIONS.items():
        k = FRACTION_SCALE
        made[chr(cp)] = (_scaled(digits[num], k, 0.24, 0.4) + [("seg", 0.8, 0.45, 0.2, 1.45, None)] +
                         _scaled(digits[den], k, 0.71, 1.5 - 1.1 * k))
    for cp, letter in ORDINALS.items():
        made[chr(cp)] = (_scaled(digits[letter], ORDINAL_SCALE, 0.5, 0.4, src_top=0.8) +
                         [("seg", 0.28, 0.98, 0.72, 0.98, None)])
    if set(out) & set(made):
        raise ValueError("symbols.txt draws a terminal symbol glyphs.py makes")
    out.update(made)
    return out


def terminal_letters():
    """{char: shapes} for the tgreek and tcyrillic tiers."""
    base = strokes.parse(strokes.STROKES)
    letters = strokes.parse(LETTERS)
    base.update(letters)
    marks = {ord(c): m for c, m in strokes.parse(MARKS).items()}
    out = {c: g for c, g in letters.items() if ord(c) in TERMINAL_LETTERS}
    for c in TERMINAL_LETTERS:
        ch = chr(c)
        if ch in out:
            continue
        nfd = unicodedata.normalize("NFD", ch)
        letter, rest = nfd[0], [ord(m) for m in nfd[1:]]
        if rest == [0x308, 0x301]:
            rest = [0x344]   # dialytika and tonos, one mark
        if letter not in base or len(rest) != 1 or rest[0] not in marks:
            raise ValueError(f"U+{c:04X} {unicodedata.name(ch)}: no rule; draw it in letters.txt")
        mark = rest[0]
        if letter.isupper() and 0x391 <= ord(letter) <= 0x3A9 and mark == 0x301:
            acute = marks[0x301]
            mx = sum(x for x, _ in points(acute)) / len(list(points(acute)))
            out[ch] = (moved(base[letter], lambda x, y: (TONOS_RIGHT - (TONOS_RIGHT - x) * TONOS_SQUEEZE, y)) +
                       moved(acute, lambda x, y: (TONOS_X + (x - mx) * TONOS_NARROW, y + TONOS_DY)))
            continue
        if letter in TERMINAL_DOTLESS and mark in ABOVE:
            letter = TERMINAL_DOTLESS[letter]
        if mark == 0x344:  # placed as a mark above a small letter
            shapes = shortened(base[letter], False)
            xs = [x for x, _ in points(shapes)]
            at = TERMINAL_CENTRE_X.get(letter, (min(xs) + max(xs)) / 2)
            out[ch] = shapes + moved(marks[mark], lambda x, y: (x + at - 0.5, y))
            continue
        out[ch] = with_mark(letter, mark, base, marks, TERMINAL_CENTRE_X)
    return out


# The composed letters neuronte-term-latin-v1 adds: a letter the terminal
# bundle has, and one to three marks, by the Unicode decomposition. The
# list is font/term-latin.txt, one line per training set. Nothing here
# changes a set made before.
TERM_LATIN = os.path.join(strokes.ROOT, "font", "term-latin.txt")
MORE_ABOVE = {0x309, 0x30F, 0x311, 0x313, 0x314, 0x342}
MORE_BELOW = {0x323, 0x324, 0x325, 0x32D, 0x32E, 0x330, 0x331, 0x345}
HORN = 0x31B
# Where the horn leaves each letter, before the letter is shortened.
HORN_AT = {"O": (0.74, 0.50), "U": (0.8, 0.46), "o": (0.74, 0.87), "u": (0.8, 0.86)}
BREATHINGS = {0x313, 0x314}
GREEK_ACCENTS = {0x300, 0x301, 0x342}
# Two marks above stand one over the other, drawn with a thinner pen,
# STACK_PEN, so that both keep their shape. The lower one's lowest stroke
# is at STACK_BOTTOM over a small letter; the upper one's lowest stroke is
# STACK_GAP above the lower one's highest, two pens and a gap; and both
# are squeezed alike, each onto its own bottom, until the upper one's
# highest stroke is at STACK_TOP or below, a pen under the cell's top.
STACK_PEN = 0.058
STACK_BOTTOM, STACK_TOP, STACK_GAP = 0.60, 0.068, 0.161
CAPITAL_TOP2 = 0.70      # where a capital under two marks starts
# An acute, a grave or a hook over a breve is narrowed and stands a little
# way into its cup.
NESTED, NEST_NARROW, NEST_DEPTH = {0x300, 0x301, 0x309}, 0.6, 0.8
# Small letters whose ascender is where a mark would sit: the mark goes
# above the ascender instead, at the x given.
RAISED_SMALL = {"t": 0.42, "f": 0.5, "l": 0.5, "\u017f": 0.5}
RAISE_SMALL = 0.17
# Polytonic Greek. A breathing and an acute or grave stand side by side
# over a small letter, the accent narrowed. Before a capital, as the tonos
# is, the marks stand in a column at the left, the accent over the
# breathing, both with the thinner pen.
BESIDE_BREATHING, BESIDE_ACCENT, BESIDE_NARROW = -0.15, 0.135, 0.7
COLUMN_SQUEEZE, COLUMN_TOP, COLUMN_GAP = 1.0, 0.52, 0.32
PERISPOMENI_X, PERISPOMENI_NARROW = 0.16, 0.42
# Where a mark below hangs when the middle of the letter is taken.
BELOW_X = {"y": 0.7, "\u03b7": 0.4}
TERM_CENTRE_X = {**TERMINAL_CENTRE_X, "\u03b7": 0.47, "\u03c1": 0.5, "h": 0.56}


def term_latin_sets():
    """{set: [code points]} from font/term-latin.txt, in the file's order."""
    out = {}
    with open(TERM_LATIN, encoding="utf-8") as fh:
        for num, raw in enumerate(fh, 1):
            line = raw.split("#")[0].split()
            if not line:
                continue
            name, cps = line[0], line[1:]
            if not name.startswith("tl") or not cps or any(not c.startswith("U+") for c in cps):
                raise ValueError(f"{TERM_LATIN}:{num}: a line is a set named tl... and its U+XXXX")
            out.setdefault(name, []).extend(int(c[2:], 16) for c in cps)
    seen = [c for cps in out.values() for c in cps]
    if len(set(seen)) != len(seen):
        raise ValueError(f"{TERM_LATIN}: a character is listed twice")
    return out


def _span(shapes, axis):
    v = [p[axis] for p in points(shapes)]
    return min(v), max(v)


def _onto(shapes, bottom, k=1.0, narrow=1.0, x=None):
    """The mark with its lowest stroke at bottom, its height times k, and
    its width times narrow about its middle, which moves to x if given."""
    x0, x1 = _span(shapes, 0)
    mid = (x0 + x1) / 2
    to = mid if x is None else x
    low = _span(shapes, 1)[1]
    return moved(shapes, lambda px, py: (to + (px - mid) * narrow, bottom - (low - py) * k))


def _height(shapes):
    y0, y1 = _span(shapes, 1)
    return y1 - y0


def stacked(lower, upper, bottom, nested=False):
    """Two marks around x 0.5, upper over lower, the lower one's lowest
    stroke at bottom. nested: the upper stands in the lower one's cup."""
    h_lower = _height(lower) * (NEST_DEPTH if nested else 1.0)
    room = bottom - STACK_TOP - STACK_GAP
    k = min(1.0, room / max(h_lower + _height(upper), 1e-9))
    return _with_pen(_onto(lower, bottom, 1.0 if nested else k) +
                     _onto(upper, bottom - h_lower * k - STACK_GAP, k, NEST_NARROW if nested else 1.0), STACK_PEN)


def marks_above(above, marks, greek, bottom):
    """Two marks above, lowest first, around x 0.5."""
    lower, upper = above
    if greek and lower in BREATHINGS and upper in (0x300, 0x301):
        return (_onto(marks[lower], 0.56, x=0.5 + BESIDE_BREATHING) +
                _onto(marks[upper], 0.56, narrow=BESIDE_NARROW, x=0.5 + BESIDE_ACCENT))
    if greek and lower == 0x308 and upper == 0x301:
        return marks[0x344]
    if greek and lower == 0x308 and upper == 0x300:
        return moved(marks[0x344], lambda x, y: (1 - x, y))
    return stacked(marks[lower], marks[upper], bottom, lower == 0x306 and upper in NESTED)


def marks_before(above, marks):
    """The marks of a Greek capital, in a column at the left of the cell."""
    def one(mark, bottom, k):
        if mark == 0x342:
            return _onto(marks[mark], bottom, k, PERISPOMENI_NARROW, PERISPOMENI_X)
        return _onto(marks[mark], bottom, k, 1.0 if mark in BREATHINGS else TONOS_NARROW, TONOS_X)
    if len(above) == 1:
        return one(above[0], 0.56 + TONOS_DY, 1.0)
    breathing, accent = above
    k = COLUMN_SQUEEZE
    return _with_pen(one(accent, COLUMN_TOP, k) +
                     one(breathing, COLUMN_TOP + COLUMN_GAP + _height(marks[breathing]) * k, k), STACK_PEN)


def _shorten(shapes, capital, top):
    """shortened()'s map for a letter that must start at top."""
    first = min((y for _, y in points(shapes)), default=top)
    if first >= top:
        return lambda x, y: (x, y)
    if capital:
        k = (BASELINE - top) / (BASELINE - first)
        return lambda x, y: (x, BASELINE - (BASELINE - y) * k)
    k = (XHEIGHT - top) / (XHEIGHT - first)
    return lambda x, y: (x, XHEIGHT - (XHEIGHT - y) * k if y < XHEIGHT else y)


def composed(letter, ms, base, marks, greek=False):
    """The shapes of letter (None for marks alone in the cell) with the
    marks ms, in the order of the Unicode decomposition."""
    above = [m for m in ms if m in ABOVE or m in MORE_ABOVE]
    below = [m for m in ms if m in BELOW or m in MORE_BELOW]
    horn = [m for m in ms if m == HORN]
    if len(above) + len(below) + len(horn) != len(ms) or len(above) > 2 or len(below) > 1 or len(horn) > 1:
        raise ValueError(f"no rule for {letter!r} with " + " ".join(f"U+{m:04X}" for m in ms))
    capital = letter is not None and letter.isupper()
    drawn = DOTLESS.get(letter, letter) if above else letter
    shapes = [] if letter is None else base[drawn]
    anchor = HORN_AT.get(letter)
    out = []
    if greek and capital and set(above) & (BREATHINGS | GREEK_ACCENTS):
        shapes = moved(shapes, lambda x, y: (TONOS_RIGHT - (TONOS_RIGHT - x) * TONOS_SQUEEZE, y))
        out += marks_before(above, marks)
    elif above:
        two = len(above) == 2
        raised = capital or letter in RAISED_SMALL
        top = CAPITAL_TOP2 if capital and two else SHORT_TOP
        f = _shorten(shapes, capital, top)
        shapes = moved(shapes, f)
        if anchor:
            anchor = f(*anchor)
        if letter is None:
            at = 0.5
        elif letter in RAISED_SMALL:
            at = RAISED_SMALL[letter]
        elif drawn in TERM_CENTRE_X:
            at = TERM_CENTRE_X[drawn]
        else:
            x0, x1 = _span(shapes, 0)
            at = (x0 + x1) / 2
        if two:
            block = marks_above(above, marks, greek, top - STACK_GAP if raised else STACK_BOTTOM)
        else:
            dy = -RAISE if capital else -RAISE_SMALL if raised else 0.0
            block = moved(marks[above[0]], lambda x, y: (x, y + dy))
        out += moved(block, lambda x, y: (x + at - 0.5, y))
    for m in below:
        if letter is None:
            at = 0.5
        elif m in BELOW:
            at = bottom_x(shapes, right=m == 0x328)
        elif letter in BELOW_X:
            at = BELOW_X[letter]
        else:
            x0, x1 = _span(shapes, 0)
            at = (x0 + x1) / 2
        out += moved(marks[m], lambda x, y: (x + at - 0.5, y))
    if horn:
        if not anchor:
            raise ValueError(f"no place for a horn on {letter!r}")
        out += moved(marks[HORN], lambda x, y: (x + anchor[0], y + anchor[1]))
    return shapes + out


def term_latin():
    """{char: shapes} for every character in font/term-latin.txt. A
    character whose canonical composition is a character drawn before
    (the Greek oxia forms, the angstrom sign) has that one's drawing."""
    base = strokes.parse(strokes.STROKES)
    base.update(strokes.parse(LETTERS))
    marks = {ord(c): m for c, m in strokes.parse(MARKS).items()}
    older = {**accents(), **terminal_letters()}
    out = {}
    for cps in term_latin_sets().values():
        for c in cps:
            ch = chr(c)
            nfc = unicodedata.normalize("NFC", ch)
            if nfc != ch and nfc in older:
                out[ch] = older[nfc]
                continue
            alone = unicodedata.normalize("NFKD", ch)
            if alone[0] == " ":
                letter, ms = None, alone[1:]
            else:
                nfd = unicodedata.normalize("NFD", ch)
                letter, ms = nfd[0], nfd[1:]
            if ch in older or (letter is not None and letter not in base) or not ms:
                raise ValueError(f"U+{c:04X} {unicodedata.name(ch)}: not a letter drawn before and marks")
            greek = 0x370 <= c <= 0x3FF or 0x1F00 <= c <= 0x1FFF
            out[ch] = composed(letter, [ord(m) for m in ms], base, marks, greek)
    return out



# The letters neuronte-term-letters-v1 adds. train/term_letters.py makes
# the drawings; only the names of the sets are read here.
TERM_LETTERS_FILE = os.path.join(strokes.ROOT, "font", "term-letters.txt")


def term_letters_sets():
    """{set: [code points]} from the tlet... lines of font/term-letters.txt, in the file's order."""
    out = {}
    with open(TERM_LETTERS_FILE, encoding="utf-8") as fh:
        for num, raw in enumerate(fh, 1):
            line = raw.split("  # ")[0].split()
            if not line or not line[0].startswith("tlet"):
                continue
            name, cps = line[0], line[1:]
            if not cps or any(not c.startswith("U+") for c in cps):
                raise ValueError(f"{TERM_LETTERS_FILE}:{num}: a set line is tlet... and its U+XXXX")
            out.setdefault(name, []).extend(int(c[2:], 16) for c in cps)
    seen = [c for cps in out.values() for c in cps]
    if len(set(seen)) != len(seen):
        raise ValueError(f"{TERM_LETTERS_FILE}: a character is listed twice")
    return out


# Latin-1 letters for uilarge (set uilargex), composed like the accent tier:
# a uilarge letter and a mark of font/marks.txt, by the Unicode
# decomposition. The marks are drawn for strokes.txt's letters, so they are
# scaled by LARGE_MARK, uilarge's x-height-to-baseline over strokes.txt's,
# and keep strokes.txt's distance above the x-height. Over a capital a mark
# is flatter (LARGE_CAP_FLAT) and sits LARGE_CAP_GAP above the capital,
# which is scaled down onto the baseline from LARGE_SHORT_TOP so that the
# mark's ink stays inside uilarge's ink rows (LARGE_INK). A cedilla scales
# about the baseline. i and j lose their dot under a mark above. The
# spacing marks stand alone at the middle of the grave accent's advance.
# Characters with no such decomposition are not in the set.
LARGE_XHEIGHT, LARGE_CAP = 0.95, 0.75
LARGE_MARK = (LARGE_BASELINE - LARGE_XHEIGHT) / (BASELINE - XHEIGHT)
LARGE_SHORT_TOP = 0.87
LARGE_CAP_GAP = 0.14
LARGE_CAP_FLAT = 0.6


def _with_pen(shapes, r):
    """The shapes with every stroke drawn at radius r instead of the set's pen."""
    out = []
    for sh in shapes:
        if sh[0] == "cut":
            out.append(("cut", _with_pen([sh[1]], r)[0]))
        elif sh[0] == "seg":
            out.append(sh[:5] + (r,))
        else:
            out.append(sh)
    return out


def large_latin1(mark_pen=None):
    """{char: (shapes, advance source)} for the Latin-1 characters that uilarge
    can compose: the advance source is the character whose advance this one
    takes (the base letter; space for U+00A0; the grave accent for a
    spacing mark)."""
    base = strokes.parse(UI_LARGE)
    marks = {ord(c): m for c, m in strokes.parse(MARKS).items()}
    out = {"\u00a0": (base[" "], " ")}
    for c in range(0xA1, 0x100):
        ch = chr(c)
        nfd = unicodedata.normalize("NFD", ch)
        if c in SPACING:
            letter, mark = None, SPACING[c]
        elif len(nfd) == 2 and nfd[0] in base and ord(nfd[1]) in marks:
            letter, mark = nfd[0], ord(nfd[1])
        else:
            continue
        shapes = [] if letter is None else base[letter]
        k = LARGE_MARK
        if mark in ABOVE:
            if letter in DOTLESS:  # the dot is the stroke above the x-height
                shapes = [sh for sh in shapes if max(y for _, y in points([sh])) > LARGE_XHEIGHT - 0.01]
            capital = letter is not None and letter.isupper()
            xs = [x for x, _ in points(shapes)] or [0.0]
            cx = (min(xs) + max(xs)) / 2
            if capital:
                f = (LARGE_BASELINE - LARGE_SHORT_TOP) / (LARGE_BASELINE - LARGE_CAP)
                shapes = moved(shapes, lambda x, y: (x, LARGE_BASELINE - (LARGE_BASELINE - y) * f))
                low = max(y for _, y in points(marks[mark]))
                top = LARGE_SHORT_TOP - LARGE_CAP_GAP
                fy = lambda y: top - (low - y) * k * LARGE_CAP_FLAT
            else:
                fy = lambda y: LARGE_XHEIGHT - (XHEIGHT - y) * k
        elif mark in BELOW:
            cx = 0.0 if letter is None else bottom_x(shapes)
            fy = lambda y: LARGE_BASELINE + (y - BASELINE) * k
        else:
            continue
        if letter is None:
            cx = LARGE_SPACING_X
        drawn = moved(marks[mark], lambda x, y: (cx + (x - 0.5) * k, fy(y)))
        if mark_pen is not None:
            drawn = _with_pen(drawn, mark_pen)
        out[ch] = (shapes + drawn, letter or "`")
    return out


LARGE_SPACING_X = 0.235  # the middle of the grave accent's advance, 4.7 / 10 em

# The 38 Latin-1 characters that are not a letter and a mark: U+00A1..U+00FF
# less those large_latin1 composes and U+00A0. Each is drawn as strokes in
# font/ui-large-latin1-signs.txt (set uilargel1s; uilargexx is all of Latin-1).
LATIN1_SIGNS = "¡¢£¤¥¦§©ª«¬\u00ad®°±²³µ¶·¹º»¼½¾¿ÆÐ×ØÞßæð÷øþ"


def large_signs():
    """{char: shapes} of font/ui-large-latin1-signs.txt, which must hold exactly LATIN1_SIGNS."""
    g = strokes.parse(UI_LARGE_SIGNS)
    if sorted(g) != sorted(LATIN1_SIGNS):
        raise ValueError("ui-large-latin1-signs.txt must hold exactly the 38 Latin-1 signs")
    return g


# Powerline and progress. One foreground layer each. Straight edges sit on
# 1/16 of the cell, one pixel when the cell is 16 wide. R is that stroke
# radius. Separators and the progress bar run PAD past an edge they join.

R = 0.0625


def _chain(pts, r=R):
    return [("seg", pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r)
            for i in range(len(pts) - 1)]


def _dot(x, y, r):
    return ("seg", x, y, x, y, r)


def _arc_pts(cx, cy, rx, ry, a0, a1, n):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def _mirror(pts):
    return [(1 - x, y) for x, y in pts]


def _lower_left():
    """Fill below the backslash through the cell corners: full left, full bottom."""
    return [(-PAD / 2, -PAD), (-PAD, -PAD), (-PAD, 2 + PAD), (1 + PAD / 2, 2 + PAD)]


def _upper_left():
    """Fill above the forward slash: full left, full top."""
    return [(-PAD, -PAD), (1 + PAD / 2, -PAD), (-PAD / 2, 2 + PAD), (-PAD, 2 + PAD)]


def _hard(points_right):
    """Triangle, base on one side and tip at the other side's centre."""
    if points_right:
        return [(-PAD, -PAD), (-PAD, 2 + PAD), (1, 1)]
    return [(1 + PAD, -PAD), (1 + PAD, 2 + PAD), (0, 1)]


def _half_disk(bulge_right):
    """Half disk. The flat side is the join, so it runs past the cell."""
    if bulge_right:
        arc = _arc_pts(0, 1, 1, 1, -90, 90, 32)
        return [("poly", arc), rect(-PAD, -PAD, 0.02, 2 + PAD)]
    arc = _arc_pts(1, 1, 1, 1, 90, 270, 32)
    return [("poly", arc), rect(0.98, -PAD, 1 + PAD, 2 + PAD)]


def _half_arc(bulge_right):
    """The outline of that half disk: the arc only, past the top and bottom."""
    if bulge_right:
        pts = _arc_pts(0, 1, 1, 1, -100, 100, 28)
    else:
        pts = _arc_pts(1, 1, 1, 1, 80, 280, 28)
    return _chain(pts)


def _chevron(points_right):
    if points_right:
        return _chain([(0, 0), (1, 1), (0, 2)])
    return _chain([(1, 0), (0, 1), (1, 2)])


def _slash(backslash):
    """A thin slant through two opposite corners, running on past both."""
    if backslash:
        return _chain([(-PAD, -2 * PAD), (1 + PAD, 2 + 2 * PAD)])
    return _chain([(1 + PAD, -2 * PAD), (-PAD, 2 + 2 * PAD)])


def _inverse(points_right):
    """The cell minus the hard divider, so the notch is that triangle."""
    return [rect(-PAD, -PAD, 1 + PAD, 2 + PAD), ("cut", ("poly", _hard(points_right)))]


def _branch():
    return [_dot(0.3125, 1.375, 0.12), _dot(0.3125, 0.625, 0.12), _dot(0.75, 0.625, 0.12),
            *_chain([(0.3125, 1.30), (0.3125, 0.72)]),
            *_chain([(0.3125, 1.02), (0.70, 0.70)])]


def _line_number():
    return (_chain([(0.25, 0.75), (0.78, 0.75)]) + _chain([(0.25, 1.0), (0.78, 1.0)])
            + _chain([(0.25, 1.25), (0.78, 1.25)]))


def _lock():
    arc = _arc_pts(0.5, 0.9375, 0.1875, 0.25, 180, 360, 16)
    return [rect(0.25, 0.9375, 0.75, 1.5), *_chain(arc), _dot(0.5, 1.1875, 0.07)]


def _columns():
    return (_chain([(0.3125, 0.875), (0.3125, 1.375)]) + _chain([(0.5, 0.5625), (0.5, 1.5)])
            + _chain([(0.6875, 0.875), (0.6875, 1.375)]))


def powerline(cp):
    """Shapes for one powerline code point. Separators run past the join."""
    if cp == 0xE0A0:
        return _branch()
    if cp == 0xE0A1:
        return _line_number()
    if cp == 0xE0A2:
        return _lock()
    if cp == 0xE0A3:
        return _columns()
    if cp == 0xE0B0:
        return [("poly", _hard(True))]
    if cp == 0xE0B1:
        return _chevron(True)
    if cp == 0xE0B2:
        return [("poly", _hard(False))]
    if cp == 0xE0B3:
        return _chevron(False)
    if cp == 0xE0B4:
        return _half_disk(True)
    if cp == 0xE0B5:
        return _half_arc(True)
    if cp == 0xE0B6:
        return _half_disk(False)
    if cp == 0xE0B7:
        return _half_arc(False)
    if cp == 0xE0B8:
        return [("poly", _lower_left())]
    if cp == 0xE0B9:
        return _slash(True)
    if cp == 0xE0BA:
        return [("poly", _mirror(_lower_left()))]
    if cp == 0xE0BB:
        return _slash(False)
    if cp == 0xE0BC:
        return [("poly", _upper_left())]
    if cp == 0xE0BD:          # same stroke as U+E0BB; the extra slot is redundant
        return _slash(False)
    if cp == 0xE0BE:
        return [("poly", _mirror(_upper_left()))]
    if cp == 0xE0BF:          # same stroke as U+E0B9
        return _slash(True)
    if cp == 0xE0D6:          # cell minus the left-pointing divider
        return _inverse(False)
    if cp == 0xE0D7:          # cell minus the right-pointing divider
        return _inverse(True)
    raise ValueError(f"U+{cp:04X} is not a powerline glyph")


# Progress bar. The track is centred, 0.5 tall. A full piece is solid; an
# empty piece is the same outline, open on the side that joins the next piece.
# Caps are round. The outer edge of an empty stroke is the edge of the solid.

BAR_TOP, BAR_BOT = 0.75, 1.25
BAR_R = 0.25
CAP_X = 0.375                 # centre of a cap whose outer tip is 0.125 in from the cell


def _bar_body(x0, x1):
    return rect(x0, BAR_TOP, x1, BAR_BOT)


def _rounded_end(right):
    """One polygon: round cap plus the bar, so the join has no internal edge."""
    cx = 1 - CAP_X if right else CAP_X
    if right:
        arc = _arc_pts(cx, 1, BAR_R, BAR_R, -90, 90, 24)
        return ("poly", arc + [(-PAD, BAR_BOT), (-PAD, BAR_TOP)])
    arc = _arc_pts(cx, 1, BAR_R, BAR_R, 90, 270, 24)
    return ("poly", arc + [(1 + PAD, BAR_TOP), (1 + PAD, BAR_BOT)])


def _cap_outline(right):
    """Stroke whose outer radius is BAR_R, then the open rails to the join."""
    cx = 1 - CAP_X if right else CAP_X
    a0, a1 = (-90, 90) if right else (90, 270)
    mid = BAR_R - R
    arc = _chain(_arc_pts(cx, 1, mid, mid, a0, a1, 18))
    y0, y1 = BAR_TOP + R, BAR_BOT - R
    if right:
        rails = _chain([(-PAD, y0), (cx, y0)]) + _chain([(-PAD, y1), (cx, y1)])
    else:
        rails = _chain([(cx, y0), (1 + PAD, y0)]) + _chain([(cx, y1), (1 + PAD, y1)])
    return arc + rails


def _spinner(k):
    a0 = -90 + 60 * k
    return _chain(_arc_pts(0.5, 1, 0.3125, 0.3125, a0, a0 + 120, 16))


def progress(cp):
    """U+EE00..U+EE02 empty end, middle, end; U+EE03..U+EE05 the full ones; then six spinner frames."""
    i = cp - 0xEE00
    y0, y1 = BAR_TOP + R, BAR_BOT - R
    if i == 0:
        return _cap_outline(False)
    if i == 1:
        return _chain([(-PAD, y0), (1 + PAD, y0)]) + _chain([(-PAD, y1), (1 + PAD, y1)])
    if i == 2:
        return _cap_outline(True)
    if i == 3:
        return [_rounded_end(False)]
    if i == 4:
        return [_bar_body(-PAD, 1 + PAD)]
    if i == 5:
        return [_rounded_end(True)]
    if 6 <= i <= 11:
        return _spinner(i - 6)
    raise ValueError(f"U+{cp:04X} is not a progress glyph")


def ruled_codepoints():
    """Powerline, then progress, in code point order."""
    return ([*range(0xE0A0, 0xE0A4), *range(0xE0B0, 0xE0C0), 0xE0D6, 0xE0D7]
            + [*range(0xEE00, 0xEE0C)])


def ruled(cp):
    if 0xEE00 <= cp <= 0xEE0B:
        return progress(cp)
    return powerline(cp)


def colour_icons(pal=None):
    """Drawings in font/icons.txt, then the ruled glyphs as one fg layer each."""
    icons = strokes.parse_layers(pal=pal)
    for cp in ruled_codepoints():
        ch = chr(cp)
        if ch in icons:
            raise ValueError(f"U+{cp:04X} is both drawn and made by rule")
        icons[ch] = [("fg", ruled(cp))]
    return icons


# The term-* bundles: a tier of all a bundle's characters, and its training
# sets, each a class of font/term-TIER-partition.json.
TERM_TIERS = {"tmath": ("tmath12", "tmath10", "tmath8"), "tsym": ("tsym12", "tsym10", "tsym8"),
              "tding": ("tding12", "tding10", "tding8")}
TERM_LETTERS = {"tsym"}     # tiers that also start from the letters of font/letters.txt
TERM_SETS = {name: tier for tier, parts in TERM_TIERS.items() for name in (tier,) + parts}


def term_partition(tier):
    """{set: [[code point, ...] for each group net]} from font/term-TIER-partition.json."""
    import json
    with open(os.path.join(strokes.ROOT, "font", f"term-{tier[1:]}-partition.json")) as fh:
        doc = json.load(fh)
    return {name: [[int(c[2:], 16) for c in group] for group in body["groups"]]
            for name, body in doc["sets"].items()}


def term_tier(name):
    """[(char, shapes)]: a term tier in code point order, or one of its
    training sets in the order of its groups."""
    import term_glyphs
    tier = TERM_SETS[name]
    made = getattr(term_glyphs, tier[1:])()
    parts = term_partition(tier)
    if set(parts) != set(TERM_TIERS[tier]):
        raise ValueError(f"{tier}: the partition's sets are not {TERM_TIERS[tier]}")
    listed = [c for groups in parts.values() for group in groups for c in group]
    if sorted(listed) != sorted(map(ord, made)):
        raise ValueError(f"{tier}: the partition and the drawings differ")
    if name == tier:
        return [(c, made[c]) for c in sorted(made)]
    return [(chr(c), made[chr(c)]) for group in parts[name] for c in group]


SETS = {
    "ascii": ["ascii"],
    "draw": ["box", "block", "shade", "braille"],
    "symbol": ["symbol"],
    "accent": ["accent"],
    "full": ["ascii", "box", "block", "shade", "braille", "symbol", "accent"],
    "pixel": ["block", "mosaic"],
    "pixelbraille": ["block", "mosaic", "braille"],
    "boxshade": ["box", "shade"],
    "braille": ["braille"],
    "tsymbol": ["tsymbol"],
    "tgreek": ["tgreek"],
    "tcyrillic": ["tcyrillic"],
    "tletter": ["tgreek", "tcyrillic"],
    "terminal": ["tsymbol", "tgreek", "tcyrillic"],
    **{name: [name] for name in TERM_SETS},
    **{f"ui{em}": [f"ui{em}"] for em in UI_TOP},
    **{f"ui{em}i": [f"ui{em}i"] for em in UI_ITALIC},
    "uilarge": ["uilarge"],
    "uilargex": ["uilarge", "uilargelatin1"],
    "uilargel1": ["uilargelatin1"],
    "uilargel1s": ["uilargesigns"],
    "uilargexx": ["uilarge", "uilargelatin1", "uilargesigns"],
    "uilargems": ["uilargems"],
    **{f"ui{em}ms": [f"ui{em}ms"] for em in UI_METRIC},
    **{f"ui{em}msi": [f"ui{em}msi"] for em in UI_METRIC_ITALIC},
    **{f"ui{em}msb": [f"ui{em}msb"] for em in UI_METRIC_BOLD},
    **{f"ui{em}msbi": [f"ui{em}msbi"] for em in UI_METRIC_BOLD_ITALIC},
    **{f"ui{em}msg": [f"ui{em}msg"] for em in UI_METRIC_GREY},
    **{f"ui{em}msgi": [f"ui{em}msgi"] for em in UI_METRIC_GREY},
    **{f"ui{em}l1": [f"ui{em}l1"] for em in UI_LATIN1},
    **{f"ui{em}l1i": [f"ui{em}l1i"] for em in UI_LATIN1_ITALIC},
}
SETS.update({name: [name] for name in term_latin_sets()})
SETS["termlatin"] = list(term_latin_sets())  # every set of font/term-latin.txt
import term_blocks  # noqa: E402  (the systematic blocks of font/term-blocks.txt, made by train/term_blocks.py)
SETS.update({name: [name] for name in term_blocks.sets()})
SETS["tblk"] = list(term_blocks.sets())  # every set of font/term-blocks.txt
SETS.update({name: [name] for name in term_letters_sets()})
SETS["termletters"] = list(term_letters_sets())  # every set of font/term-letters.txt
SETS.update({name: [name] for name in term_scripts.sets()})  # the sets of font/term-scripts.txt
SETS.update(term_scripts.bundles())  # termmathalpha, termsyllabics, termscripts: each bundle's sets together
import term_rest  # noqa: E402
SETS.update({name: [name] for name in term_rest.sets()})  # the sets of font/term-rest.txt and each one's groups
SETS["termrest"] = list(term_rest.primary())
import term_marks  # noqa: E402
SETS.update({name: [name] for name in term_marks.sets()})  # the sets of font/term-marks.txt and each one's groups
SETS["termmarks"] = list(term_marks.primary())
import kilix_chrome  # noqa: E402
SETS.update({name: [name] for name in kilix_chrome.sets()})  # the sets of font/kilix-chrome.txt and each one's groups
SETS["kilixchrome"] = list(kilix_chrome.primary())
import kilix_chrome2  # noqa: E402
SETS.update({name: [name] for name in kilix_chrome2.sets()})  # the sets of font/kilix-chrome-2.txt and each one's groups
SETS["kilixchrome2"] = list(kilix_chrome2.primary())
import wide  # noqa: E402
SETS.update({name: [name] for name in wide.sets()})  # the sets of the neuronte-wide bundles and each one's groups
SETS.update({wide.TEACHER[b]: names for b, names in wide.bundles().items()})


def tier(name):
    """[(char, shapes)] for one tier, in code point order."""
    if name == "ascii":
        g = strokes.parse(strokes.STROKES)
        if sorted(g) != [chr(c) for c in range(32, 127)]:
            raise ValueError("strokes.txt must hold exactly U+0020..U+007E")
        return [(c, g[c]) for c in sorted(g)]
    if name == "box":
        return [(chr(c), box(chr(c))) for c in range(0x2500, 0x2580)]
    if name == "block":
        return [(chr(c), block(chr(c))) for c in range(0x2580, 0x25A0) if c not in SHADES]
    if name == "shade":
        return [(chr(c), shade(chr(c))) for c in SHADES]
    if name == "braille":
        return [(chr(c), braille(c - 0x2800)) for c in range(0x2800, 0x2900)]
    if name == "mosaic":
        return [(chr(c), lattice(*m)) for c, m in sorted(mosaics().items())]
    if name == "symbol":
        sym = {c: g for c, g in strokes.parse(strokes.SYMBOLS).items() if ord(c) not in TERMINAL}
        made = asterisks()
        if set(sym) & set(made):
            raise ValueError("symbols.txt draws an asterisk glyphs.py makes")
        sym.update(made)
        return [(c, sym[c]) for c in sorted(sym)]
    if name == "accent":
        acc = accents()
        return [(c, acc[c]) for c in sorted(acc)]
    if name in ("tsymbol", "tgreek", "tcyrillic"):
        made = terminal_symbols() if name == "tsymbol" else terminal_letters()
        want = {"tsymbol": TERMINAL_SYMBOLS, "tgreek": TERMINAL_GREEK, "tcyrillic": TERMINAL_CYRILLIC}[name]
        made = {c: g for c, g in made.items() if ord(c) in want}
        if sorted(map(ord, made)) != list(want):
            missing = sorted(set(want) - set(map(ord, made)))
            raise ValueError(f"{name}: the drawings and the list differ; missing "
                             + " ".join(f"U+{c:04X}" for c in missing))
        return [(c, made[c]) for c in sorted(made)]
    if name in TERM_SETS:
        return term_tier(name)
    if name.startswith("tl") and name in term_latin_sets():
        made = term_latin()
        return [(chr(c), made[chr(c)]) for c in term_latin_sets()[name]]
    if name.startswith("tblk") and name in term_blocks.sets():
        made = term_blocks.drawings()
        return [(chr(c), made[chr(c)]) for c in term_blocks.sets()[name]]
    if name in term_letters_sets():
        import term_letters
        made = term_letters.letters()
        return [(chr(c), made[chr(c)]) for c in term_letters_sets()[name]]
    if name.startswith(term_scripts.PREFIX) and name in term_scripts.sets():
        return term_scripts.tier(name)
    if name.startswith(term_rest.PREFIX) and name in term_rest.sets():
        made = term_rest.made()
        return [(chr(c), made[chr(c)]) for c in term_rest.sets()[name]]
    if name.startswith(term_marks.PREFIX) and name in term_marks.sets():
        made = term_marks.made()
        return [(chr(c), made[chr(c)]) for c in term_marks.sets()[name]]
    if name.startswith(kilix_chrome.PREFIX) and name in kilix_chrome.sets():
        made = kilix_chrome.made()
        return [(chr(c), made[chr(c)]) for c in kilix_chrome.sets()[name]]
    if name.startswith(kilix_chrome2.PREFIX) and name in kilix_chrome2.sets():
        made = kilix_chrome2.made()
        return [(chr(c), made[chr(c)]) for c in kilix_chrome2.sets()[name]]
    if name == "uilargems":
        import metric_sans
        return metric_sans.tier()
    if re.fullmatch(r"ui\d+msgi?", name) and name in PENS:
        import metric_sans_grey
        return metric_sans_grey.tier(int(name[2:].removesuffix("i").removesuffix("msg")), name.endswith("i"))
    if re.fullmatch(r"ui\d+msb?i?", name) and name in PENS:
        italic = name.endswith("i")
        bold = name.removesuffix("i").endswith("msb")
        em = int(name[2:].removesuffix("i").removesuffix("msb").removesuffix("ms"))
        files = ((UI_METRIC_BOLD_ITALIC if italic else UI_METRIC_BOLD) if bold
                 else (UI_METRIC_ITALIC if italic else UI_METRIC))
        g = pixel_face(em, files[em])
        want = [chr(c) for c in range(32, 127)] + ["\u2026"] + [chr(c) for c in range(0xA0, 0x100)]
        if sorted(g) != sorted(want):
            raise ValueError(f"metric-sans-{em}{'-italic' if italic else ''}.txt must hold ASCII, U+2026 and U+00A0..U+00FF")
        return [(c, traced(g[c][1], em)) for c in sorted(want, key=ord)]
    if name == "uilargesigns":
        return [(c, g) for c, g in sorted(large_signs().items())]
    if name.startswith(wide.PREFIX) and name in wide.sets():
        return wide.tier(name)
    if name == "uilargelatin1":
        g = large_latin1()
        return [(c, g[c][0]) for c in sorted(g)]
    if name == "uilarge":
        g = strokes.parse(UI_LARGE)
        if sorted(g) != [chr(c) for c in range(32, 127)] + ["\u2026"]:
            raise ValueError("ui-large.txt must hold exactly U+0020..U+007E and U+2026")
        return [(c, g[c]) for c in sorted(g)]
    if re.fullmatch(r"ui\d+l1i?", name) and name in PENS:
        italic = name.endswith("i")
        em = int(name[2:].removesuffix("i").removesuffix("l1"))
        g = pixel_face(em, (UI_LATIN1_ITALIC if italic else UI_LATIN1)[em])
        want = [chr(c) for c in range(32, 127)] + ["\u2026"] + [chr(c) for c in range(0xA0, 0x100)]
        if sorted(g) != sorted(want):
            raise ValueError(f"ui-{em}-latin1{'-italic' if italic else ''}.txt must hold ASCII, U+2026 and U+00A0..U+00FF")
        return [(chr(c), traced(g[chr(c)][1], em)) for c in range(0xA0, 0x100)]
    if name in PENS:
        body = name[2:]
        italic = body.endswith("i")
        em = int(body[:-1] if italic else body)
        g = pixel_face(em, UI_ITALIC[em] if italic else None)
        which = f"ui-{em}-italic.txt" if italic else f"ui-{em}.txt"
        if sorted(g) != [chr(c) for c in range(32, 127)] + ["\u2026"]:
            raise ValueError(f"{which} must hold exactly U+0020..U+007E and U+2026")
        return [(c, traced(g[c][1], em)) for c in sorted(g)]
    raise ValueError(f"no tier {name!r}")


def charset(name):
    """[(char, tier, shapes)] for the set, in a fixed order."""
    if name not in SETS:
        raise ValueError(f"no set {name!r}; sets are {', '.join(SETS)}")
    out = [(c, t, g) for t in SETS[name] for c, g in tier(t)]
    seen = [c for c, _, _ in out]
    if len(set(seen)) != len(seen):
        raise ValueError("a character is in two tiers")
    return out


def _seg_sd(s, P, pen):
    x0, y0, x1, y1, r = s[1:]
    a = np.array([x0, y0])
    ab = np.array([x1 - x0, y1 - y0])
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return (pen if r is None else r) - np.hypot(*(P - a - t[:, None] * ab).T)


def _poly_sd(pts, P):
    A = np.asarray(pts, np.float64)
    B = np.roll(A, -1, 0)
    e = B - A
    w = P[:, None, :] - A[None]
    t = np.clip((w * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
    d = np.hypot(*(w - t[..., None] * e).transpose(2, 0, 1)).min(1)
    px, py = P[:, :1], P[:, 1:]
    ay, by = A[None, :, 1], B[None, :, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        xcross = A[None, :, 0] + (py - ay) * (B[None, :, 0] - A[None, :, 0]) / (by - ay)
    inside = (((ay > py) != (by > py)) & (px < xcross)).sum(1) % 2 == 1
    return np.where(inside, d, -d)


def _shape_sd(s, P, pen):
    return _seg_sd(s, P, pen) if s[0] == "seg" else _poly_sd(s[1], P)


def signed_distance(shapes, P, pen):
    """Signed distance to the ink edge at points P (M, 2), positive inside."""
    out = np.full(len(P), FAR)
    for s in shapes:
        if s[0] == "cut":
            out = np.minimum(out, -_shape_sd(s[1], P, pen))
        else:
            out = np.maximum(out, _shape_sd(s, P, pen))
    return out


def nodes(n):
    ys, xs = np.mgrid[0:2 * n + 1, 0:n + 1] / n
    return np.stack([xs.ravel(), ys.ravel()], 1)


def field(shapes, n, pen, tau):
    """The clamped field at the nodes, shape (2n + 1, n + 1)."""
    sd = signed_distance(shapes, nodes(n), pen)
    return np.clip(sd / tau, -1, 1).reshape(2 * n + 1, n + 1)


def layer_seams(layers, n=160, delta=0.02, pen=0.075, allow=4):
    """Where two adjacent layers of a colour glyph meet edge to edge.

    For each pair (lower, upper), neither clear: a point just inside the
    upper layer's edge, mirrored to delta outside it, finds the lower layer
    ink there. If the lower layer is not also ink at the point inside, it
    stops at the upper edge instead of running under it, and the
    anti-aliased edges would leave a seam. Where a free edge of the lower
    layer meets the upper one's edge, a point or two at the corner count on
    this grid, so up to `allow` points are not a seam. Returns
    [(lower, upper, points)] for the pairs with more."""
    P = nodes(n)
    sds = [signed_distance(shapes, P, pen).reshape(2 * n + 1, n + 1) for _, shapes in layers]
    out = []
    for lo in range(len(layers) - 1):
        up = lo + 1
        if "clear" in (layers[lo][0], layers[up][0]):
            continue
        su, sl = sds[up], sds[lo]
        gy, gx = np.gradient(su, 1 / n)
        norm = np.maximum(np.hypot(gx, gy), 1e-9)
        band = (su > 0) & (su < delta)
        yy, xx = np.nonzero(band)
        step = (su[yy, xx] + delta) * n
        xo = np.clip(np.rint(xx - step * gx[yy, xx] / norm[yy, xx]).astype(int), 0, n)
        yo = np.clip(np.rint(yy - step * gy[yy, xx] / norm[yy, xx]).astype(int), 0, 2 * n)
        bad = int(((sl[yo, xo] > 0) & (sl[yy, xx] <= 0)).sum())
        if bad > allow:
            out.append((lo, up, bad))
    return out


def sources(name):
    """The files the set is made from, for the weights' record."""
    tiers = SETS[name]
    files = ["font/strokes.txt"] if {"ascii", "accent", "tsymbol", "tgreek", "tcyrillic"} & set(tiers) else []
    if "symbol" in tiers or "tsymbol" in tiers:
        files.append("font/symbols.txt")
    if {"accent", "tgreek", "tcyrillic"} & set(tiers):
        files += ["font/letters.txt", "font/marks.txt"]
    if any(t in term_latin_sets() for t in tiers):
        files += [f for f in ("font/strokes.txt", "font/letters.txt", "font/marks.txt", "font/term-latin.txt")
                  if f not in files]
    if any(t.startswith("tblk") for t in tiers):
        files += [f for f in ("font/strokes.txt", "font/term-blocks.txt", "train/term_blocks.py") if f not in files]
    if any(t in term_letters_sets() for t in tiers):
        files += [f for f in ("font/strokes.txt", "font/symbols.txt", "font/letters.txt", "font/marks.txt",
                              "font/term-letters.txt", "train/term_letters.py") if f not in files]
    if any(t in term_scripts.sets() for t in tiers):
        files += [f for f in ("font/strokes.txt", "font/term-scripts.txt", "train/term_scripts.py") if f not in files]
    if "mosaic" in tiers:
        files.append("font/octants.txt")
    for t in tiers:
        if t in TERM_SETS:   # the trained strokes these families start from, their own, and the groups
            stem = TERM_SETS[t][1:]
            return (["font/strokes.txt", "font/symbols.txt"] +
                    (["font/letters.txt"] if TERM_SETS[t] in TERM_LETTERS else []) +
                    [f"font/term-{stem}.txt", f"font/term-{stem}-partition.json", "train/term_glyphs.py",
                     "train/strokes.py", "train/glyphs.py"])
    if any(t.startswith(term_rest.PREFIX) for t in tiers):
        files += ["font/term-rest.txt", "train/term_rest.py"]
    if any(t.startswith(term_marks.PREFIX) for t in tiers):
        files += ["font/term-marks.txt", "train/term_marks.py", "font/marks.txt", "font/strokes.txt",
                  "font/term-letters.txt", "train/term_letters.py", "font/term-rest.txt", "train/term_rest.py",
                  "train/wide_symbols.py", "train/wide_parts.py", "train/wide.py"]
    if any(t.startswith(kilix_chrome.PREFIX) for t in tiers):
        files += ["font/kilix-chrome.txt", "train/kilix_chrome.py", "train/term_rest.py"]
    if any(t.startswith(wide.PREFIX) for t in tiers):
        files += [f for f in wide.sources(tiers) if f not in files]
    if any(t.startswith(kilix_chrome2.PREFIX) for t in tiers):
        files += ["font/kilix-chrome-2.txt", "train/kilix_chrome2.py", "font/kilix-chrome.txt", "train/kilix_chrome.py",
                  "train/term_rest.py"]
    for em in UI:
        if f"ui{em}" in tiers:
            files.append(f"font/ui-{em}.txt")
        if f"ui{em}i" in tiers:
            files.append(f"font/ui-{em}-italic.txt")
    if "uilarge" in tiers:
        files.append("font/ui-large.txt")
    for em in UI_LATIN1:
        if f"ui{em}l1" in tiers:
            files.append(f"font/ui-{em}-latin1.txt")
        if f"ui{em}l1i" in tiers:
            files.append(f"font/ui-{em}-latin1-italic.txt")
    if "uilargesigns" in tiers:
        files.append("font/ui-large-latin1-signs.txt")
    return files + ["train/strokes.py", "train/glyphs.py"]


if __name__ == "__main__":
    full = charset("full")
    junctions = {}
    for ch, t, shapes in full:
        if t == "box":
            words = unicodedata.name(ch).split()[2:]
            if not ({"DASH", "ARC", "DIAGONAL"} & set(words)):
                key = tuple(sorted(arms_of(words).items()))
                if key in junctions:
                    raise SystemExit(f"U+{ord(ch):04X} and U+{ord(junctions[key]):04X} have the same arms")
                junctions[key] = ch
    # Each mosaic and quadrant is ink over its filled cells, including where
    # two filled cells meet (no seam), and empty over the rest. Points
    # within 0.03 of a border between a filled and an empty cell are left out.
    xs, ys = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 2, 81))
    P = np.stack([xs.ravel(), ys.ravel()], 1)
    quads = {c: (quadrant(unicodedata.name(chr(c))), 2) for c in range(0x2596, 0x25A0)}
    for cp, (bits, rows) in {**mosaics(), **quads}.items():
        h, e = 2 / rows, 0.03
        near = [{(c, r) for c in range(2) for r in range(rows)
                 if 0.5 * c - e <= x <= 0.5 * c + 0.5 + e and h * r - e <= y <= h * r + h + e}
                for x, y in P]
        want = np.array([1 if all(bits >> (2 * r + c) & 1 for c, r in n) else
                         -1 if not any(bits >> (2 * r + c) & 1 for c, r in n) else 0 for n in near])
        sd = signed_distance(lattice(bits, rows), P, 0.075)
        if ((want == 1) & (sd <= 0.02)).any() or ((want == -1) & (sd >= -0.02)).any():
            raise SystemExit(f"U+{cp:04X} does not fill exactly its cells")
    # Colour glyphs: every adjacent pair of layers overlaps where it meets.
    # Ruled powerline and progress glyphs are one fg layer on top of the drawings.
    icons = colour_icons()
    drawn = strokes.parse_layers()
    if len(icons) - len(drawn) != len(ruled_codepoints()):
        raise SystemExit("a ruled glyph collided with a drawing")
    for ch, layers in icons.items():
        for lo, up, bad in layer_seams(layers):
            raise SystemExit(f"U+{ord(ch):04X}: layer {lo + 1} stops at the edge of layer {up + 1} "
                             f"({bad} points) instead of running under it")
    pen = 0.0625

    def sd_at(shapes, x, y):
        return float(signed_distance(shapes, np.array([[x, y]]), pen)[0])

    def expect(cp, x, y, inside):
        got = sd_at(ruled(cp), x, y) > 0
        if got != inside:
            raise SystemExit(f"U+{cp:04X} at ({x}, {y}) is {'ink' if got else 'empty'}")

    # Right-pointing divider joins on the left and comes to a tip on the right.
    expect(0xE0B0, 0.02, 0.3, True)
    expect(0xE0B0, 0.02, 1.7, True)
    expect(0xE0B0, 0.85, 1.0, True)
    expect(0xE0B0, 0.92, 0.25, False)
    expect(0xE0B2, 0.98, 1.0, True)
    expect(0xE0B2, 0.15, 1.0, True)
    expect(0xE0B2, 0.08, 0.25, False)
    # Half disk: flat side joins, bulge reaches the far edge, corners stay empty.
    expect(0xE0B4, 0.08, 1.0, True)
    expect(0xE0B4, 0.92, 1.0, True)
    expect(0xE0B4, 0.92, 0.2, False)
    expect(0xE0B6, 0.08, 1.0, True)
    expect(0xE0B6, 0.08, 0.2, False)
    # Slants. Lower-left is full along the bottom; upper-left along the top.
    expect(0xE0B8, 0.1, 1.7, True)
    expect(0xE0B8, 0.85, 0.25, False)
    expect(0xE0BC, 0.1, 0.3, True)
    expect(0xE0BC, 0.85, 1.7, False)
    expect(0xE0BA, 0.9, 1.7, True)
    expect(0xE0BA, 0.15, 0.25, False)
    expect(0xE0BE, 0.9, 0.3, True)
    expect(0xE0BE, 0.15, 1.7, False)
    # An inverse is the cell minus its divider, away from the boundary.
    xs = np.linspace(0.1, 0.9, 17)
    ys = np.linspace(0.15, 1.85, 24)
    for cp, inv in ((0xE0B0, 0xE0D7), (0xE0B2, 0xE0D6)):
        bad = 0
        for x in xs:
            for y in ys:
                a, b = sd_at(ruled(cp), x, y), sd_at(ruled(inv), x, y)
                if abs(a) < 0.04 or abs(b) < 0.04:
                    continue
                bad += (a > 0) == (b > 0)
        if bad:
            raise SystemExit(f"U+{inv:04X} matches U+{cp:04X} at {bad} points")
    # Progress: full middle spans the cell, empty middle is the two rails.
    expect(0xEE04, 0.0, 1.0, True)
    expect(0xEE04, 1.0, 1.0, True)
    expect(0xEE04, 0.5, 0.5, False)
    expect(0xEE01, 0.5, 0.8125, True)
    expect(0xEE01, 0.5, 1.1875, True)
    expect(0xEE01, 0.5, 1.0, False)
    expect(0xEE03, 0.05, 1.0, False)
    expect(0xEE03, 0.25, 1.0, True)
    expect(0xEE03, 0.95, 1.0, True)
    expect(0xEE05, 0.75, 1.0, True)
    expect(0xEE05, 0.95, 1.0, False)
    for cp in ruled_codepoints():
        ink = int((signed_distance(ruled(cp), nodes(24), pen) > 0).sum())
        if ink < 8:
            raise SystemExit(f"U+{cp:04X} is nearly empty ({ink} nodes)")
        if colour_icons()[chr(cp)] != [("fg", ruled(cp))]:
            raise SystemExit(f"U+{cp:04X} is not one fg layer")
    counts = {}
    for _, t, _ in full:
        counts[t] = counts.get(t, 0) + 1
    print(len(full), "characters:", ", ".join(f"{k} {v}" for k, v in counts.items()),
          f"({len(junctions)} distinct box junctions)")
    print(len(mosaics()), "mosaics and", len(quads), "quadrants, each filling exactly its cells")
    print(len(icons), "colour glyphs, at most", max(len(v) for v in icons.values()), "layers, no seams between layers")
    for name in SETS:
        print(f"  {name}: {len(charset(name))}")
