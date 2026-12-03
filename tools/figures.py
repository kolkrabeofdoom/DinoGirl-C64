"""Figuren der C64-Fassung im schlichten Stil: eine Körperfarbe, schwarze Kontur, weißer Bauch.

12 x 21 Doppelpixel, Multicolor:
  .  durchsichtig   k  Schwarz ($D025)   w  Weiß ($D026)   c  Eigenfarbe
Alle schauen nach rechts; die Spiegelbilder rechnet der Generator aus.
Laufbilder und Sitzen werden aus dem Grundbild abgeleitet (stride, sit).
"""

E = "............"

DINO = [
    E,
    "....k.k.....",
    "...kkkkk....",
    "..kkkkkkkk..",
    "..kkkkkkkkk.",
    ".kkkkcccccck",
    ".kkkccwwcwwk",
    ".kkkccwkcwkk",
    "..kkcccccccc",
    "..kkccckkkkk",
    "...kkcccccck",
    "....kkcwwk..",
    "...kcwwwwck.",
    "..kccwwwwcck",
    ".kccckwwwkk.",
    "kcckkcccck..",
    "kck.kccckk..",
    "....kk.kk...",
    "...kck.kck..",
    "...kww.kww..",
    "...kkk.kkk..",
]
DINO_LEGS = {
    "run1": ["...kk...kk..", "..kck...kck.", ".kww....kww.", ".kkk....kkk."],
    "run2": ["....kkkk....", "....kcck....", "....kwwk....", "....kkkk...."],
    "jump": ["..kkk.kkk...", ".kwwk.kwwk..", ".kkk..kkk...", E],
}
DINO_ARMS_UP = {12: "..kcwwwwck.k", 13: "..kcwwwwcckc", 14: ".kcckwwwkkk."}

FOX = [
    E,
    "....k...k...",
    "...kck.kck..",
    "...kcckkcck.",
    "..kccccccck.",
    "..kcwkcwkcck",
    "..kcccccccck",
    "..kccwwwwkk.",
    "...kcwwwwk..",
    "....kkcck...",
    "....kcwwck..",
    "...kccwwcck.",
    "k.kccwwwck..",
    "ckkkcwwwck..",
    "wcckkccck...",
    "kwcckccck...",
    ".kkk.kcck...",
    "....kk.kk...",
    "...kck.kck..",
    "...kkk.kkk..",
    E,
]
BEAR = [
    E,
    "..kk....kk..",
    ".kcck..kcck.",
    ".kcckkkkcck.",
    ".kccccccccck",
    "kcccccccccck",
    "kccwkccwkcck",
    "kcccccccccck",
    ".kccwwwwcck.",
    ".kccwkkwcck.",
    "..kccwwcck..",
    "..kkccccckk.",
    ".kcccwwwccck",
    "kcck.wwwkcck",
    "kcckwwwwkcck",
    ".kkkcwwwckk.",
    "...kcccccck.",
    "...kcck.kcck",
    "...kcck.kcck",
    "..kkkkk.kkkk",
    E,
]
GIRAFFE = [
    "....k..k....",
    "...kck.kck..",
    "....kc.ck...",
    "...kccccck..",
    "..kcckccccck",
    "..kcwwkwwcck",
    "..kcwkkwkcck",
    "..kccccccccc",
    "...kcckcckk.",
    "....kcccck..",
    ".....kcck...",
    ".....kkck...",
    "....kccckk..",
    "...kcckcccck",
    "..kcwwwwkcck",
    "..kcwwwwcck.",
    "...kkccccck.",
    "....kck.kck.",
    "....kck.kck.",
    "...kkkk.kkkk",
    E,
]
HIPPO = [
    E,
    "..kk..kk....",
    ".kcckkcck...",
    ".kcccccck...",
    "kccwkccckkk.",
    "kcccccccccck",
    "kcccccccckck",
    "kccccccccccc",
    ".kcccccckcck",
    ".kccckkkkcck",
    "..kkccccckk.",
    "...kcccccck.",
    "..kccwwwwcck",
    ".kcckwwwwkcc",
    ".kcckwwwwkck",
    "..kkcwwwwck.",
    "...kcccccck.",
    "...kcck.kcck",
    "...kcck.kcck",
    "..kkkkk.kkkk",
    E,
]

RAVEN_SIT = [
    E,
    ".......k....",
    ".....kkckk..",
    "....kccccck.",
    "....kkkkkkk.",
    "....kkkkwkk.",
    "....kkkkkkkw",
    "....kkkkkk..",
    "...kkkkkkk..",
    "..kkkkkkkk..",
    ".kkkkkkkk...",
    "kkkkkkkkk...",
    "kk.kkkkk....",
    ".....w.w....",
    "....ww.ww...",
] + [E] * 6
RAVEN_FLY1 = [
    E,
    ".........k..",
    "kk.....kcck.",
    "kkk...kkkkk.",
    ".kkk.kkkkwk.",
    "..kkkkkkkkkw",
    "...kkkkkkk..",
    "..kkkkkk....",
    ".kk..kk.....",
] + [E] * 12
RAVEN_FLY2 = [
    E,
    ".........k..",
    ".......kcck.",
    "......kkkkk.",
    "...kkkkkkwk.",
    "..kkkkkkkkkw",
    ".kkkkkkkkk..",
    "kkk.kkkk....",
    "kk...kk.....",
] + [E] * 12

HEART = [E] * 6 + [
    ".kk.kk......",
    "kcckcck.....",
    "kwcccck.....",
    ".kcccck.....",
    "..kcck......",
    "...kk.......",
] + [E] * 9
PLUSH = [E] * 6 + [
    "..k...k.....",
    ".kwk.kwk....",
    ".kwwwwwk....",
    ".kwkwkwk....",
    ".kwwkwwk....",
    "..kwwwk.....",
    "...kkk......",
] + [E] * 8


def fill_inside(rows):
    """Schwarze Fläche innen mit Eigenfarbe füllen, Rand bleibt schwarz; Eigenfarbe der Vorlage wird schwarz."""
    g = [list(r.replace("c", "B")) + [] for r in rows]
    H, W = len(g), 12
    out = [list(r) for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != "k":
                continue
            inner = all(0 <= x + dx < W and 0 <= y + dy < H and g[y + dy][x + dx] != "."
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if inner:
                out[y][x] = "c"
    return ["".join(r).replace("B", "k") for r in out]


def check(rows):
    assert len(rows) == 21, len(rows)
    for r in rows:
        assert len(r) == 12, r
    return rows


def with_legs(rows, legs):
    return check(list(rows[:17]) + list(legs))


def stride(rows):
    """Laufbild: Beine (Zeilen 17-20) an der Lücke zwischen den Füßen auseinanderziehen."""
    ref = rows[18]
    filled = [i for i, ch in enumerate(ref) if ch != "."]
    gap = next((i for i in range(filled[0], filled[-1]) if ref[i] == "."), 6)
    out = list(rows)
    for y in range(17, 21):
        r = rows[y]
        left, right = r[:gap], r[gap:]
        out[y] = (left[1:] + ".") + ("." + right[:-1])
    return check(out)


def sit(rows):
    """Sitzen: Figur drei Zeilen tiefer, Beine nach vorn."""
    body = [E, E, E] + list(rows[:16])
    return check(body + ["..kcccccckkk", "..kkkkkkkwwk"])


def dino(frame):
    if frame == "stand":
        return check(DINO)
    if frame == "pound":
        rows = list(DINO)
        for y, r in DINO_ARMS_UP.items():
            rows[y] = r
        return check(rows)
    return with_legs(DINO, DINO_LEGS[frame])


def enemy(kind, frame):
    base = {"fox": FOX, "bear": BEAR, "giraffe": GIRAFFE, "hippo": HIPPO}[kind]
    if frame == "a":
        return check(base)
    if frame == "b":
        return stride(base)
    return sit(base)
