"""Pixelkunst der C64-Fassung: Kacheln (Multicolor-Zeichen) und Sprites.

Kacheln: 4 x 8 Doppelpixel.  Farben:
  .  Hintergrund  ($D021, Himmelblau)      -> 00
  g  Schwarz      ($D022, Silhouetten)     -> 01
  b  Braun        ($D023, Ziegel)          -> 10
  y  Gelb         (Farb-RAM, Licht)        -> 11
In Vordergrund-Kacheln ist "." durchsichtig: der Generator setzt sie auf den
jeweiligen Hintergrund (Himmel oder Haus) und legt für jede Kombination ein
eigenes Zeichen an.

Sprites: 12 x 21 Doppelpixel, Multicolor.
  .  durchsichtig   k  Schwarz ($D025)   w  Weiß ($D026)   c  Eigenfarbe
Alle Figuren schauen nach rechts; die Spiegelbilder rechnet der Generator aus.
"""

# ------------------------------------------------------------------ Hintergrund
SKY = ["...."] * 8


def facade(lit):
    """Hausfassade mit vier Fenstern; lit = vier Bits (oben links, oben rechts, unten links, unten rechts)."""
    w = ["y" if lit & (1 << i) else ("b" if lit & (16 << i) else "g") for i in range(4)]
    return [
        "gggg",
        "gggg",
        "g" + w[0] + "g" + w[1],
        "g" + w[0] + "g" + w[1],
        "gggg",
        "gggg",
        "g" + w[2] + "g" + w[3],
        "g" + w[2] + "g" + w[3],
    ]


ROOF_HALF = ["....", "....", "....", "....", "gggg", "gggg", "gbgb", "gbgb"]
ROOF_FLAT = ["gggg", "gggg", "gbgy", "gbgy", "gggg", "gggg", "gbgb", "gbgb"]
GABLE_L = ["...g", "...g", "..gg", "..gg", ".ggg", ".ggg", "gggg", "gggg"]
GABLE_R = ["g...", "g...", "gg..", "gg..", "ggg.", "ggg.", "gggg", "gggg"]
ANTENNA = ["....", ".y..", ".g..", ".g..", ".g..", ".g..", "ggg.", "ggg."]

# ------------------------------------------------------------------ Ziegel


def bricks(top=False, left=False, right=False, rows_offset=0):
    out = []
    for r in range(8):
        rr = (r + rows_offset) % 8
        if rr in (3, 7):
            row = list("gggg")
        else:
            row = list("bbbb")
            row[3 if rr < 3 else 1] = "g"
        if top and r == 0:
            row = list("yyyy")
        if top and r == 1:
            row = list("bbbb")
        if left:
            row[0] = "g"
        if right:
            row[3] = "g"
        out.append("".join(row))
    return out


GROUND_TOP = bricks(top=True)
GROUND_TOP_L = bricks(top=True, left=True)
GROUND_TOP_R = bricks(top=True, right=True)
GROUND = bricks()
GROUND_L = bricks(left=True)
GROUND_R = bricks(right=True)

# Schwebende Plattform (eine Zeichenzeile, Ecken durchsichtig)
FLOAT_L = [".yyy", "gbbb", "gbbg", "gggg", "gbgb", "gbgb", "gggg", ".ggg"]
FLOAT_M = ["yyyy", "bbbg", "bbbg", "gggg", "bgbb", "bgbb", "gggg", "gggg"]
FLOAT_R = ["yyy.", "bbbg", "bbbg", "gggg", "bgbg", "bgbg", "gggg", "ggg."]

# ------------------------------------------------------------------ Vordergrund
SPIKE = ["....", "....", ".y..", ".y..", ".g..", "ggg.", "ggg.", "gggg"]

COIN_FRAMES = [
    ["....", ".yy.", "yyyb", "yyyb", "yyyb", "yyyb", ".yb.", "...."],
    ["....", ".y..", ".yb.", ".yb.", ".yb.", ".yb.", ".y..", "...."],
    ["....", ".y..", ".y..", ".b..", ".y..", ".b..", ".y..", "...."],
    ["....", "..y.", ".yb.", ".yb.", ".yb.", ".yb.", "..b.", "...."],
]

LAMP_HEAD = ["....", ".gg.", "gyyg", "yyyy", "yyyy", "gyyg", ".gg.", ".gg."]
LAMP_POLE = [".gg."] * 8
LAMP_FOOT = [".gg.", ".gg.", ".gg.", ".gg.", ".gg.", "gggg", "gggg", "gggg"]

BENCH = [  # drei Zeichen breit
    "............",
    "............",
    "gggggggggggg",
    "............",
    "gggggggggggg",
    "bbbbbbbbbbbb",
    ".g........g.",
    ".g........g.",
]

DIGITS = {  # 3 x 5
    "0": ["ggg", "g.g", "g.g", "g.g", "ggg"],
    "1": [".g.", "gg.", ".g.", ".g.", "ggg"],
    "2": ["ggg", "..g", "ggg", "g..", "ggg"],
    "3": ["ggg", "..g", ".gg", "..g", "ggg"],
}


def sign(text):
    """Zonenschild: Tafel (eine Zeile) plus Pfahl darunter. Liefert (tafel_links, tafel_rechts, pfahl)."""
    a, b = DIGITS[text[0]], DIGITS[text[1]]
    left, right = ["gggg"], ["gggg"]
    for r in range(5):
        left.append("g" + a[r].replace(".", "y"))
        right.append(b[r].replace(".", "y") + "g")
    left += ["gyyy", "gggg"]
    right += ["yyyg", "gggg"]
    return left, right, ["...g"] * 8


NEST = [  # 12 x 16, drei Zeichen breit, zwei hoch: ein Ei fehlt
    "............",
    "............",
    "............",
    "............",
    "..yy....yy..",
    ".yyyy..yyyy.",
    ".yyyy..yyyy.",
    "yyyyb.yyyyb.",
    "yyyyb.yyyyb.",
    "byyb.b.yyb.b",
    "gbbgbbgbbgbb",
    "bgbbgbbgbbgb",
    ".bbgbbgbbgb.",
    "..gbbgbbgb..",
    "...gbbgbg...",
    "............",
]

# ------------------------------------------------------------------ Sprites
DINO_HEAD = [
    "..k.kk.k....",
    ".kkkkkkkk...",
    "kkkkkkkkkk..",
    "kkkkkcccccc.",
    "kkkkkcwwkcc.",
    "kkkkccwkkccc",
    "kkkkcccccccc",
    "kkkkcckwkwk.",
    ".kkkkcccccc.",
    "..kk.kccc...",
]
DINO_BODY = [
    "...kkkkk....",
    "..kkkwkkkcc.",
    ".ckkkkkkkcc.",
    "cckkkkkk....",
    "ccckkkkk....",
    ".cc.kkkk....",
]
DINO_LEGS = {
    "stand": ["...kk.kk....", "...kk.kk....", "..wwk.wwk...", "..wwww.wwww.", "............"],
    "run1": ["..kk...kk...", ".kk.....kk..", "wwk.....wwk.", "www......www", "............"],
    "run2": ["....kkkk....", "....kk.k....", "...wwkwwk...", "...wwwwww...", "............"],
    "jump": ["..kkk.kk....", ".wwk..kk....", ".www.wwk....", ".....www....", "............"],
    "pound": ["...kk.kk....", "...kk.kk....", "...kk.kk....", "..wwk.wwk...", "..ww...ww..."],
}


def dino(legs, arms_up=False):
    head = list(DINO_HEAD)
    body = list(DINO_BODY)
    if arms_up:
        body[1] = "..kkkwkkk.cc"
        body[2] = ".ckkkkkkk.cc"
    return head + body + DINO_LEGS[legs]


FOX_HEAD = [
    "......c..c..",
    ".....cc.cc..",
    ".....ccccc..",
    "....kkkkcc..",
    "....ccwkccc.",
    "....cccccccc",
    "....ccwwwwk.",
    ".....cwww...",
    "......ccc...",
]
BEAR_HEAD = [
    "....cc..cc..",
    "....cccccc..",
    "...cccccccc.",
    "...ccwkccwk.",
    "...ccccccccc",
    "...cccwwwkkk",
    "...cccwwwww.",
    "....cccwww..",
    ".....cccc...",
]
GIRAFFE_HEAD = [
    "......k..k..",
    "......c..c..",
    ".....kcccc..",
    "....kkcccccc",
    "....kkwkkwkc",
    "....kkcccccc",
    "....kkcccck.",
    "....kkwwccc.",
    ".....kwkwk..",
]
HIPPO_HEAD = [
    "....kkkk....",
    "...ckkkkkc..",
    "...cccccccc.",
    "...ccwkccccc",
    "...ccccccccc",
    "...ccccckcck",
    "...ccccccccc",
    "....ckkkkkc.",
    ".....ccccc..",
]
ENEMY_BODY = {
    "fox": ["....kkkkk...", "...kkkkkkc..", "..ckkkkkkc..", "c..kkkkkk...", "cc.kkkkkk...", "wcc.kkkk...."],
    "bear": ["...kkkkkkk..", "..ckkkkkkkc.", "..ckkkkkkkc.", "..ckkkkkkkc.", "...kkkkkkk..", "...kkkkkkk.."],
    "giraffe": ["...wkwkwk...", "..kkkkkkkc..", "..ckkkkkkc..", "..ckkkkkk...", "...kkkkkk...", "...kkkkkk..."],
    "hippo": ["...wwwwwww..", "..wwkkkwwwc.", "..cwkkkwwwc.", "..cwwwwwww..", "...wwwwwww..", "...wwwwwww.."],
}
ENEMY_LEGS = {
    "a": ["...kk.kk....", "...kk.kk....", "..kkk.kkk...", "..www.www...", "............", "............"],
    "b": ["..kk...kk...", ".kk.....kk..", ".kkk....kkk.", ".www....www.", "............", "............"],
    "sit": ["..kkkkkk....", ".kkkkkkkkk..", ".kkkkkkkwww.", "........ww..", "............", "............"],
}


def enemy(head, body, legs):
    rows = head + body + ENEMY_LEGS[legs]
    return rows[:21]


HEART = [
    "............", "............", "............", "............", "............",
    "..cc..cc....", ".cccccccc...", ".cccccccc...", "..cccccc....", "...cccc.....", "....cc......",
    "............", "............", "............", "............", "............",
    "............", "............", "............", "............", "............",
]

PLUSH = [  # Stofftier-Eisbär, rund
    "............", "............", "............", "............", "............",
    "............", "..k..k......", ".wwwwwww....", ".wwkwkwww...", ".wwwwkwww...",
    ".cwwwwwwc...", "..cwwwwc....", "...cc.cc....", "............", "............",
    "............", "............", "............", "............", "............", "............",
]

RAVEN_FLY1 = [
    "............", "............", "............", "............", "............",
    "kk.......kk.", "kkk..k..kkk.", ".kkkkkkkkk..", "..kkkkkkk...", "...kkkkwk...",
    "....kkkkkcc.", "....kkkk....", "....k..k....", "............", "............",
    "............", "............", "............", "............", "............", "............",
]
RAVEN_FLY2 = [
    "............", "............", "............", "............", "............",
    "............", ".....k......", "....kkkk....", "...kkkkkk...", "..kkkkkkwk..",
    ".kkkkkkkkcc.", "kkk.kkkk....", "kk..k..k....", "............", "............",
    "............", "............", "............", "............", "............", "............",
]
RAVEN_SIT = [
    "............", "............", "............", "............", "............",
    "............", "............", "............", "......ccc...", ".....ccccc..",
    ".....kkkwkk.", ".....kkkkkcc", "....kkkkk...", "...kkkkkk...", "..kkkkkkk...",
    ".kkk.kkkk...", ".....k..k...", "....kk.kk...", "............", "............", "............",
]
