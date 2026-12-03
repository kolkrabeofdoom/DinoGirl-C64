// Adventures of the Dino Girl – C64
// Kapitel 1: Nachtpark. Von Kolkrabe of Doom. Code unter GPL, Grafik/Texte CC BY-NC-SA.

#include <c64/vic.h>
#include <c64/memmap.h>
#include <c64/cia.h>
#include <c64/rasterirq.h>
#include <c64/joystick.h>
#include <c64/sid.h>
#include <audio/sidfx.h>
#include <string.h>
#include <stdlib.h>

#pragma section( hidata, 0 )
#pragma region( hidata, 0xa000, 0xc000, , , { hidata } )

#include "data.h"

// ---------------------------------------------------------------- Speicher (VIC-Bank 3)
#define Screen   ((char *)0xc800)
#define TileFont ((char *)0xe000)
#define TextFont ((char *)0xe800)
#define SprLo    ((char *)0xc000)
#define SprHi    ((char *)0xf000)
#define Color    ((char *)0xd800)
#define SprPtr   ((char *)0xcbf8)

#define MEM_TILES (((0xc800 >> 6) & 0xf0) | ((0xe000 >> 10) & 0x0e))
#define MEM_TEXT  (((0xc800 >> 6) & 0xf0) | ((0xe800 >> 10) & 0x0e))

// Farben
#define C_BLACK 0
#define C_WHITE 1
#define C_RED 2
#define C_PURPLE 4
#define C_GREEN 5
#define C_BLUE 6
#define C_YELLOW 7
#define C_ORANGE 8
#define C_BROWN 9
#define C_LRED 10
#define C_DGREY 11
#define C_GREY 12
#define C_LGREEN 13
#define C_LBLUE 14
#define C_LGREY 15

RIRQCode irq_hud, irq_sky, irq_play;
volatile char vframes;     // zählt der Interrupt am Bildende hoch

char level_map[MAP_ROWS * MAP_COLS];

// ---------------------------------------------------------------- Zustand
// Positionen in 1/16 Pixel, x in Weltkoordinaten, y in Bildschirmzeilen (0 = oben)
#define PW 12          // Breite der Trefferbox
#define PH 18          // Höhe der Trefferbox
#define GROUND_Y 176

int  px, py, pvx, pvy;
int  pxp, pyp;        // Pixel, einmal je Bild ausgerechnet
char p_face;          // 0 rechts, 1 links
bool p_grounded, p_pound, p_boost;
char p_coyote, p_jumpbuf, p_jumps, p_inv, p_hp;
bool up_held, down_held, fire_held, told_double;
bool pause_held, music_held, music_on = true;
char anim_t;

unsigned cam;         // linke Kante des Sichtfensters in Pixeln
unsigned shown_col = 0xffff;  // 0xffff: neu zeichnen; sonst Spalte, die gerade auf dem Bildschirm steht
char     next_xs;     // Feinscroll für das nächste Bild

char zone, checkpoint_zone;
unsigned frames, run_frames;
char coins_got, friends;
char deaths;

// Zonenstatistik für den Raben
char zs_abyss, zs_friends, zs_pounds, zs_hurt, zs_coins_missed;
unsigned zs_frames;

// Gegner
#define EN_WALK 0
#define EN_ALERT 1
#define EN_CHARGE 2
#define EN_CURL 3
#define EN_ROLL 4
#define EN_DIZZY 5
#define EN_FRIEND 6

int  ex[NUM_ENEMIES], exp_[NUM_ENEMIES];          // 1/16 Pixel und Pixel
int  elo[NUM_ENEMIES], ehi[NUM_ENEMIES], eslo[NUM_ENEMIES], eshi[NUM_ENEMIES];
char en_first, en_last;    // Gegner im Sichtbereich: en_first <= i < en_last
char estate[NUM_ENEMIES], etimer[NUM_ENEMIES], edir[NUM_ENEMIES], ehp[NUM_ENEMIES], eheart[NUM_ENEMIES];
signed char ehop[NUM_ENEMIES], ehopv[NUM_ENEMIES];
char eflash[NUM_ENEMIES];

static const char en_w[4] = {13, 12, 11, 14};
static const char en_h[4] = {17, 15, 19, 16};
static const char en_color[4] = {C_BROWN, C_ORANGE, C_YELLOW, C_PURPLE};
static const char en_spr[4] = {SPR_BEAR, SPR_FOX, SPR_GIRAFFE, SPR_HIPPO};

// Wurfgeschoss (Stofftier-Eisbär)
bool b_active;
int  bx, by, bvx, bvy;
char b_life, b_cool;

// Rabe
#define RV_OFF 0
#define RV_FLY 1
#define RV_SIT 2
char rv_state;
int  rv_x, rv_y;      // Pixel
int  rv_tx, rv_ty;
char rv_t;

// Sprites, die beim nächsten Bildende geschrieben werden
char sh_ptr[8], sh_col[8], sh_y[8], sh_enable, sh_msb, sh_multi;
char sh_xl[8];
char spr_n;

// Meldungszeile (Zeile 1)
char msg_timer;
char stars_row[40 * 5];
char stars_col[40 * 5];

// ---------------------------------------------------------------- Ton
SIDFX SFX_Jump[1] = {{3000, 2048, SID_CTRL_GATE | SID_CTRL_RECT, SID_ATK_2 | SID_DKY_6, 0x40 | SID_DKY_114, 200, 0, 6, 6, 1}};
SIDFX SFX_Double[1] = {{4200, 1024, SID_CTRL_GATE | SID_CTRL_RECT, SID_ATK_2 | SID_DKY_6, 0x40 | SID_DKY_168, 260, -40, 8, 8, 1}};
SIDFX SFX_Coin[2] = {
    {0x4400, 0, SID_CTRL_GATE | SID_CTRL_TRI, SID_ATK_2 | SID_DKY_6, 0xa0 | SID_DKY_6, 0, 0, 3, 0, 2},
    {0x5b00, 0, SID_CTRL_GATE | SID_CTRL_TRI, SID_ATK_2 | SID_DKY_6, 0xa0 | SID_DKY_168, 0, 0, 4, 8, 2},
};
SIDFX SFX_Stomp[1] = {{1800, 0, SID_CTRL_GATE | SID_CTRL_NOISE, SID_ATK_2 | SID_DKY_6, 0x80 | SID_DKY_114, -60, 0, 3, 6, 3}};
SIDFX SFX_Friend[3] = {
    {0x2200, 0, SID_CTRL_GATE | SID_CTRL_TRI, SID_ATK_2 | SID_DKY_6, 0xa0 | SID_DKY_6, 0, 0, 4, 0, 3},
    {0x2b00, 0, SID_CTRL_GATE | SID_CTRL_TRI, SID_ATK_2 | SID_DKY_6, 0xa0 | SID_DKY_6, 0, 0, 4, 0, 3},
    {0x3300, 0, SID_CTRL_GATE | SID_CTRL_TRI, SID_ATK_2 | SID_DKY_6, 0xa0 | SID_DKY_168, 0, 0, 6, 10, 3},
};
SIDFX SFX_Hurt[1] = {{2400, 1024, SID_CTRL_GATE | SID_CTRL_SAW, SID_ATK_2 | SID_DKY_6, 0x80 | SID_DKY_168, -120, 0, 10, 8, 4}};
SIDFX SFX_Throw[1] = {{5000, 0, SID_CTRL_GATE | SID_CTRL_NOISE, SID_ATK_2 | SID_DKY_6, 0x40 | SID_DKY_24, -200, 0, 4, 2, 1}};
SIDFX SFX_Pound[1] = {{800, 0, SID_CTRL_GATE | SID_CTRL_NOISE, SID_ATK_2 | SID_DKY_6, 0xf0 | SID_DKY_300, -10, 0, 6, 14, 4}};
SIDFX SFX_Fall[1] = {{6000, 2048, SID_CTRL_GATE | SID_CTRL_RECT, SID_ATK_2 | SID_DKY_6, 0x80 | SID_DKY_300, -150, 0, 30, 10, 5}};
SIDFX SFX_Raven[2] = {
    {1500, 0, SID_CTRL_GATE | SID_CTRL_SAW, SID_ATK_2 | SID_DKY_6, 0x60 | SID_DKY_48, -30, 0, 5, 3, 2},
    {1300, 0, SID_CTRL_GATE | SID_CTRL_SAW, SID_ATK_2 | SID_DKY_6, 0x60 | SID_DKY_114, -30, 0, 6, 6, 2},
};

// ---------------------------------------------------------------- Musik
// Drei Stimmen: 0 Arpeggio, 1 Melodie, 2 Bass und Schlagzeug. Läuft im Interrupt am Bildende.
// Effekte (sidfx) leihen sich Stimme 0 oder 2; solange sie klingen, schweigt die Musik dort.
volatile char sfx_busy[3];
char mu_song = 255, mu_step, mu_acc_hi;
unsigned mu_acc;
char mu_lead_on, mu_bass_on, mu_drum_t, mu_drum_kind, mu_arp_t;
const char *mu_arp, *mu_bass, *mu_lead, *mu_drum;
char mu_len;

#define VOICE(v) (sid.voices[v])

static void music_start(char song)
{
    mu_song = 255;
    for (char v = 0; v < 3; v++)
        if (!sfx_busy[v])
            VOICE(v).ctrl = 0;
    if (song >= NUM_SONGS)
        return;
    mu_arp = song_arp + song * 64;
    mu_bass = song_bass + song * 64;
    mu_lead = song_lead + song * 64;
    mu_drum = song_drum + song * 64;
    mu_len = song_steplen[song];
    mu_step = 63;
    mu_acc = mu_len - 16;
    mu_lead_on = mu_bass_on = 0;
    VOICE(0).attdec = 0x05;
    VOICE(0).susrel = 0x00;
    VOICE(0).pwm = 0x0400;
    VOICE(1).attdec = 0x29;
    VOICE(1).susrel = 0x86;
    VOICE(1).pwm = 0x0800;
    VOICE(2).attdec = 0x08;
    VOICE(2).susrel = 0x63;
    VOICE(2).pwm = 0x0600;
    mu_song = song;
}

static inline void note(char v, char n)
{
    VOICE(v).freq = freq_lo[n] | (freq_hi[n] << 8);
}

__interrupt void frame_irq(void)
{
    vframes++;
    for (char v = 0; v < 3; v++)
        if (sfx_busy[v])
            sfx_busy[v]--;
    if (mu_song == 255)
        return;

    // Schlagzeug-Abklingen und kurze Arpeggio-Töne
    if (mu_arp_t && !--mu_arp_t && !sfx_busy[0])
        VOICE(0).ctrl = SID_CTRL_RECT;
    if (mu_drum_t && !sfx_busy[2])
    {
        mu_drum_t--;
        if (mu_drum_kind == 1)
            VOICE(2).freq -= 0x0300;
        if (!mu_drum_t)
            VOICE(2).ctrl = mu_drum_kind == 1 ? SID_CTRL_TRI : SID_CTRL_NOISE;
    }

    mu_acc += 16;
    unsigned len = mu_len;
    // ein Bild vor dem nächsten Schritt: Töne lösen, damit der neue sauber anschlägt
    if (mu_acc + 16 >= len)
    {
        char nx = (mu_step + 1) & 63;
        if (mu_lead[nx] != 1 && !sfx_busy[1])
            VOICE(1).ctrl = SID_CTRL_RECT;
        if (mu_bass[nx] && !sfx_busy[2] && !mu_drum_t)
            VOICE(2).ctrl = SID_CTRL_SAW;
    }
    if (mu_acc < len)
        return;
    mu_acc -= len;
    char st = mu_step = (mu_step + 1) & 63;

    if (!sfx_busy[0])
    {
        note(0, mu_arp[st]);
        VOICE(0).ctrl = SID_CTRL_RECT | SID_CTRL_GATE;
        mu_arp_t = 2;
    }
    char ld = mu_lead[st];
    if (!sfx_busy[1])
    {
        if (ld > 1)
        {
            note(1, ld);
            VOICE(1).ctrl = SID_CTRL_RECT | SID_CTRL_GATE;
        }
        else if (ld == 0)
            VOICE(1).ctrl = SID_CTRL_RECT;
    }
    if (!sfx_busy[2])
    {
        char b = mu_bass[st], d = mu_drum[st];
        if (b)
        {
            VOICE(2).attdec = 0x08;
            VOICE(2).susrel = 0x63;
            note(2, b);
            VOICE(2).ctrl = SID_CTRL_SAW | SID_CTRL_GATE;
            mu_drum_t = 0;
        }
        else if (d & 2)
        {
            VOICE(2).attdec = 0x00;
            VOICE(2).susrel = 0x05;
            VOICE(2).freq = 0x2000;
            VOICE(2).ctrl = SID_CTRL_NOISE | SID_CTRL_GATE;
            mu_drum_kind = 2;
            mu_drum_t = 3;
        }
        else if (d & 1)
        {
            VOICE(2).attdec = 0x00;
            VOICE(2).susrel = 0x04;
            VOICE(2).freq = 0x1800;
            VOICE(2).ctrl = SID_CTRL_TRI | SID_CTRL_GATE;
            mu_drum_kind = 1;
            mu_drum_t = 4;
        }
        else if (d & 4)
        {
            VOICE(2).attdec = 0x00;
            VOICE(2).susrel = 0x00;
            VOICE(2).freq = 0xa000;
            VOICE(2).ctrl = SID_CTRL_NOISE | SID_CTRL_GATE;
            mu_drum_kind = 3;
            mu_drum_t = 1;
        }
    }
}

static void sfx(char ch, const SIDFX *fx, char cnt)
{
    char t = 2;
    for (char i = 0; i < cnt; i++)
        t += fx[i].time1 + fx[i].time0 + 1;
    sfx_busy[ch] = t;
    sidfx_play(ch, fx, cnt);
}

// ---------------------------------------------------------------- Hilfen
static inline void wait_line(char l)
{
    while (vic.raster != l || (vic.ctrl1 & 0x80))
        ;
}

// Wartet auf das nächste Bildende (zählt der Interrupt). Wer zu spät kommt, läuft sofort weiter.
// Unabhängig vom Prozessortempo: auch mit SuperCPU oder Turbo genau ein Durchlauf je Bild.
char last_vf;

static void wait_frame(void)
{
    while (vframes == last_vf)
        ;
    last_vf = vframes;
}

static char tx_len(const char *t)
{
    char n = 0;
    while (t[n] != 255)
        n++;
    return n;
}

static void put_text(char row, char col, const char *t, char color)
{
    char *dp = Screen + 40 * row + col;
    char *cp = Color + 40 * row + col;
    for (char i = 0; t[i] != 255; i++)
    {
        dp[i] = t[i];
        cp[i] = color;
    }
}

static void put_center(char row, const char *t, char color)
{
    put_text(row, 20 - (tx_len(t) >> 1), t, color);
}

static void put_num(char row, char col, unsigned v, char digits, char color)
{
    char *dp = Screen + 40 * row + col + digits;
    char *cp = Color + 40 * row + col;
    for (char i = 0; i < digits; i++)
    {
        dp--;
        *dp = '0' + v % 10;
        v /= 10;
        cp[i] = color;
    }
}

static void clear_row(char row)
{
    memset(Screen + 40 * row, 32, 40);
}

static void restore_stars(char row)
{
    memcpy(Screen + 40 * row, stars_row + 40 * (row - 1), 40);
    memcpy(Color + 40 * row, stars_col + 40 * (row - 1), 40);
}

const char *msg_pending;
char msg_pending_t;

static void message(const char *t, char frames_)
{
    msg_pending = t;
    msg_pending_t = frames_;
}

static void message_show(const char *t, char frames_)
{
    restore_stars(1);
    char n = tx_len(t);
    char c = 20 - (n >> 1);
    memset(Screen + 40 + c - 1, 32, n + 2);
    put_text(1, c, t, C_WHITE);
    msg_timer = frames_;
}

// ---------------------------------------------------------------- HUD
static void hud_hearts(void)
{
    for (char i = 0; i < 3; i++)
    {
        Screen[1 + i] = i < p_hp ? 30 : 35;
        Color[1 + i] = C_LRED;
    }
}

static void hud_coins(void)
{
    Screen[5] = 31;
    Color[5] = C_YELLOW;
    put_num(0, 6, coins_got, 3, C_YELLOW);
}

static void hud_zone(void)
{
    static const char *const names[3] = {TX_ZONE0, TX_ZONE1, TX_ZONE2};
    memset(Screen + 10, 32, 22);
    put_text(0, 10, names[zone], C_LBLUE);
}

char t_sub, t_sec, t_min;

static void hud_time(void)
{
    Screen[33] = '0' + t_min % 10;
    Screen[34] = ':';
    Screen[35] = '0' + t_sec / 10;
    Screen[36] = '0' + t_sec % 10;
    for (char i = 33; i < 37; i++)
        Color[i] = C_GREY;
}

static void time_tick(void)
{
    run_frames++;
    if (++t_sub == 50)
    {
        t_sub = 0;
        if (++t_sec == 60)
        {
            t_sec = 0;
            t_min++;
        }
        hud_time();
    }
}

// ---------------------------------------------------------------- Karte
char *map_row[25];

static void map_rows_init(void)
{
    for (char r = 0; r < 25; r++)
        map_row[r] = r < MAP_TOP + MAP_FIRST ? (char *)nullptr : level_map + (r - MAP_TOP) * MAP_COLS;
}

static inline char map_at(char col, char row)
{
    if (row >= 25)
        return 0;
    char *p = map_row[row];
    return p ? p[col] : 0;
}

static inline char rowof(int y)
{
    if (y < 0)
        return 0;
    if (y >= 200)
        return 25;
    return (char)y >> 3;
}

static inline char cflags(char col, char row)
{
    if (row >= 25)
        return 0;
    char *p = map_row[row];
    return p ? char_flags[p[col]] : 0;
}

static inline char flags_at(int x, int y)
{
    if (x < 0 || y < 0)
        return 0;
    return char_flags[map_at((unsigned)x >> 3, (unsigned)y >> 3)];
}

// Voll ausgerollt: lda karte,y / sta schirm – rund 8 Takte je Zeichen
static void draw_map(char col)
{
#pragma unroll(full)
    for (char r = MAP_FIRST; r < MAP_ROWS; r++)
    {
#pragma unroll(full)
        for (char i = 0; i < 40; i++)
            Screen[(MAP_TOP + r) * 40 + i] = level_map[r * MAP_COLS + i + col];
    }
}

static void collect_coin(char col, char row)
{
    for (char i = 0; i < NUM_COINS; i++)
    {
        if (coin_col[i] == col && coin_row[i] == row - MAP_TOP)
        {
            map_row[row][col] = coin_under[i];
            if (shown_col != 0xffff && col >= shown_col && col < shown_col + 40)
                Screen[40 * row + col - shown_col] = coin_under[i];
            coins_got++;
            hud_coins();
            sfx(0, SFX_Coin, 2);
            return;
        }
    }
}

// ---------------------------------------------------------------- Spielfigur
static void player_spawn(void)
{
    px = zone_checkpoint[checkpoint_zone] << 4;
    py = 60 << 4;
    pvx = pvy = 0;
    p_grounded = p_pound = p_boost = false;
    p_coyote = p_jumpbuf = p_jumps = 0;
    p_inv = 50;
    p_hp = 3;
    p_face = 0;
    b_active = false;
    hud_hearts();
}

static void hurt(void)
{
    if (p_inv)
        return;
    zs_hurt++;
    sfx(2, SFX_Hurt, 1);
    if (p_hp > 1)
    {
        p_hp--;
        p_inv = 65;
        pvy = -35;
        pvx = p_face ? 22 : -22;
        p_pound = false;
        hud_hearts();
    }
    else
    {
        deaths++;
        message(TX_RETRY, 100);
        player_spawn();
    }
}

static void throw_bear(void)
{
    b_active = true;
    bx = px + (p_face ? -(4 << 4) : (8 << 4));
    by = py + (5 << 4);
    bvx = p_face ? -52 : 52;
    bvy = -10;
    b_life = 90;
    b_cool = 19;
    sfx(0, SFX_Throw, 1);
}

// ---------------------------------------------------------------- Eingabe
// Joystick in Port 2 oder Port 1, dazu die Tastatur:
//   A / D, CRSR links/rechts   laufen
//   W, Leertaste, CRSR hoch    springen
//   S, CRSR runter             stampfen
//   F, X                       Stofftier werfen
//   RUN/STOP                   Pause        M   Musik an/aus
bool kb_start, kb_pause, kb_music;

// Bewusst keine Inline-Funktion: oscar64 hat sonst das Lesen von $DC01 hinter das nächste
// Schreiben auf $DC00 verschoben – dann fehlte eine ganze Tastaturzeile (D, F, X).
static __noinline char key_scan(char col)
{
    *(volatile char *)0xdc00 = col;
    char v = *(volatile char *)0xdc01;
    return ~v;
}

static void read_joy(void)
{
    *(volatile char *)0xdc00 = 0xff;
    joy_poll(0);
    joy_poll(1);
    bool j1 = joyx[1] || joyy[1] || joyb[1];
    if (!joyx[0])
        joyx[0] = joyx[1];
    if (!joyy[0])
        joyy[0] = joyy[1];
    joyb[0] |= joyb[1];

    kb_start = kb_pause = kb_music = false;
    // Joystick 1 liegt auf denselben Leitungen wie die Tastaturzeilen: dann nicht abfragen
    if (j1)
        return;
    char c0 = key_scan(0xfe), c1 = key_scan(0xfd), c2 = key_scan(0xfb);
    char c4 = key_scan(0xef), c6 = key_scan(0xbf), c7 = key_scan(0x7f);
    *(volatile char *)0xdc00 = 0xff;

    bool shift = (c1 & 0x80) || (c6 & 0x10);
    bool right = (c2 & 0x04) || ((c0 & 0x04) && !shift);
    bool left = (c1 & 0x04) || ((c0 & 0x04) && shift);
    bool up = (c1 & 0x02) || (c7 & 0x10) || ((c0 & 0x80) && shift);
    bool down = (c1 & 0x20) || ((c0 & 0x80) && !shift);
    bool thr = (c2 & 0x20) || (c2 & 0x80);

    if (!joyx[0])
        joyx[0] = right ? 1 : left ? -1 : 0;
    if (!joyy[0])
        joyy[0] = up ? -1 : down ? 1 : 0;
    joyb[0] |= thr;
    kb_start = (c7 & 0x10) || (c0 & 0x02);
    kb_pause = (c7 & 0x80) != 0;
    kb_music = (c4 & 0x10) != 0;
}

#ifdef AUTOPLAY
// Testlauf ohne Joystick: läuft nach rechts und springt regelmäßig
static void joy_script(void)
{
    static unsigned t;
    t++;
    joyx[0] = 1;
    joyy[0] = ((t % 40) < 14) ? -1 : 0;
    if ((t % 80) > 20 && (t % 80) < 26)
        joyy[0] = -1;
    joyb[0] = (t % 90) == 5;
}
#endif

static void player_move(void)
{
#ifdef AUTOPLAY
    joy_script();
#else
    read_joy();
#endif
    bool up = joyy[0] < 0, down = joyy[0] > 0, fire = joyb[0];
    bool up_edge = up && !up_held, down_edge = down && !down_held, fire_edge = fire && !fire_held;
    up_held = up;
    down_held = down;
    fire_held = fire;

    if (b_cool)
        b_cool--;
    if (fire_edge && !b_cool && !b_active)
        throw_bear();

    // Laufen
    int target = p_pound ? 0 : joyx[0] * 26;
    if (joyx[0] < 0)
        p_face = 1;
    else if (joyx[0] > 0)
        p_face = 0;
    int d = target - pvx;
    int step = p_grounded ? d / 8 : d / 16;
    if (step == 0 && d)
        step = d > 0 ? 1 : -1;
    pvx += step;

    // Springen (Puffer und Coyote-Zeit wie im Browserspiel)
    if (up_edge)
        p_jumpbuf = 7;
    if (p_jumpbuf)
        p_jumpbuf--;
    if (p_coyote)
        p_coyote--;
    if (p_jumpbuf && !p_pound)
    {
        if (p_grounded || p_coyote)
        {
            pvy = -55;
            p_grounded = false;
            p_coyote = 0;
            p_jumpbuf = 0;
            p_jumps = 1;
            sfx(0, SFX_Jump, 1);
        }
        else if (p_jumps < 2)
        {
            bool dbl = p_jumps == 1;
            pvy = dbl ? -66 : -55;
            p_jumpbuf = 0;
            p_jumps = dbl ? 2 : 1;
            if (dbl)
            {
                sfx(0, SFX_Double, 1);
                if (!told_double)
                {
                    told_double = true;
                    message(TX_DOUBLE, 50);
                }
            }
            else
                sfx(0, SFX_Jump, 1);
        }
    }
    // Stampf-Attacke
    if (down_edge && !p_grounded && !p_pound && !p_coyote)
    {
        p_pound = true;
        pvy = 100;
        pvx = 0;
        p_boost = false;
        sfx(0, SFX_Pound, 1);
    }
    if (pvy >= 0)
        p_boost = false;
    if (!up && pvy < 0 && !p_boost)
        pvy += 2;
    pvy += 3;
    if (pvy > (p_pound ? 112 : 88))
        pvy = p_pound ? 112 : 88;

    // waagerecht
    px += pvx;
    if (px < 0)
        px = 0;
    if (px > (WORLD_W - PW) << 4)
        px = (WORLD_W - PW) << 4;
    int x = (unsigned)px >> 4, y = py >> 4;
    if (pvx != 0 && y + PH > (MAP_TOP + MAP_FIRST) * 8)
    {
        unsigned edge = pvx > 0 ? x + PW - 1 : x;
        char ec = edge >> 3;
        char r0 = rowof(y), r2 = rowof(y + PH - 1);
        if ((cflags(ec, r0) | cflags(ec, (r0 + r2) >> 1) | cflags(ec, r2)) & F_SOLID)
        {
            if (pvx > 0)
                px = (((edge & ~7) - PW) << 4) + 15;
            else
                px = ((edge & ~7) + 8) << 4;
            pvx = 0;
            x = (unsigned)px >> 4;
        }
    }

    // senkrecht
    int old_bottom = y + PH;
    py += pvy;
    y = py >> 4;
    bool landed = false;
    int bottom = y + PH;
    if (pvy >= 0 && bottom >= (MAP_TOP + MAP_FIRST) * 8 && bottom < 200)
    {
        char tr = (char)bottom >> 3;
        int top = tr << 3;
        if (old_bottom <= top + 1)
        {
            if ((cflags((unsigned)(x + 1) >> 3, tr) | cflags((unsigned)(x + PW - 2) >> 3, tr)) & (F_SOLID | F_ONEWAY))
            {
                py = (top - PH) << 4;
                y = top - PH;
                pvy = 0;
                landed = true;
            }
        }
    }
    if (landed)
    {
        if (p_pound)
        {
            p_pound = false;
            zs_pounds++;
            sfx(2, SFX_Pound, 1);
        }
        p_grounded = true;
        p_coyote = 5;
        p_jumps = 0;
    }
    else if (p_grounded)
    {
        p_grounded = false;
        p_coyote = 5;
    }

    // Münzen (Mittelspalte) und Stacheln (unter den Füßen)
    if (y + PH > (MAP_TOP + MAP_FIRST) * 8 && y < 200)
    {
        char cc = (unsigned)(x + 6) >> 3;
        char r0 = rowof(y), r1 = rowof(y + PH - 1);
        char *mr;
        for (char r = r0; r <= r1; r++)
        {
            mr = map_row[r];
            if (mr && (char_flags[mr[cc]] & F_COIN))
                collect_coin(cc, r);
        }
        if (char_flags[map_at(cc, r1)] & F_SPIKE)
            hurt();
    }

    // Abgrund
    if (y > 205)
    {
        deaths++;
        zs_abyss++;
        sfx(2, SFX_Fall, 1);
        message(TX_ABYSS, 100);
        player_spawn();
        x = (unsigned)px >> 4;
        y = py >> 4;
    }
    pxp = x;
    pyp = y;

    if (p_inv)
        p_inv--;
}

// ---------------------------------------------------------------- Gegner
static void enemies_reset(void)
{
    for (char i = 0; i < NUM_ENEMIES; i++)
    {
        ex[i] = en_x[i] << 4;
        exp_[i] = en_x[i];
        elo[i] = en_lo[i] << 4;
        ehi[i] = en_hi[i] << 4;
        eslo[i] = en_seg_lo[i] << 4;
        eshi[i] = en_seg_hi[i] << 4;
        estate[i] = EN_WALK;
        etimer[i] = 30 + (i * 17 & 63);
        edir[i] = en_dir[i];
        ehp[i] = en_type[i] == 0 ? 2 : 1;
        ehop[i] = 0;
        ehopv[i] = 0;
        eheart[i] = 0;
        eflash[i] = 0;
    }
}

static void befriend(char i)
{
    estate[i] = EN_FRIEND;
    eheart[i] = 90;
    friends++;
    zs_friends++;
    ehop[i] = 0;
    sfx(0, SFX_Friend, 3);
    static const char *const says[6] = {TX_SAY0, TX_SAY1, TX_SAY2, TX_SAY3, TX_SAY4, TX_SAY5};
    message(says[rand() % 6], 60);
}

static void enemy_walk(char i, int spd, int lo, int hi)
{
    if (edir[i])
    {
        ex[i] += spd;
        if (ex[i] > hi)
        {
            ex[i] = hi;
            edir[i] = 0;
        }
    }
    else
    {
        ex[i] -= spd;
        if (ex[i] < lo)
        {
            ex[i] = lo;
            edir[i] = 1;
        }
    }
}

static void enemies_move(void)
{
    int bxp = bx >> 4, byp = by >> 4;
    for (char i = en_first; i < en_last; i++)
    {
        int x;
        char t = en_type[i];
        char w = en_w[t], h = en_h[t];
        if (eheart[i])
            eheart[i]--;
        if (eflash[i])
            eflash[i]--;
        if (estate[i] == EN_FRIEND)
            continue;

        int lo = elo[i], hi = ehi[i];
        int slo = eslo[i], shi = eshi[i];
        x = exp_[i];
        char spd = en_speed[i];
        int dxp = (pxp + 6) - (x + (w >> 1));
        int near = dxp < 0 ? -dxp : dxp;
        int band = (pyp + PH) - GROUND_Y;
        bool same_band = band > -22 && band < 22;
        if (etimer[i])
            etimer[i]--;

        switch (t)
        {
        case 1: // Fuchs hüpft
            enemy_walk(i, spd, lo, hi);
            if (!etimer[i] && ehop[i] == 0)
            {
                ehopv[i] = -34;
                etimer[i] = 65 + (rand() & 31);
            }
            if (ehopv[i] || ehop[i])
            {
                ehopv[i] += 2;
                int hop = ehop[i] * 16 + ehopv[i];
                if (hop >= 0)
                {
                    ehop[i] = 0;
                    ehopv[i] = 0;
                }
                else
                    ehop[i] = hop / 16;
            }
            break;
        case 2: // Giraffe bemerkt dich und sprintet
            if (estate[i] == EN_WALK)
            {
                enemy_walk(i, spd, lo, hi);
                if (near < 70 && same_band && !etimer[i])
                {
                    estate[i] = EN_ALERT;
                    etimer[i] = 25;
                    edir[i] = dxp > 0;
                }
            }
            else if (estate[i] == EN_ALERT)
            {
                if (!etimer[i])
                {
                    estate[i] = EN_CHARGE;
                    etimer[i] = 38;
                }
            }
            else
            {
                enemy_walk(i, spd * 3 + (spd >> 1), slo, shi);
                if (!etimer[i])
                {
                    estate[i] = EN_WALK;
                    etimer[i] = 90;
                }
            }
            break;
        case 3: // Nilpferd rollt sich ein
            if (estate[i] == EN_WALK)
            {
                enemy_walk(i, spd, lo, hi);
                if (near < 80 && same_band && !etimer[i])
                {
                    estate[i] = EN_CURL;
                    etimer[i] = 18;
                    edir[i] = dxp > 0;
                }
            }
            else if (estate[i] == EN_CURL)
            {
                if (!etimer[i])
                {
                    estate[i] = EN_ROLL;
                    etimer[i] = 75;
                }
            }
            else if (estate[i] == EN_ROLL)
            {
                enemy_walk(i, 26, slo, shi);
                if (!etimer[i])
                {
                    estate[i] = EN_DIZZY;
                    etimer[i] = 65;
                }
            }
            else if (!etimer[i])
            {
                estate[i] = EN_WALK;
                etimer[i] = 100;
            }
            break;
        default:
            enemy_walk(i, spd, lo, hi);
        }

        // Berührung mit Dino Girl
        x = (unsigned)ex[i] >> 4;
        exp_[i] = x;
        int ey = GROUND_Y - h + ehop[i];
        if (pxp < x + w && pxp + PW > x && pyp < ey + h && pyp + PH > ey)
        {
            if (pvy > 12 && pyp + PH < ey + 7)
            {
                bool pound = p_pound;
                befriend(i);
                pvy = pound ? -42 : -35;
                p_pound = false;
                p_jumps = 1;
                sfx(0, SFX_Stomp, 1);
            }
            else
                hurt();
        }
        // Treffer mit dem Stofftier
        if (b_active)
        {
            if (bxp < x + w && bxp + 9 > x && byp < ey + h && byp + 8 > ey)
            {
                b_active = false;
                if (t == 0 && ehp[i] > 1)
                {
                    ehp[i]--;
                    eflash[i] = 18;
                    ex[i] += bvx > 0 ? (4 << 4) : -(4 << 4);
                    message(TX_SAY3, 40);
                    sfx(0, SFX_Stomp, 1);
                }
                else
                    befriend(i);
            }
        }
    }
}

static void bear_move(void)
{
    if (!b_active)
        return;
    bx += bvx;
    by += bvy;
    bvy += 1;
    if (!--b_life || (by >> 4) > 200 || (flags_at((bx >> 4) + 4, (by >> 4) + 4) & F_SOLID))
        b_active = false;
}

// ---------------------------------------------------------------- Rabe
static void raven_arrive(char z)
{
    rv_state = RV_FLY;
    rv_x = cam + 320;
    rv_y = 20;
    rv_tx = sign_x[z - 1] - 6;
    rv_ty = 144 - 18;
    rv_t = 0;
}

static const char *raven_line(void)
{
    static const char *const lines[4] = {TX_RAVEN0, TX_RAVEN1, TX_RAVEN2, TX_RAVEN3};
    if (zs_abyss >= 2)
        return TX_MEM_ABYSS;
    if (zs_coins_missed == 0)
        return TX_MEM_COINS;
    if (zs_friends >= 3)
        return TX_MEM_FRIENDS;
    if (zs_pounds >= 3)
        return TX_MEM_POUNDS;
    if (zs_hurt >= 4)
        return TX_MEM_HURT;
    if (zs_hurt == 0 && zs_frames > 25 * 50)
        return TX_MEM_CLEAN;
    if (zs_frames < 18 * 50)
        return TX_MEM_FAST;
    return lines[rand() & 3];
}

static void raven_move(void)
{
    if (rv_state == RV_FLY)
    {
        rv_t++;
        int dx = rv_tx - rv_x, dy = rv_ty - rv_y;
        if (dx < -2)
            rv_x -= 3;
        else if (dx > 2)
            rv_x += 3;
        else
            rv_x = rv_tx;
        if (dy > 1)
            rv_y += 2;
        else if (dy < -1)
            rv_y -= 2;
        else
            rv_y = rv_ty;
        if (rv_x == rv_tx && rv_y == rv_ty)
        {
            rv_state = RV_SIT;
            sfx(0, SFX_Raven, 2);
            message(raven_line(), 170);
        }
    }
}

// ---------------------------------------------------------------- Zonen
static char coins_in_zone_left(char z)
{
    unsigned a = zone_start[z] >> 3, b = z + 1 < NUM_ZONES ? zone_start[z + 1] >> 3 : MAP_COLS;
    char n = 0;
    for (char i = 0; i < NUM_COINS; i++)
    {
        if (coin_col[i] >= a && coin_col[i] < b)
        {
            char c = map_row[coin_row[i] + MAP_TOP][coin_col[i]];
            if (char_flags[c] & F_COIN)
                n++;
        }
    }
    return n;
}

static void zone_check(void)
{
    zs_frames++;
    char z = zone;
    int x = px >> 4;
    while (z + 1 < NUM_ZONES && x >= (int)zone_start[z + 1])
        z++;
    if (z > zone)
    {
        zs_coins_missed = coins_in_zone_left(zone);
        zone = z;
        if (z > checkpoint_zone)
            checkpoint_zone = z;
        hud_zone();
        raven_arrive(z);
        if (music_on)
            music_start(z);
        zs_abyss = zs_friends = zs_pounds = zs_hurt = 0;
        zs_frames = 0;
    }
}

// ---------------------------------------------------------------- Darstellung
// Zu zeichnende Figuren sammeln, dann auf die acht Hardware-Sprites verteilen.
// Jede Figur besteht aus Farbebene (ptr) und Konturebene (ptr + 1). Dino Girl bekommt die Kontur
// immer, alle anderen nur, solange Sprites frei sind.
#define MAX_ITEMS 10
char it_ptr[MAX_ITEMS], it_col[MAX_ITEMS], it_ov[MAX_ITEMS];
int  it_x[MAX_ITEMS], it_y[MAX_ITEMS];
char it_n;

static void item(char ptr, char color, int x, int y, char ov)
{
    if (it_n >= MAX_ITEMS || y < 30 || y > 250 || x < -23 || x > 343)
        return;
    it_ptr[it_n] = ptr;
    it_col[it_n] = color;
    it_x[it_n] = x;
    it_y[it_n] = y;
    it_ov[it_n] = ov;
    it_n++;
}

static void slot(char ptr, char color, int x, char y, bool multi)
{
    char n = spr_n++;
    x &= 511;   // links aus dem Bild: 504-511 liegen beim PAL-VIC links vor Spalte 0
    sh_ptr[n] = ptr;
    sh_col[n] = color;
    sh_xl[n] = x & 255;
    sh_y[n] = y;
    char bit = 1 << n;
    sh_enable |= bit;
    if (x & 256)
        sh_msb |= bit;
    if (multi)
        sh_multi |= bit;
}

static void items_to_sprites(void)
{
    char base = it_n > 8 ? 8 : it_n;
    char forced = 0;
    for (char i = 0; i < base; i++)
        if (it_ov[i] == 2)
            forced++;
    signed char extra = 8 - base - forced;
    for (char i = 0; i < base && spr_n < 8; i++)
    {
        bool ov = it_ov[i] == 2 || (it_ov[i] == 1 && extra > 0);
        if (ov && spr_n < 7)
        {
            if (it_ov[i] == 1)
                extra--;
            slot(it_ptr[i] + 1, C_BLACK, it_x[i], it_y[i], false);
        }
        slot(it_ptr[i], it_col[i], it_x[i], it_y[i], true);
    }
}

static void build_sprites(void)
{
    spr_n = 0;
    sh_enable = 0;
    sh_msb = 0;
    sh_multi = 0;
    it_n = 0;

    int sx = 31 - (int)cam;

    // Dino Girl
    {
        char f;
        if (p_pound)
            f = 4;
        else if (!p_grounded)
            f = 3;
        else if (pvx > 4 || pvx < -4)
        {
            anim_t++;
            f = (anim_t & 8) ? 1 : 2;
        }
        else
            f = 0;
        if (!(p_inv & 4))
            item(SPR_DINO + ((f * 2 + p_face) << 1), C_GREEN, sx + pxp - 6, 50 + pyp - 3, 2);
    }

    // Gegner
    for (char i = en_first; i < en_last; i++)
    {
        int x = sx + exp_[i];
        if (x < -24 || x > 344)
            continue;
        char t = en_type[i];
        char f = 0, d = edir[i] ^ 1;
        if (estate[i] == EN_FRIEND)
            f = 2;
        else if (estate[i] != EN_ALERT && estate[i] != EN_DIZZY && estate[i] != EN_CURL && ((frames >> 3) & 1))
            f = 1;
        char col = en_color[t];
        if (eflash[i] & 2)
            col = C_WHITE;
        int ey = GROUND_Y - en_h[t] + ehop[i];
        item(en_spr[t] + ((f * 2 + d) << 1), col, x - ((24 - en_w[t]) >> 1), 50 + ey + en_h[t] - 21, 1);
    }

    // Rabe
    if (rv_state != RV_OFF)
    {
        int x = sx + rv_x;
        if (rv_state == RV_SIT && (x < -24 || x > 360))
            rv_state = RV_OFF;
        else
        {
            char f = rv_state == RV_SIT ? 2 : ((rv_t & 8) ? 0 : 1);
            item(SPR_RAVEN + (f << 1), C_RED, x, 50 + rv_y, 1);
        }
    }

    // Stofftier
    if (b_active)
        item(SPR_PLUSH, C_LGREY, sx + (bx >> 4) - 2, 50 + (by >> 4) - 7, 1);

    // Herzchen
    for (char i = en_first; i < en_last; i++)
    {
        if (eheart[i])
        {
            int x = sx + exp_[i];
            int ey = GROUND_Y - en_h[en_type[i]] + ehop[i];
            item(SPR_HEART, C_LRED, x - 2, 50 + ey - 14 - ((90 - eheart[i]) >> 3), 0);
        }
    }

    items_to_sprites();
}

static void commit_frame(void)
{
    // Feinscroll für das nächste Bild
    rirq_data(&irq_play, 1, VIC_CTRL2_MCM | next_xs);

    for (char i = 0; i < 8; i++)
    {
        if (sh_enable & (1 << i))
        {
            vic.spr_pos[i].x = sh_xl[i];
            vic.spr_pos[i].y = sh_y[i];
            vic.spr_color[i] = sh_col[i];
            SprPtr[i] = sh_ptr[i];
        }
    }
    vic.spr_msbx = sh_msb;
    vic.spr_multi = sh_multi;
    vic.spr_enable = sh_enable;
}

static void animate(void)
{
    // Münzen drehen sich
    if ((frames & 7) == 0)
    {
        char fr = (frames >> 3) & 3;
        for (char i = 0; i < NUM_COIN_ANIM; i++)
        {
            const char *src = coin_anim_data + (i * 4 + fr) * 8;
            char *dst = TileFont + coin_anim_char[i] * 8;
            for (char j = 0; j < 8; j++)
                dst[j] = src[j];
        }
    }
    // Sterne funkeln
    if ((frames & 3) == 0)
    {
        char p = rand() & 127;
        p += p >> 2;
        char *s = Screen + 40 + p;
        if (s[0] >= 64 && !(msg_timer && p < 40))
        {
            static const char tw[4] = {C_WHITE, C_LGREY, C_GREY, C_YELLOW};
            char c = tw[rand() & 3];
            Color[40 + p] = c;
            stars_col[p] = c;
        }
    }
    if (msg_timer && !--msg_timer)
        restore_stars(1);
}

// ---------------------------------------------------------------- Bildschirmaufbau
static void sky_init(void)
{
    srand(42);
    for (unsigned i = 0; i < 200; i++)
    {
        stars_row[i] = 32;
        stars_col[i] = C_WHITE;
    }
    for (char i = 0; i < 26; i++)
    {
        unsigned p = rand() % 160;
        stars_row[p] = 64 + (rand() % 3 == 0 ? 1 : 0);
        stars_col[p] = (rand() & 1) ? C_WHITE : C_LGREY;
    }
    stars_row[4] = 66;
    // Mond
    stars_row[40 + 33] = 67;
    stars_row[80 + 33] = 68;
    stars_col[40 + 33] = C_YELLOW;
    stars_col[80 + 33] = C_YELLOW;
    for (char r = 1; r < 6; r++)
        restore_stars(r);
}

static void screen_init(void)
{
    memset(Screen, 32, 40);
    memset(Color, C_WHITE, 40);
    sky_init();
    memset(Color + 40 * MAP_TOP, 8 + C_YELLOW, 40 * (25 - MAP_TOP));
}

static void hud_init(void)
{
    memset(Screen, 32, 40);
    hud_hearts();
    hud_coins();
    hud_zone();
    hud_time();
}

// ---------------------------------------------------------------- Spielablauf
static void level_reset(void)
{
    memcpy(level_map, level_map_init, sizeof(level_map));
    map_rows_init();
    enemies_reset();
    zone = checkpoint_zone = 0;
    coins_got = friends = deaths = 0;
    run_frames = 0;
    t_sub = t_sec = t_min = 0;
    zs_abyss = zs_friends = zs_pounds = zs_hurt = 0;
    zs_frames = 0;
    rv_state = RV_OFF;
    msg_timer = 0;
    msg_pending = 0;
    en_first = en_last = 0;
    told_double = false;
    player_spawn();
}

static void camera_update(void)
{
    int target = pxp - 120;
    if (target < 0)
        target = 0;
    if (target > WORLD_W - 304)
        target = WORLD_W - 304;
    cam = target;
    next_xs = 7 - (cam & 7);
    // Sichtfenster der Gegner (nach Startposition sortiert)
    int lo = (int)cam - 90, hi = (int)cam + 400;
    while (en_first > 0 && (int)en_x[en_first - 1] >= lo)
        en_first--;
    while (en_first < NUM_ENEMIES && (int)en_x[en_first] < lo)
        en_first++;
    if (en_last < en_first)
        en_last = en_first;
    while (en_last > en_first && (int)en_x[en_last - 1] > hi)
        en_last--;
    while (en_last < NUM_ENEMIES && (int)en_x[en_last] <= hi)
        en_last++;
}

// Ein Bild: am Bildende Sprites und Feinscroll festschreiben, dann die Karte vor dem
// Rasterstrahl neu aufbauen (fertig, bevor er oben wieder ins Spielfeld kommt)
static void frame_sync(void)
{
    char col = cam >> 3;
    wait_frame();
    commit_frame();
    if (col != shown_col)
    {
        draw_map(col);
        shown_col = col;
    }
    else if (msg_pending)
    {
        message_show(msg_pending, msg_pending_t);
        msg_pending = 0;
    }
    sidfx_loop();
    frames++;
    animate();
}

static bool fire_pressed(void)
{
#ifdef AUTOPLAY
    static char n;
    return ++n > 100;
#endif
    read_joy();
    bool any = joyb[0] || kb_start;
    bool f = any && !fire_held;
    fire_held = any;
    return f;
}

static void title_screen(void)
{
    level_reset();
    cam = 0;
    next_xs = 7;
    shown_col = 0xffff;
    screen_init();
    clear_row(0);
    put_center(0, TX_T_TITLE1, C_LGREEN);
    for (char r = 1; r < 6; r++)
        restore_stars(r);
    clear_row(2);
    put_center(2, TX_T_CHAPTER, C_LBLUE);
    static const char *const help[5] = {TX_T_PRESS, TX_T_HELP1, TX_T_HELP2, TX_T_HELP3, TX_T_HELP4};
    px = 40 << 4;
    py = (GROUND_Y - PH) << 4;
    pxp = 40;
    pyp = GROUND_Y - PH;
    p_grounded = true;
    p_face = 0;
    pvx = 0;
    unsigned t = 0;
    fire_held = true;
    music_start(0);
    rv_state = RV_SIT;
    rv_x = 92;
    rv_y = GROUND_Y - 18 - 1;
    for (;;)
    {
        build_sprites();
        frame_sync();
        t++;
        if ((t & 127) == 1)
        {
            char h = (t >> 7) & 1 ? 1 + ((t >> 8) & 3) : 0;
            clear_row(4);
            put_center(4, help[h], h ? C_GREY : C_WHITE);
        }
        if (fire_pressed())
            break;
    }
    rv_state = RV_OFF;
}

static void win_screen(void)
{
    vic.spr_enable = 0;
    music_start(255);
    sfx(0, SFX_Friend, 3);
    for (char r = 1; r < 6; r++)
        clear_row(r);
    clear_row(0);
    put_center(0, TX_W_EYEBROW, C_YELLOW);
    put_center(1, TX_W_TITLE, C_LGREEN);
    put_center(2, TX_W_TEXT1, C_WHITE);
    put_center(3, TX_W_TEXT2, C_WHITE);
    put_text(5, 6, TX_W_COINS, C_YELLOW);
    put_num(5, 13, coins_got, 2, C_YELLOW);
    put_text(5, 17, TX_W_FRIENDS, C_LRED);
    put_num(5, 25, friends, 2, C_LRED);
    put_text(5, 29, TX_W_TIME, C_GREY);
    put_num(5, 34, t_min, 1, C_GREY);
    Screen[40 * 5 + 35] = ':';
    put_num(5, 36, t_sec, 2, C_GREY);
    fire_held = true;
    unsigned t = 0;
    for (;;)
    {
        wait_frame();
        sidfx_loop();
        t++;
        if (t > 50 && fire_pressed())
            break;
    }
}



static void pause_game(void)
{
    char song = mu_song;
    music_start(255);
    vic.spr_enable = 0;
    message_show(TX_PAUSE, 0);
    // erst loslassen, dann wieder drücken
    do
    {
        wait_frame();
        read_joy();
    } while (kb_pause);
    do
    {
        wait_frame();
        read_joy();
    } while (!kb_pause && !joyb[0]);
    do
    {
        wait_frame();
        read_joy();
    } while (kb_pause || joyb[0]);
    pause_held = false;
    fire_held = true;
    restore_stars(1);
    vic.spr_enable = sh_enable;
    if (song != 255)
        music_start(song);
}

static void game(void)
{
    level_reset();
    screen_init();
    hud_init();
    camera_update();
    shown_col = 0xffff;
    for (;;)
    {
#ifdef PROFILE
#define RL() (vic.raster | ((vic.ctrl1 & 0x80) << 1))
#define SEC(k, call) { unsigned a_ = RL(); call; unsigned b_ = RL(); unsigned d_ = b_ >= a_ ? b_ - a_ : b_ + 312 - a_; if (d_ > secmax[k]) secmax[k] = d_; secsum[k] += d_; }
        static unsigned secmax[4], secsum[4], sc;
        SEC(0, player_move());
        bear_move();
        camera_update();
        SEC(1, enemies_move());
        raven_move();
        zone_check();
        SEC(2, build_sprites());
        SEC(3, time_tick());
        if (++sc == 100) { for (char k = 0; k < 4; k++) { put_num(2, 2 + k * 5, secmax[k], 3, C_WHITE); put_num(3, 2 + k * 5, secsum[k] / 10, 3, C_YELLOW); secmax[k] = 0; secsum[k] = 0; } sc = 0; }
#else
        player_move();
        bear_move();
        camera_update();
        enemies_move();
        raven_move();
        zone_check();
        build_sprites();
        time_tick();
#endif
        if (kb_pause && !pause_held)
            pause_game();
        pause_held = kb_pause;
        if (kb_music && !music_held)
        {
            music_on = !music_on;
            music_start(music_on ? zone : 255);
        }
        music_held = kb_music;
#ifdef PROFILE
        {
            static unsigned worst, cnt, start;
            unsigned r = vic.raster | ((vic.ctrl1 & 0x80) << 1);
            unsigned d = r >= start ? r - start : r + 312 - start;
            if (d > worst) worst = d;
            if (++cnt == 100) { put_num(1, 30, worst, 3, C_YELLOW); worst = 0; cnt = 0; }
            frame_sync();
            start = vic.raster | ((vic.ctrl1 & 0x80) << 1);
            put_num(1, 34, start, 3, C_WHITE);
            static char lastv, drops;
            char dv = vframes - lastv;
            lastv = vframes;
            if (dv > 1) drops += dv - 1;
            put_num(3, 30, drops, 3, C_LRED);
        }
#else
        frame_sync();
#endif
        if (pxp > GOAL_X)
            break;
    }
    win_screen();
}

// ---------------------------------------------------------------- Start
int main(void)
{
    cia_init();
    mmap_trampoline();

    mmap_set(MMAP_RAM);
    memcpy(TileFont, tile_chars, 2048);
    memcpy(TextFont, text_font, 2048);
    memcpy((char *)0xc000, sprite_blob_C000, SPRBLOB_C000_LEN);
    memcpy((char *)0xd000, sprite_blob_D000, SPRBLOB_D000_LEN);
    mmap_set(MMAP_NO_ROM);

    vic.color_border = C_BLACK;
    vic_setmode(VICM_TEXT_MC, Screen, TileFont);
    vic.color_back = C_BLUE;
    vic.color_back1 = C_BLACK;
    vic.color_back2 = C_BROWN;
    vic.spr_mcolor0 = C_DGREY;
    vic.spr_mcolor1 = C_WHITE;
    vic.spr_multi = 0xff;
    vic.spr_expand_x = 0;
    vic.spr_expand_y = 0;
    vic.spr_priority = 0;
    vic.spr_enable = 0;

    rirq_init(true);

    // Zeile 0: HUD in Textschrift, schwarzer Grund
    rirq_build(&irq_hud, 4);
    rirq_write(&irq_hud, 0, &vic.memptr, MEM_TEXT);
    rirq_write(&irq_hud, 1, &vic.ctrl2, 0);
    rirq_write(&irq_hud, 2, &vic.color_back, C_BLACK);
    rirq_call(&irq_hud, 3, frame_irq);
    rirq_set(0, 250, &irq_hud);

    // Zeilen 1-5: fester Sternenhimmel
    rirq_build(&irq_sky, 1);
    rirq_write(&irq_sky, 0, &vic.color_back, C_BLUE);
    rirq_set(1, 57, &irq_sky);

    // ab Zeile 6: scrollendes Spielfeld in Multicolor
    rirq_build(&irq_play, 2);
    rirq_write(&irq_play, 0, &vic.memptr, MEM_TILES);
    rirq_write(&irq_play, 1, &vic.ctrl2, VIC_CTRL2_MCM | 7);
    rirq_set(2, 97, &irq_play);

    rirq_sort();
    rirq_start();

    sidfx_init();
    sid.fmodevol = 15;

    for (;;)
    {
        title_screen();
        game();
    }
    return 0;
}
