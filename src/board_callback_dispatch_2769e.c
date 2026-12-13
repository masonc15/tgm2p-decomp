/* rom: 0x2769e len: 0x4a func: f_2769e context-rom: 0x27310 callback-tails: 1 flags: -macsave=1 -optimize=1 -speed */
/* Board tile queue, clipped tile writer and callback dispatcher.
 * The dispatcher and the final literal pool have a separate tail proof. */
struct field {
    char pad0[6];
    short w6;
    char pad8[24 - 8];
    short a24[11];
    char pad46[2];
    void (*cb48)(struct field *);
    void (*cb52)(struct field *);
    char pad56[0xe50 - 56];
};

struct rec104 {
    char pad0[4];
    long *l4[2];
    char pad12[24 - 12];
    long l24[2];
    char pad32[76 - 32];
    long l76, l80;
    short w84;
    char pad86[104 - 86];
};

struct board_tile;
struct cell {
    void (*fn)(long, unsigned long, struct board_tile *, long, long);
    long a4, a8, a12, a16, a20;
};
extern struct field g_60ad6a0[4];
extern struct rec104 g_60ad228[11];
extern struct cell g_60b0fe0[2][20];
extern short g_60b13a4;
extern short g_60b13a0[2];

struct board_tile {
    short x, y;
    unsigned char height, pad5, width, pad7, palette, attr;
    unsigned short tile;
};
void f_274c0(short, long, short, struct board_tile *, long, long);
void f_27310(long, unsigned long, struct board_tile *, long, long);

void f_27310(long i, unsigned long packed, struct board_tile *p, long a, long b)
{
    f_274c0((short)i, (short)(packed >> 16), (short)packed, p, a, b);
}

void f_2733a(short i, long p, long a, long b)
{
    struct field *f = &g_60ad6a0[i];
    register short k;
    struct rec104 *record;
    long cur;
    short zero;

    if (f->a24[f->w6] < 0)
        return;
    cur = f->w6;
    record = &g_60ad228[f->a24[(short)cur]];
    k = record->w84;
    f_274c0(i, cur, k, (struct board_tile *)p, a, b);
    zero = (k == 0);
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].fn = f_27310;
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].a4 = i;
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].a8 = ((unsigned long)f->w6 << 16) | zero;
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].a12 = p;
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].a16 = a;
    g_60b0fe0[g_60b13a4][g_60b13a0[g_60b13a4]].a20 = b;
    g_60b13a0[g_60b13a4]++;
}

void f_274c0(short i, long pos, short k, struct board_tile *p, long a, long b)
{
    struct rec104 *rec;
    long *dest;
    short count, xx, yy, x, y;
    long raw;
    struct board_tile *it;
    int n;
    long clip;
    unsigned long tile;

    if (g_60ad6a0[i].a24[(short)pos] < 0)
        return;
    rec = &g_60ad228[g_60ad6a0[i].a24[(short)pos]];
    it = p;
    count = (unsigned short)it->y >> 10;
    a -= rec->l76;
    b -= rec->l80;
    a /= 16;
    b /= 16;
    dest = rec->l4[k];

    /* Decode the signed ten-bit coordinates before dividing by 16. */
    for (n = 0; n < count; n++, it++) {
        x = ((raw = it->x) & 0x200) ? raw | 0xfc00 : raw & 0x3ff;
        y = ((raw = it->y) & 0x200) ? raw | 0xfc00 : raw & 0x3ff;
        x /= 16;
        y /= 16;
        tile = ((unsigned long)(it->attr & 15) << 16) | it->tile;
        /* Both limits are inclusive. The tile number advances even
         * when clipping prevents a write to the wrapping buffer. */
        for (yy = 0; yy <= (it->height & 15); yy++) {
            for (xx = 0; xx <= (it->width & 15); xx++) {
                /* SHC hoists the row sum while keeping the masked index here. */
                short px = (short)a + yy + x;
                short py = (short)b + xx + y;
                if (px >= (clip = rec->l24[k] >> 4) && px < clip + 16) {
                    long *at = dest + ((px & 15) << 5) + (py & 31);
                    *at = ((unsigned long)it->palette << 24) | tile;
                }
                tile++;
            }
        }
    }
}

void f_2769e(short i)
{
    struct field *f = &g_60ad6a0[i];
    if (f->cb48) {
        f->cb48(f);
        f->cb48 = 0;
    } else if (f->cb52) {
        f->cb52(f);
    }
}
