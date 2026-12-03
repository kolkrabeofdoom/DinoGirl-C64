"""Figuren der C64-Fassung: zwei Ebenen je Figur.

Farbebene (Multicolor, 12 x 21 Doppelpixel):
  .  durchsichtig   g  Dunkelgrau ($D025)   w  Weiß ($D026)   c  Eigenfarbe
Konturebene (Hires, 24 x 21, schwarz, liegt darüber):
  automatisch ein Pixel Rand um die Silhouette, dazu Details von Hand (Zeile -> 24 Zeichen, "k" setzt).
Alle Figuren schauen nach rechts; die Spiegelbilder rechnet der Generator aus.
"""

E = "............"


def detail(rows):
    return {r: s.ljust(24, ".") for r, s in rows.items()}


# ------------------------------------------------------------------ Dino Girl
DINO_HEAD = [
    "....gg.g....",
    "..ggggggg...",
    ".ggggggggg..",
    ".gggggcccc..",
    "ggggcccccc..",
    "gggwwcwwc...",
    "gggwwcwwcc..",
    ".ggcccccccc.",
    ".ggcwwwwwc..",
    "..ggcccccc..",
    "...gccccc...",
]
DINO_HEAD_D = detail({
    1: "......k...k.k",
    2: "...k....k...k...",
    3: "....k.k...k",
    4: "..k...k.kkkk.kkkk",
    5: ".k...k..........k",
    6: "...k.k..k..k....k",
    7: ".k.....kkkkk.kkkk.....k",
    8: "..k.....k........k",
    9: "...k.....kkkkkkkk",
    10: "......k",
})
DINO_BODY = [
    "....ggggg...",
    "...ggwgggcc.",
    "..cggggggcc.",
    ".ccggggggg..",
    "cc..ggggg...",
    "c...ggggg...",
]
DINO_BODY_D = detail({
    11: "..........k",
    12: "..........k.......k",
    13: "..........k",
    14: "..........k",
})
DINO_BODY_UP = [
    "....gggggcc.",
    "...ggwgggcc.",
    "..cgggggg...",
    ".ccgggggg...",
    "cc..ggggg...",
    "c...ggggg...",
]
LEGS = {
    "stand": ["....gg.gg...", "....gg.gg...", "...wwg.wwg..", "...ggg.ggg.."],
    "run1": ["...ggg.gg...", "..gg....gg..", ".wwg....wwg.", ".ggg....ggg."],
    "run2": ["....gggg....", ".....ggg....", "....wwwg....", "....gggg...."],
    "jump": ["...ggggg....", "..gg..gg....", ".wwg.wwg....", ".gg..gg....."],
    "pound": ["....gg.gg...", "....gg.gg...", "....gg.gg...", "...wwg.wwg.."],
}
LEGS_D = {  # Schnürsenkel und Sohlen
    "stand": detail({19: ".......k.....k", 20: "......kkkkkk.kkkkkk"}),
    "run1": detail({19: "...k.............k", 20: "..kkkkkk........kkkkkk"}),
    "run2": detail({19: ".........k", 20: "........kkkkkkkk"}),
    "jump": detail({19: "...k.....k"}),
    "pound": detail({20: "......kkkkkk.kkkkkk"}),
}

# ------------------------------------------------------------------ Gegner
FOX_HEAD = [
    ".....c..c...",
    ".....cc.cc..",
    "....cccccc..",
    "....cccccc..",
    "....ccccccc.",
    "....cwwcccc.",
    "....ccccccc.",
    "....cwwww...",
    ".....wwww...",
    "......cc....",
    E,
]
FOX_HEAD_D = detail({
    2: ".........kkkk.kk",
    3: "........kkkkkkk.k",
    4: ".........kk..k",
    5: "............k.........k",
    6: "......................k",
    7: "..................k",
})
FOX_BODY = [
    ".....gggg...",
    "....gggggg..",
    "...cggggggc.",
    ".c.cgggggcc.",
    "ccc.ggggg...",
    "wcc.ggggg...",
]
BEAR_HEAD = [
    "...cc...cc..",
    "...ccccccc..",
    "..ccccccccc.",
    "..ccccccccc.",
    "..cwwccwwcc.",
    "..cccwwwcc..",
    "..cccwwwwc..",
    "...ccwwww...",
    "....ccccc...",
    E,
    E,
]
BEAR_HEAD_D = detail({
    0: "........k......k",
    3: "......kkk...kkk",
    4: "........k.......k",
    5: "..............kkkk",
    6: "................k",
    7: "............kkkk",
})
BEAR_BODY = [
    "...gggggg...",
    "..cggggggc..",
    ".ccggggggcc.",
    ".ccggggggcc.",
    "..cggggggc..",
    "...gggggg...",
]
GIRAFFE_HEAD = [
    ".....g..g...",
    ".....c..c...",
    "....gccccc..",
    "...ggccccc..",
    "...gwwcwwc..",
    "...gwwcwwc..",
    "...gcccccccc",
    "...gcccccccc",
    "...g.cccc...",
    "...gwcwcwc..",
    "...g.cwcw...",
]
GIRAFFE_HEAD_D = detail({
    2: "..........k.....k",
    4: "........kkkk.kkkk",
    5: ".......k..k.k..k.k",
    6: "........kkkk.kkkk.....k",
    7: "...........k....k.....k",
    8: "..............kkkk",
})
GIRAFFE_BODY = [
    "....ggggg...",
    "...ggggggg..",
    "...cgggggc..",
    "...cgggggc..",
    "....ggggg...",
    "....ggggg...",
]
HIPPO_HEAD = [
    "....gggg....",
    "...cggggc...",
    "...ccccccc..",
    "...cwwcccc..",
    "...ccccccccc",
    "...ccccccccc",
    "...ccccccccc",
    "....cwwwwc..",
    ".....cccc...",
    E,
    E,
]
HIPPO_HEAD_D = detail({
    0: "..........k.k",
    3: "..........k",
    5: "....................k.k",
    7: "..........k........k",
    8: "...........kkkkkkkk",
})
HIPPO_BODY = [
    "...wwggww...",
    "..cwwggwwc..",
    ".ccwwggwwcc.",
    "..cwwwwwwc..",
    "...wwwwww...",
    "...wwwwww...",
]
HIPPO_BODY_D = detail({13: ".........k....k", 14: ".........k....k", 15: "...........kk"})
ENEMY_LEGS = {
    "a": ["....gg.gg...", "....gg.gg...", "...wwg.wwg..", "...ggg.ggg.."],
    "b": ["...ggg.ggg..", "..gg....gg..", ".wwg....wwg.", ".ggg....ggg."],
}
SIT_BODY_LEGS = ["...ggggggg..", "...gggggggww", "........ggww", E]

# ------------------------------------------------------------------ Kleinkram
HEART = [E] * 5 + [
    "..cc..cc....", ".cccccccc...", ".cwcccccc...", "..cccccc....", "...cccc.....", "....cc......",
] + [E] * 10
PLUSH = [E] * 6 + [
    "..w..w......", ".wwwwwww....", ".wwwwwwww...", ".wwwwwww....",
    ".cwwwwwwc...", "..cwwwwc....", "...cw.wc....",
] + [E] * 8
PLUSH_D = detail({8: "......k...k", 9: "........k.kk"})
RAVEN_FLY1 = [E] * 5 + [
    "gg.......gg.", "ggg.....ggg.", ".ggggggggg..", "..gggggggw..", "...ggggggcc.",
    "....gggg....", "....g..g....",
] + [E] * 9
RAVEN_FLY2 = [E] * 6 + [
    ".....g......", "....gggg....", "...ggggggw..", "..gggggggcc.",
    ".ggg.ggg....", "gg..g..g....",
] + [E] * 9
RAVEN_SIT = [E] * 8 + [
    "......ccc...", ".....ccccc..", ".....gggwg..", ".....ggggcc.",
    "....ggggg...", "...gggggg...", "..ggggggg...", ".ggg.gggg...",
    ".....g..g...", "....gg.gg...",
] + [E] * 3
RAVEN_SIT_D = detail({10: "................k", 12: "..........k.k.k"})


def figure(head, body, legs):
    rows = list(head) + list(body) + list(legs)
    assert len(rows) == 21, len(rows)
    for r in rows:
        assert len(r) == 12, r
    return rows


def merge(*ds):
    out = {}
    for d in ds:
        for r, s in d.items():
            old = out.get(r, "." * 24)
            out[r] = "".join("k" if (a == "k" or b == "k") else "." for a, b in zip(old, s))
    return out


def hair(rows, last_row=10):
    """Schwarze Locken: Haarfelder (g im Kopf) fast ganz schwarz, mit grauen Glanzpunkten."""
    d = {}
    for y in range(last_row + 1):
        line = ["."] * 24
        for x in range(24):
            if rows[y][x // 2] == "g" and (x + 2 * y) % 5 != 0:
                line[x] = "k"
        d[y] = "".join(line)
    return d


def dino(legs):
    rows = figure(DINO_HEAD, DINO_BODY_UP if legs == "pound" else DINO_BODY, LEGS[legs])
    return rows, merge(hair(rows), DINO_HEAD_D, DINO_BODY_D, LEGS_D[legs])


def enemy(kind, legs):
    head, hd, body, bd = {
        "fox": (FOX_HEAD, FOX_HEAD_D, FOX_BODY, {}),
        "bear": (BEAR_HEAD, BEAR_HEAD_D, BEAR_BODY, {}),
        "giraffe": (GIRAFFE_HEAD, GIRAFFE_HEAD_D, GIRAFFE_BODY, {}),
        "hippo": (HIPPO_HEAD, HIPPO_HEAD_D, HIPPO_BODY, HIPPO_BODY_D),
    }[kind]
    if legs == "sit":
        rows = [E, E] + list(head) + list(body)[:4] + SIT_BODY_LEGS
        d = {r + 2: s for r, s in merge(hd, bd).items() if r + 2 < 21}
        return rows, d
    return figure(head, body, ENEMY_LEGS[legs]), merge(hd, bd)


def outline(rows, details):
    """Hires-Konturebene: Rand um die Silhouette plus Details."""
    W, H = 24, 21
    rows = list(rows) + [E] * (H - len(rows))
    solid = [[rows[y][x // 2] != "." for x in range(W)] for y in range(H)]
    out = [["." for _ in range(W)] for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if solid[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and solid[yy][xx]:
                    out[y][x] = "k"
                    break
    for y, s in details.items():
        for x, ch in enumerate(s[:W]):
            if ch == "k":
                out[y][x] = "k"
    return ["".join(r) for r in out]
