#!/usr/bin/env python3
"""Baut alle Daten der C64-Fassung aus dem Browserspiel.

    python3 tools/gen_data.py assets/levels.json [chargen.rom]

Schreibt src/data.h: Zeichensätze, Sprites, Kapitel-1-Karte, Gegner, Texte.
Außerdem build/preview-*.png zum Anschauen.

Maßstab: Spielwelt 1280x720 -> C64 geteilt durch 4. Bildschirm-y = Welt-y/4 + 24,
so liegt der Boden (y 610) genau auf Zeile 22.
"""
import json
import random
import sys
from pathlib import Path

import art
import figures

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data.h"
TOP_ROW = 6          # erste Kartenzeile (darüber: fester Sternenhimmel)
ROWS = 19            # Zeilen 6..24
GROUND_ROW = 22


def wy(y):
    return y / 4 + 24


# ------------------------------------------------------------------ Zeichen
MC = {".": 0, "g": 1, "b": 2, "y": 3}


def mc_bytes(rows):
    out = []
    for r in rows:
        assert len(r) == 4, r
        v = 0
        for ch in r:
            v = (v << 2) | MC[ch]
        out.append(v)
    return out


def compose(fg, bg):
    return ["".join(bg[r][i] if fg[r][i] == "." else fg[r][i] for i in range(4)) for r in range(8)]


def slice_art(rows, cols, nrows=1):
    """Schneidet ein (4*cols) x (8*nrows) großes Bild in Zeichen [zeile][spalte]."""
    return [[[rows[ry * 8 + r][cx * 4:cx * 4 + 4] for r in range(8)] for cx in range(cols)] for ry in range(nrows)]


class Charset:
    def __init__(self):
        self.chars = []      # Liste von Zeilenbildern (8 x "....")
        self.flags = []
        self.index = {}

    def add(self, rows, flags=0):
        key = (tuple(rows), flags)
        if key in self.index:
            return self.index[key]
        if len(self.chars) == 32:  # 32 bleibt leer: Leerzeichen im Textzeichensatz, Himmel im Kachelsatz
            self.chars.append(list(art.SKY))
            self.flags.append(0)
        self.index[key] = len(self.chars)
        self.chars.append(list(rows))
        self.flags.append(flags)
        assert len(self.chars) <= 256, "zu viele Zeichen"
        return self.index[key]


F_SOLID, F_ONEWAY, F_COIN, F_SPIKE = 1, 2, 4, 8


# ------------------------------------------------------------------ Karte
def build_map(ch):
    worldw = ch["worldW"] // 4
    cols = (worldw + 7) // 8 + 2
    rnd = random.Random(1987)
    bg = [[("sky",) for _ in range(cols)] for _ in range(ROWS + TOP_ROW)]   # Hintergrund je Feld
    fg = [[None for _ in range(cols)] for _ in range(ROWS + TOP_ROW)]       # (bild, flags)

    # Häuserzeile: Silhouetten, die bis zum unteren Rand reichen
    c = 0
    while c < cols:
        w = rnd.randint(2, 5)
        top = rnd.randint(14, 18)
        kind = rnd.choice(["half", "flat", "flat", "gable", "antenna"])
        if kind == "gable" and w % 2:
            kind = "flat"
        for x in range(c, min(cols, c + w)):
            for y in range(top, 25):
                bg[y][x] = ("facade", rnd.choice([0, 0, 0, 0, 0, 0, 0x30, 0xc0, 0x50, 1, 8, 0x90, 0x24]))
            if kind == "half":
                bg[top][x] = ("roof_half",)
            elif kind == "flat":
                bg[top][x] = ("roof_flat",)
            elif kind == "gable":
                half = w // 2
                for g in range(half):
                    bg[top - half + g][c + g] = ("gable_l",)
                    bg[top - half + g][c + w - 1 - g] = ("gable_r",)
                    for yy in range(top - half + g + 1, top):
                        bg[yy][c + g] = ("facade", 0)
                        bg[yy][c + w - 1 - g] = ("facade", 0)
        if kind == "antenna":
            bg[top - 1][c + w // 2] = ("antenna",)
        c += w + rnd.choice([0, 0, 1, 1, 2, 3])

    def bg_rows(cell):
        k = cell[0]
        return {"sky": art.SKY, "roof_half": art.ROOF_HALF, "roof_flat": art.ROOF_FLAT,
                "gable_l": art.GABLE_L, "gable_r": art.GABLE_R, "antenna": art.ANTENNA,
                "facade": art.facade(cell[1]) if k == "facade" else None}[k]

    def put(x, y, rows, flags=0):
        if 0 <= x < cols and TOP_ROW <= y < TOP_ROW + ROWS:
            fg[y][x] = (rows, flags)

    # Boden
    ground_spans = []
    for gx, gw in ch["ground"]:
        a, b = round(gx / 32), round((gx + gw) / 32)
        ground_spans.append((a, b))
        for x in range(a, b):
            l, r = x == a, x == b - 1
            put(x, GROUND_ROW, art.GROUND_TOP_L if l else art.GROUND_TOP_R if r else art.GROUND_TOP, F_SOLID)
            for y in (23, 24):
                put(x, y, art.GROUND_L if l else art.GROUND_R if r else art.GROUND, F_SOLID)

    def on_ground(x):
        return any(a <= x < b for a, b in ground_spans)

    # Deko: Laternen und Bänke
    for x in range(6, cols - 4, 22):
        if on_ground(x):
            put(x, 16, art.LAMP_HEAD)
            for y in range(17, 21):
                put(x, y, art.LAMP_POLE)
            put(x, 21, art.LAMP_FOOT)
    for kind, dx in ch.get("decor", []):
        x = round(dx / 32)
        if kind == "bench" and all(on_ground(x + i) for i in range(3)):
            for i, part in enumerate(slice_art(art.BENCH, 3)[0]):
                put(x + i, 21, part)

    # Zonenschilder
    signs = []
    for sx, text in ch.get("signs", []):
        x = round(sx / 32)
        l, r, pole = art.sign(text)
        put(x, 18, l)
        put(x + 1, 18, r)
        for y in range(19, 22):
            put(x, y, pole)
        signs.append(x * 8 + 4)

    # Plattformen
    for fx, fy, fw in ch["floats"]:
        a, b = round(fx / 32), round((fx + fw) / 32)
        y = round(wy(fy) / 8)
        for x in range(a, b):
            put(x, y, art.FLOAT_L if x == a else art.FLOAT_R if x == b - 1 else art.FLOAT_M, F_ONEWAY)

    # Stacheln
    for hx, hy, hw, hh in ch["hazards"]:
        a, b = round(hx / 32), round((hx + hw) / 32)
        for x in range(a, max(b, a + 1)):
            put(x, GROUND_ROW - 1, art.SPIKE, F_SPIKE)

    # Nest
    nx = round(ch["goal"]["x"] / 32) - 1
    for ry, row in enumerate(slice_art(art.NEST, 3, 2)):
        for cx, part in enumerate(row):
            put(nx + cx, 20 + ry, part)

    # Münzen: Platz merken, Zeichen kommt später (animiert)
    coins = []
    for mx, my in ch["coins"]:
        x, y = int(mx / 32), int(wy(my) / 8)
        coins.append((x, y))
        fg[y][x] = ("coin",)

    return cols, bg, fg, bg_rows, coins, signs, ground_spans


def main():
    levels = json.load(open(sys.argv[1]))
    chargen = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    ch = levels["chapters"][0]
    cols, bg, fg, bg_rows, coins, signs, ground_spans = build_map(ch)

    cs = Charset()
    cs.add(art.SKY)                                   # Zeichen 0 = leerer Himmel
    coin_chars = {}                                   # Hintergrund-Bild -> Zeichen
    grid = [[0] * cols for _ in range(ROWS)]
    coin_list = []
    for y in range(TOP_ROW, TOP_ROW + ROWS):
        for x in range(cols):
            b = bg_rows(bg[y][x])
            f = fg[y][x]
            if f is None:
                code = cs.add(b)
            elif f[0] == "coin":
                key = tuple(b)
                if key not in coin_chars:
                    coin_chars[key] = cs.add(compose(art.COIN_FRAMES[0], b), F_COIN)
                code = coin_chars[key]
                coin_list.append((x, y, cs.add(b)))
            else:
                code = cs.add(compose(f[0], b), f[1])
            grid[y - TOP_ROW][x] = code
    coin_anim = []
    for bgimg, code in coin_chars.items():
        coin_anim.append((code, [mc_bytes(compose(fr, list(bgimg))) for fr in art.COIN_FRAMES]))
    print(f"Karte {cols} Spalten, {len(cs.chars)} Zeichen, {len(coin_anim)} Münz-Varianten", file=sys.stderr)

    # Zeichensatz-Bytes
    tiles = []
    for rows in cs.chars:
        tiles += mc_bytes(rows)
    tiles += [0] * (2048 - len(tiles))

    # ------------------------------------------------------------ Textzeichensatz
    font = bytearray(2048)
    if chargen and chargen.exists():
        font[:] = chargen.read_bytes()[:2048]
    custom = {
        27: [".##..##.", "........", "..####..", ".##..##.", ".######.", ".##..##.", ".##..##.", "........"],  # Ä
        28: [".##..##.", "........", "..####..", ".##..##.", ".##..##.", ".##..##.", "..####..", "........"],  # Ö
        29: [".##..##.", "........", ".##..##.", ".##..##.", ".##..##.", ".##..##.", "..####..", "........"],  # Ü
        30: ["........", ".##.##..", "#######.", "#######.", ".#####..", "..###...", "...#....", "........"],  # Herz
        31: ["..####..", ".#....#.", "#..##..#", "#.#..#.#", "#.#....#", "#..##..#", ".#....#.", "..####.."],  # Münze
        35: ["........", ".##.##..", "#..#..#.", "#.....#.", ".#...#..", "..#.#...", "...#....", "........"],  # leeres Herz
        64: ["........", "........", "........", "...#....", "........", "........", "........", "........"],  # Stern klein
        65: ["........", "........", "...#....", "..###...", "...#....", "........", "........", "........"],  # Stern
        66: ["...#....", "...#....", "........", "##.#.##.", "........", "...#....", "...#....", "........"],  # Funkeln
        67: ["....###.", "..##....", ".##.....", ".#......", "##......", "##......", "##......", "##......"],  # Mond
        68: ["##......", "##......", ".#......", ".##.....", "..##....", "....###.", "........", "........"],
        69: ["#.......", "........", "........", "........", "........", "........", "........", "........"],
    }
    for code, rows in custom.items():
        for r, row in enumerate(rows):
            font[code * 8 + r] = int(row.replace(".", "0").replace("#", "1"), 2)

    # ------------------------------------------------------------ Sprites
    # Jede Figur: Farbebene (Multicolor) und Konturebene (Hires) als Paar.
    # Lage im Speicher: Bild f, Richtung d -> Start + (f * Richtungen + d) * 2, Kontur = +1
    import figures as FG
    SP = {".": 0, "g": 1, "c": 2, "w": 3}

    def mc_bytes_spr(rows):
        rows = list(rows) + [FG.E] * (21 - len(rows))
        out = []
        for r in rows[:21]:
            assert len(r) == 12, r
            v = 0
            for chh in r:
                v = (v << 2) | SP[chh]
            out += [(v >> 16) & 255, (v >> 8) & 255, v & 255]
        return out + [0]

    def hi_bytes(rows):
        out = []
        for r in rows:
            v = int(r.replace(".", "0").replace("k", "1"), 2)
            out += [(v >> 16) & 255, (v >> 8) & 255, v & 255]
        return out + [0]

    def mirror_pair(rows, det):
        rows = [r[::-1] for r in list(rows) + [FG.E] * (21 - len(rows))]
        return rows, {y: s[::-1] for y, s in det.items()}

    groups = []   # (name, [ (rows, det) je Bild, Richtung ...], frames, dirs)

    def group(name, frames, dirs=2):
        items = []
        for rows, det in frames:
            items.append((rows, det))
            if dirs == 2:
                items.append(mirror_pair(rows, det))
        groups.append((name, items, len(frames), dirs))

    group("DINO", [FG.dino(l) for l in ["stand", "run1", "run2", "jump", "pound"]])
    for t in ["bear", "fox", "giraffe", "hippo"]:
        group(t.upper(), [FG.enemy(t, l) for l in ["a", "b", "sit"]])
    group("HEART", [(FG.HEART, {})], 1)
    group("PLUSH", [(FG.PLUSH, FG.PLUSH_D)], 1)
    raven = [(FG.RAVEN_FLY1, {}), (FG.RAVEN_FLY2, {}), (FG.RAVEN_SIT, FG.RAVEN_SIT_D)]
    group("RAVEN", [mirror_pair(r, d) for r, d in raven], 1)

    # Speicherbereiche der VIC-Bank 3: $C000 (Zeiger 0-31), $D000 (64-127, unter I/O), $F000 (192-223)
    regions = [[0, 32, 0xC000, []], [64, 64, 0xD000, []], [192, 32, 0xF000, []]]
    sprite_defs = []
    for name, items, nf, nd in groups:
        need = len(items) * 2
        reg = next(r for r in regions if len(r[3]) + need <= r[1])
        start = reg[0] + len(reg[3])
        for rows, det in items:
            reg[3].append(mc_bytes_spr(rows))
            reg[3].append(hi_bytes(FG.outline(rows, det)))
        sprite_defs.append((name, start, nf, nd))
    sprite_blobs = [(r[2], [b for spr in r[3] for b in spr]) for r in regions if r[3]]

    # ------------------------------------------------------------ Texte
    def scr(s):
        out = []
        for chh in s.upper():
            if "A" <= chh <= "Z":
                out.append(ord(chh) - 64)
            elif chh == "Ä":
                out.append(27)
            elif chh == "Ö":
                out.append(28)
            elif chh == "Ü":
                out.append(29)
            elif chh == "♥":
                out.append(30)
            elif chh == "¤":
                out.append(31)
            elif chh == "·":
                out.append(46)
            elif chh == "…":
                out.append(46)
            elif chh == "→":
                out.append(62)
            elif chh == "ß":
                out += [19, 19]
            else:
                out.append(ord(chh) & 63)
        return out

    texts = {
        "ZONE0": "LEVEL 01 · NACHTPARK",
        "ZONE1": "LEVEL 02 · DÄCHERWEG",
        "ZONE2": "LEVEL 03 · ALTSTADT",
        "OBJ0": "ERREICHE DEN DÄCHERWEG →",
        "RAVEN0": "KRAH! GESPEICHERT.",
        "RAVEN1": "CHECKPOINT. OPEN SOURCE, NATÜRLICH.",
        "RAVEN2": "HAB'S NOTIERT. MIT TINTE.",
        "RAVEN3": "KRAH. WEITER SO, DINO!",
        "MEM_ABYSS": "ABGESTÜRZT. ICH SAG NIX.",
        "MEM_COINS": "KEINE MÜNZE VERPASST? ANGEBERIN.",
        "MEM_FRIENDS": "NEUE FREUNDE. ICH BIN NEIDISCH.",
        "MEM_POUNDS": "DER BODEN HAT ANGST VOR DIR.",
        "MEM_HURT": "AUA. HAST DU MAL PFLASTER?",
        "MEM_CLEAN": "OHNE KRATZER. WIE MACHST DU DAS?",
        "MEM_FAST": "SCHNELL WIE EIN UPDATE.",
        "SAY0": "SORRY!",
        "SAY1": "FRIEDEN?",
        "SAY2": "OK, OK!",
        "SAY3": "HUCH!",
        "SAY4": "FREUNDE?",
        "SAY5": "SCHON GUT!",
        "DOUBLE": "DOUBLE JUMP!",
        "ABYSS": "VORSICHT, ABGRUND!",
        "RETRY": "NOCH EIN VERSUCH!",
        "T_TITLE1": "ADVENTURES OF THE DINO GIRL",
        "T_CHAPTER": "KAPITEL 1 · NACHTPARK",
        "T_PRESS": "FEUER ODER LEERTASTE",
        "T_HELP1": "HOCH: SPRINGEN, NOCHMAL: DOUBLE JUMP",
        "T_HELP2": "RUNTER IN DER LUFT: STAMPFEN",
        "T_HELP3": "FEUER: STOFFTIER-EISBÄR WERFEN",
        "T_HELP4": "TASTE: A/D W/LEER S F · PAUSE: RUN/STOP",
        "PAUSE": "PAUSE · FEUER ODER RUN/STOP",
        "T_CREDIT": "VON KOLKRABE OF DOOM · GPL / CC BY-NC-SA",
        "W_EYEBROW": "DAS NEST IST GERETTET!",
        "W_TITLE": "SAURIER-STARK!",
        "W_TEXT1": "MOMENT MAL …",
        "W_TEXT2": "WAREN DA NICHT DREI EIER?",
        "W_COINS": "MÜNZEN",
        "W_FRIENDS": "FREUNDE",
        "W_TIME": "ZEIT",
    }

    # ------------------------------------------------------------ Gegner
    hit = {0: (13, 17), 1: (12, 15), 2: (11, 19), 3: (14, 16)}
    speed = {0: 45, 1: 82, 2: 58, 3: 48}
    enemies = []
    for ex, etype, erange, edir in ch["enemies"]:
        w, h = hit[etype]
        x = ex // 4
        seg = next(((a * 8, b * 8) for a, b in ground_spans if a * 8 <= x + w // 2 < b * 8), (x - 18, x + 18))
        lo = max(x - erange // 4, seg[0])
        hi = min(x + erange // 4, seg[1] - w)
        enemies.append((x, etype, lo, seg[0], hi, seg[1] - w, 1 if edir > 0 else 0, round(speed[etype] * 0.08)))

    zones = [(z["start"] // 4, z["checkpoint"] // 4) for z in ch["zones"]]

    # ------------------------------------------------------------ Ausgabe
    def arr(name, data, ctype="char", per=16):
        lines = []
        for i in range(0, len(data), per):
            lines.append("\t" + ", ".join(str(v) for v in data[i:i + per]) + ",")
        return f"static const {ctype} {name}[{len(data)}] = {{\n" + "\n".join(lines) + "\n};\n"

    o = ["// Erzeugt von tools/gen_data.py – nicht von Hand ändern.", "#pragma once", ""]
    o.append(f"#define MAP_COLS {cols}")
    o.append(f"#define MAP_ROWS {ROWS}")
    o.append(f"#define MAP_TOP {TOP_ROW}")
    first = next(r for r in range(ROWS) if any(grid[r]))
    o.append(f"#define MAP_FIRST {first}   // Kartenzeilen darüber sind überall leer")
    o.append(f"#define WORLD_W {ch['worldW'] // 4}")
    o.append(f"#define GOAL_X {ch['goal']['x'] // 4}")
    o.append(f"#define F_SOLID {F_SOLID}\n#define F_ONEWAY {F_ONEWAY}\n#define F_COIN {F_COIN}\n#define F_SPIKE {F_SPIKE}")
    o.append(f"#define NUM_COINS {len(coin_list)}")
    o.append(f"#define NUM_ENEMIES {len(enemies)}")
    o.append(f"#define NUM_ZONES {len(zones)}")
    for reg_addr, blob in sprite_blobs:
        o.append(f"#define SPRBLOB_{reg_addr:04X}_LEN {len(blob)}")
    o.append(f"#define NUM_COIN_ANIM {len(coin_anim)}")
    for name, start, nf, nd in sprite_defs:
        o.append(f"#define SPR_{name} {start}   // {nf} Bilder, {nd} Richtung(en), je Farbe+Kontur")
    o.append("")
    o.append("// Große Grafikdaten liegen unter dem BASIC-ROM ($A000-$BFFF) und werden nur gelesen,")
    o.append("// nachdem das ROM ausgeblendet ist.")
    o.append("#pragma data(hidata)")
    o.append(arr("tile_chars", tiles))
    o.append(arr("text_font", list(font)))
    for i, (reg_addr, blob) in enumerate(sprite_blobs):
        if i == 1:
            o.append("#pragma data(data)")
        o.append(arr(f"sprite_blob_{reg_addr:04X}", blob))
    if len(sprite_blobs) < 2:
        o.append("#pragma data(data)")
    o.append(arr("char_flags", cs.flags + [0] * (256 - len(cs.flags))))
    mp = [v for row in grid for v in row]
    o.append(arr("level_map_init", mp))
    o.append(arr("coin_col", [c[0] for c in coin_list]))
    o.append(arr("coin_row", [c[1] - TOP_ROW for c in coin_list]))
    o.append(arr("coin_under", [c[2] for c in coin_list]))
    o.append(arr("coin_anim_char", [c[0] for c in coin_anim]))
    o.append(arr("coin_anim_data", [b for c in coin_anim for fr in c[1] for b in fr]))
    o.append(arr("en_x", [e[0] for e in enemies], "unsigned"))
    o.append(arr("en_type", [e[1] for e in enemies]))
    o.append(arr("en_lo", [e[2] for e in enemies], "unsigned"))
    o.append(arr("en_seg_lo", [e[3] for e in enemies], "unsigned"))
    o.append(arr("en_hi", [e[4] for e in enemies], "unsigned"))
    o.append(arr("en_seg_hi", [e[5] for e in enemies], "unsigned"))
    o.append(arr("en_dir", [e[6] for e in enemies]))
    o.append(arr("en_speed", [e[7] for e in enemies]))
    o.append(arr("zone_start", [z[0] for z in zones], "unsigned"))
    o.append(arr("zone_checkpoint", [z[1] for z in zones], "unsigned"))
    o.append(arr("sign_x", signs, "unsigned"))
    for k, v in texts.items():
        codes = scr(v)
        o.append(f"static const char TX_{k}[] = {{{', '.join(map(str, codes))}, 255}};")
    # ------------------------------------------------------------ Musik
    music_path = ROOT / "assets" / "music.json"
    if music_path.exists():
        tracks = json.load(open(music_path))
        Q = {"m": [0, 3, 7, 12], "M": [0, 4, 7, 12], "7": [0, 4, 7, 10], "d": [0, 3, 6, 9]}
        songs = ["park", "daecher", "altstadt"]
        o.append(f"#define NUM_SONGS {len(songs)}")
        steplen, arp, bass, lead, drum = [], [], [], [], []
        for name in songs:
            t = tracks[name]
            steplen.append(round(12000 / t["bpm"]))
            for st in range(64):
                root, q = t["chords"][st // 16]
                a = t["arp"][st % 16]
                arp.append(root + Q[q][a & 3] + 12 * (a >> 2))
                b = t["bass"][st % 16]
                bass.append(0 if b == "." else root - 24 + int(b))
                ld = t["lead"][st]
                lead.append(1 if ld == "-" else int(ld))
                d = 0
                if t["kick"][st % 16] == "x":
                    d |= 1
                if t["snare"][st % 16] == "x":
                    d |= 2
                if t["hat"][st % 16] == "x":
                    d |= 4
                drum.append(d)
        o.append(arr("song_steplen", steplen))
        o.append(arr("song_arp", arp))
        o.append(arr("song_bass", bass))
        o.append(arr("song_lead", lead))
        o.append(arr("song_drum", drum))
        freqs = [min(65535, round(440 * 2 ** ((n - 69) / 12) * 16777216 / 985248)) for n in range(108)]
        o.append(arr("freq_lo", [f & 255 for f in freqs]))
        o.append(arr("freq_hi", [f >> 8 for f in freqs]))

    OUT.write_text("\n".join(o) + "\n")

    # ------------------------------------------------------------ Vorschau
    try:
        from PIL import Image
        pal = {".": (53, 40, 121), "g": (0, 0, 0), "b": (111, 79, 37), "y": (184, 199, 111)}
        w = min(cols, 240) * 8
        im = Image.new("RGB", (w, ROWS * 8))
        for y in range(ROWS):
            for x in range(min(cols, 240)):
                rows = cs.chars[grid[y][x]]
                for r in range(8):
                    for i in range(4):
                        c = pal[rows[r][i]]
                        im.putpixel((x * 8 + i * 2, y * 8 + r), c)
                        im.putpixel((x * 8 + i * 2 + 1, y * 8 + r), c)
        (ROOT / "build").mkdir(exist_ok=True)
        im.resize((w * 2, ROWS * 16), Image.NEAREST).save(ROOT / "build" / "preview-map.png")
    except ImportError:
        pass


if __name__ == "__main__":
    main()
