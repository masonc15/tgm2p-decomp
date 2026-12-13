/* rom: 0x2657c len: 0x1344 func: f_2657c flags: -macsave=1 -optimize=1 -speed */
/* Board scrolling, strip writers, redraw, tile queue, callbacks and cache.
 * See docs/research/2026-12-13-board-scroll.md.
 */
struct field {
	short w0;
	short w2;
	short w4;
	short w6;
	short w8;
	short w10;
	short w12;
	short w14;
	short w16;
	char pad18[2];
	long l20;
	short a24[11];
	char pad46[2];
	void (*cb48)();
	void (*cb52)();
	short a56[4];
	long l64;
	long l68;
	short w72;
	char pad74[2];
	long l76;
	long x80[224];
	long x976[224];
	char pad1872[0xe50 - 1872];
};
struct anim {
	long flags;
	short w4;
	short w6;
};
struct animent {
	struct anim *a;
	long n;
};
struct rec104 {
	short w0;
	char pad2[2];
	long *l4[2];
	short w12[2];
	struct animent *ae;
	long l20;
	long l24[2];
	long l32[2];
	long l40[2];
	short w48[2];
	short w52[2];
	short w56[2];
	short w60[2];
	short w64[2];
	short w68;
	short w70[2];
	short w74;
	long l76;
	long l80;
	short w84;
	short w86;
	short w88;
	short w90[2];
	char pad94[2];
	long l96;
	long l100;
};
struct board_tile;
struct cell {
	void (*fn)(long, unsigned long, struct board_tile *, long, long);
	long a4, a8, a12, a16, a20;
};
struct qent {
	long fn;
	long pad[3];
};
extern struct field g_60ad6a0[4];
extern long f_f928(int);
struct vm {
    char pad0[0x52];
    short player;
    char pad54[0x80 - 0x54];
    long regs[32];
};
extern struct vm *g_606005c;
extern short g_60b13b0, g_60b13b2, g_60b13ae;
struct tsk {
	char pad0[8];
	short w8;
	char pad10[6];
	short w16;
};
#define REC(i) ((struct field *)((char *)g_60ad6a0 + (short)((i) * (short)sizeof(struct field))))
extern struct rec104 g_60ad228[11];
/* Bank column: rec104 base 0x060ad228 + w84 offset 0x54. */
extern char g_60ad27c[];
extern struct cell g_60b0fe0[2][20];
extern short g_60b13a4;
extern short g_60b13a0[2];
extern unsigned short g_6060000;
extern unsigned short g_606434c;
extern struct qent g_6064350[];
short f_26098(void);

struct animent *f_2722c(short, short, short *, short *);
void f_26ff0(short, short, short);
void f_26f64(short, int);
void f_26faa(long, long, long, long);
void f_26e18(short, struct animent *, struct rec104 *, short, short, short, short, short);
void f_26cb0(short, struct rec104 *, short, short, short);

/* Update the exposed rows and columns for the selected scroll bank. */
void f_2657c(long i)
{
    struct field *f;
    struct rec104 *l;
    struct animent *ae;
    short w6, k;
    short px, row, remain, x;
    unsigned long n, n16;

    w6 = (f = REC(i))->w6;
    if (f->a24[w6] < 0)
        return;
    l = (struct rec104 *)((char *)g_60ad228 + (short)(f->a24[w6] * 104));
    k = l->w84;
    px = (-l->l24[k] >> 4) + (-l->l76 >> 4);
    x = -l->l24[k] >> 4;
    n = f->w16 ? 28 : 20;
    /* Inactive use keeps the local column in R8 across row writes. */
    if (0) x = x + px;
    if (n > 30)
        n = 30;

    /* Apply single-row requests before consuming the vertical delta. */
    if (l->w74 && l->w70[k] == -1) {
        long py = (-l->l32[k] - 16) >> 4;
        short y = ((-l->l40[k] - 16) >> 4) + (-l->l80 >> 4);
        ae = f_2722c(i, y, &row, &remain);
        f_26e18(i, ae, l, k, px, row, py, x);
        l->w60[k] += 16;
    } else if (0) {
        /* Keep the field pointer in a call-crossing lifetime on this
         * inactive path. The first row's py can reuse its stack slot. */
        if (f_26098() && f && f->w16 && f->w6)
            return;
    }
    n16 = n << 4;
    if (l->w74 && l->w70[k] == 1) {
        unsigned long py = (-l->l32[k] + n16) >> 4;
        short y = ((-l->l40[k] + n16) >> 4) + (-l->l80 >> 4);
        ae = f_2722c(i, y, &row, &remain);
        f_26e18(i, ae, l, k, px, row, py, x);
        l->w60[k] -= 16;
    }
    if (l->w90[k] == 1) {
        unsigned long py = (-l->l32[k] + l->l40[k] + n16) >> 4;
        short y;
        /* Inactive call makes SHC reload the height for the lookup. */
        if (0) f_26098();
        y = (n16 >> 4) + (-l->l80 >> 4);
        ae = f_2722c(i, y, &row, &remain);
        f_26e18(i, ae, l, k, px, row, py, x);
        l->w90[k] = 0;
    }
    if (l->w90[k] == -1) {
        long py = (l->l40[k] - l->l32[k] - 16) >> 4;
        short y = (-l->l80 >> 4) - 1;
        ae = f_2722c(i, y, &row, &remain);
        f_26e18(i, ae, l, k, px, row, py, x);
        l->w90[k] = 0;
    }

    if (l->w60[k] < 0) {
        if ((l->w60[k] >> 4) < -20) {
            f_26ff0(i, w6, k);
        } else {
            short px2, x2, c;
            unsigned long py, y;
            px2 = (-l->l24[k] >> 4) + (-l->l76 >> 4);
            x2 = -l->l24[k] >> 4;
            py = (-l->l32[k] + n16 + l->w60[k] + 16) >> 4;
            y = ((-l->l40[k] + n16 + l->w60[k] + 16) >> 4) + (-l->l80 >> 4);
            for (c = l->w60[k] >> 4; c < 0; c++, y++, py++) {
                ae = f_2722c(i, y, &row, &remain);
                f_26e18(i, ae, l, k, px2, row, py, x2);
            }
        }
        l->w60[k] %= 16;
    }
    if (l->w60[k] > 0) {
        if ((l->w60[k] >> 4) > 20) {
            f_26ff0(i, w6, k);
        } else {
            short px2, x2, c;
            long py, y;
            px2 = (-l->l24[k] >> 4) + (-l->l76 >> 4);
            x2 = -l->l24[k] >> 4;
            py = ((-l->l32[k] + l->w60[k]) >> 4) - 2;
            y = ((-l->l40[k] + l->w60[k]) >> 4) + (-l->l80 >> 4) - 2;
            for (c = l->w60[k] >> 4; c > 0; c = c - 1, py--, y--) {
                ae = f_2722c(i, y, &row, &remain);
                f_26e18(i, ae, l, k, px2, row, py, x2);
            }
        }
        l->w60[k] %= 16;
    }

    /* The column loops divide toward zero for their iteration counts.
     * Their redraw cutoffs use arithmetic shifts. */
    if (l->w68 && l->w64[k] == -1) {
        short cx, cc;
        cx = (short)((-l->l24[k] >> 4) + (-l->l76 >> 4)) - 1;
        cc = -l->l24[k] >> 4;
        cc -= 1;
        f_26cb0(i, l, k, cx, cc);
        l->w56[k] += 16;
    }
    if (l->w68 && l->w64[k] == 1) {
        short cx, cc;
        cx = (short)(((-l->l24[k] + 224) >> 4) + (-l->l76 >> 4));
        cc = (-l->l24[k] + 224) >> 4;
        f_26cb0(i, l, k, cx, cc);
        l->w56[k] -= 16;
    }
    if (l->w56[k] < 0) {
        if ((l->w56[k] >> 4) < -14) {
            f_26ff0(i, w6, k);
        } else {
            short cx, cc, c;
            cx = (short)(((-l->l24[k] + l->w56[k] + 224) >> 4) + (-l->l76 >> 4)) + 1;
            cc = (short)((-l->l24[k] + l->w56[k] + 224) >> 4) + 1;
            for (c = l->w56[k] / 16; c < 0; c++, cx++, cc++)
                f_26cb0(i, l, k, cx, cc);
        }
        l->w56[k] %= 16;
    }
    if (l->w56[k] > 0) {
        if ((l->w56[k] >> 4) > 14) {
            f_26ff0(i, w6, k);
        } else {
            short c, cx, cc;
            cx = (short)(((-l->l24[k] + l->w56[k]) >> 4) + (-l->l76 >> 4)) - 2;
            cc = (short)((-l->l24[k] + l->w56[k]) >> 4) - 2;
            for (c = l->w56[k] / 16; c > 0; c = c - 1, cx--, cc = cc - 1)
                f_26cb0(i, l, k, cx, cc);
        }
        l->w56[k] %= 16;
    }
}

/* Write one wrapping column, including two rows on each side. */
void f_26cb0(short i, struct rec104 *l, short k, short px, short x)
{
    short row, remain;
    struct animent *ae;
    register long n;
    long sy, y, count, ix;
    long *dest, *base;

    l->w86 = 1;
    sy = (-l->l32[k] - 32) >> 4;
    y = ((-l->l40[k] - 32) >> 4) + (-l->l80 >> 4);
    count = g_60ad6a0[i].w16 ? 28 : 20;
    if (count > 28) count = 28;
    base = l->l4[k];
    dest = base + ((x & 15) << 5);

    for (n = -2; n < count + 2; n++, sy++, y++) {
        ae = f_2722c(i, y, &row, &remain);
        if (ae->a->flags & 0x100000) {
            unsigned long *data = (unsigned long *)(ae->a + 1);
            long *out;
            data += row * (long)ae->a->w4;
            ix = (long)px % ae->a->w4;
            if (ix < 0) ix += ae->a->w4;
            data += ix;
            out = dest + (sy & 31);
            *out = *data;
        } else {
            unsigned short *data = (unsigned short *)(ae->a + 1);
            long *out;
            data += row * (long)ae->a->w4;
            ix = (long)px % ae->a->w4;
            if (ix < 0) ix += ae->a->w4;
            data += ix;
            out = dest + (sy & 31);
            *out = ae->a->flags | *data;
        }
    }
}

/* Write one wrapping row, including a tile on each side. */
void f_26e18(short i, struct animent *ae, struct rec104 *l, short k,
             short px, short row, short py, short x)
{
    short count;
    long n, sx, ix, dx;
    long x0, cx;
    long *dest;
    long *base;
    long off;

    l->w86 = 1;
    base = l->l4[k];
    off = py;
    off &= 31;
    count = g_60ad6a0[i].w16 ? 16 : 14;
    if (count > 14) count = 14;
    dest = base + off;
    /* Inert SHC hint. Place the column mask before the x loads. */
    if (0) count = 15;
    x0 = x - 1;
    sx = px - 1;

    if (ae->a->flags & 0x100000) {
        unsigned long *data = (unsigned long *)(ae->a + 1);
        data += row * ae->a->w4;
        cx = sx;
        dx = x0;
        for (n = -1; n < count + 1; n = n + 1, dx = dx + 1, cx = cx + 1) {
            unsigned long *p = data;
            long *out;
            ix = cx % ae->a->w4;
            if (ix < 0) ix += ae->a->w4;
            p += ix;
            out = dest + (dx & 15) * 32;
            *out = *p;
        }
        /* Inert SHC hint. Keep the wide loop index separate from dx. */
        if (0) {
            if (dx) return;
        }
    } else {
        unsigned short *data = (unsigned short *)(ae->a + 1) + row * ae->a->w4;
        cx = sx;
        for (n = -1; n < count + 1; n++, x0++, cx = cx + 1) {
            unsigned short *p = data;
            long *out;
            ix = cx % ae->a->w4;
            if (ix < 0) ix += ae->a->w4;
            p += ix;
            out = dest + (x0 & 15) * 32;
            *out = ae->a->flags | *p;
        }
    }
}

void f_26f64(short i, int unused_mode)
{
    register short cur = g_60ad6a0[i].w6;
    short id = g_60ad6a0[i].a24[cur];
    if (id >= 0) {
        register long offset = (short)(id * (short)sizeof(struct rec104));
        f_26ff0(i, cur, *(short *)&g_60ad27c[offset]);
    }
}

void f_26faa(long i, long cur, long k, long flag)
{
    if (flag) {
        g_60b13ae = 1;
        f_26ff0(i, cur, k);
        g_60b13ae = 0;
    } else f_26ff0(i, cur, k);
}

/* Wrap the destination on both axes. Each strip supplies its own width
 * and either complete 32-bit entries or 16-bit entries with shared flags. */
void f_26ff0(short i, short cur, short k)
{
    struct field *f;
    struct rec104 *l;
    struct animent *ae;
    short row, remain;
    long sx, sy, px, py, ix, dx;
    register long xx, yy;
    long *dest;
    int redraw;
    long x, rows, cols;

    cols = 16;
    rows = 32;
    remain = 0;
    f = REC(i);
    if (f->a24[cur] == -1) return;
    l = (struct rec104 *)((char *)g_60ad228 + (short)(f->a24[cur] * 104));
    redraw = l->w86 = 1;
    sx = (-l->l24[k] - 16) >> 4;
    sy = (-l->l32[k] - 16) >> 4;
    row = 0;
    x = l->l24[k];
    x = -x;
    x = (x - 16) >> 4;
    x = x + (-l->l76 >> 4);
    py = ((-l->l40[k] - 16) >> 4) + (-l->l80 >> 4);
    yy = 0;
    x = (short)x;
    px = x;

    if (redraw) {
        for (; yy < rows; yy++, py++) {
            dest = l->l4[k] + ((sy + yy) & 31);
            ae = f_2722c(i, py, &row, &remain);
            if (ae->a->flags & 0x100000) {
                register unsigned long *data;
                data = (unsigned long *)(ae->a + 1) + row * ae->a->w4;
                xx = 0;
                ix = sx;
                dx = px;
                do {
                    long *out;
                    register long cx = dx % ae->a->w4;
                    if (cx < 0) cx += ae->a->w4;
                    out = dest + (ix & 15) * 32;
                    *out = data[cx];
                    xx++; ix++; dx++;
                } while (xx < cols);
            } else {
                register unsigned short *data;
                data = (unsigned short *)(ae->a + 1) + row * ae->a->w4;
                xx = 0;
                ix = sx;
                dx = px;
                do {
                    long *out;
                    register long cx = dx % ae->a->w4;
                    if (cx < 0) cx += ae->a->w4;
                    out = dest + (ix & 15) * 32;
                    *out = ae->a->flags | data[cx];
                    xx++; ix++; dx++;
                } while (xx < cols);
            }
        }
    }

    /* Inert SHC allocation hint. Keep sx at sp+24 and py at sp+28. */
    if (0) {
        if (sx < 0) return;
    }
    l->w56[k] %= 16;
    l->w60[k] %= 16;
}

/* Find the strip entry for y, wrapping negative rows as needed. */
struct animent *f_2722c(short i, short y, short *row, short *remain)
{
    struct field *f = REC(i);
    struct rec104 *l;
    struct animent *ae, *first;
    unsigned short id;
    i = f->w6;
    id = f->a24[(unsigned short)i];
    /* The compiler zero-extends this ID before the signed test. */
    if ((long)id < 0) return 0;
    l = (struct rec104 *)((char *)g_60ad228 + (short)(id * 104));
    ae = l->ae;
    first = ae;
    if (!ae->a) return ae;

    *row = y;
    while (*row < 0) {
        if (l->l96) {
            *row += l->l100;
            ae = (struct animent *)l->l96;
            first = ae;
        } else *row += l->l20;
    }
next_entry:
    if (ae->a->w6 * ae->n > *row) {
        *remain = ae->a->w6 - *row - 1;
        *row %= ae->a->w6;
    } else {
        *row -= ae->a->w6 * (short)ae->n;
        ae++;
        if (!ae->a) {
            if (l->l96) ae = (struct animent *)l->l96;
            else ae = first;
        }
        goto next_entry;
    }
    return ae;
}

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

void f_276e8(short i, register int a, short b)
{
	a = (short)a;
	if (a == 0)
		g_60ad6a0[i].cb48 = 0;
	else
		g_60ad6a0[i].cb48 = (void (*)())f_f928(a);
	{
		int second = b;
		if (second == 0)
			g_60ad6a0[i].cb52 = 0;
		else
			g_60ad6a0[i].cb52 = (void (*)())f_f928(second);
	}
}

void f_2774a(short i, short v)
{
	g_60ad6a0[i].w2 = v;
}

void f_2775c(short i, short v)
{
	g_60ad6a0[i].w10 = v;
}

void f_2776e(short i, short v)
{
	g_60ad6a0[i].w6 = v;
}

void f_27780(short i, short v)
{
	g_60ad6a0[i].w4 = v;
}

void f_27792(short i, short k, short v)
{
	g_60ad6a0[i].a56[k] = v;
}

void f_277ac(short i, short v)
{
	g_60ad6a0[i].w14 = v;
}

void f_277be(short i, short v)
{
	g_60ad6a0[i].w12 = v;
}

void f_277d0(struct tsk *t)
{
	short id;

	t->w16 = (t->w16 + 1) & 1;
	if (t->w16) {
		if (!t->w8) {
			t->w8 = f_26098();
			return;
		}
		id = t->w8;
		g_60ad228[id].w0 = 0;
		t->w8 = f_26098();
		return;
	}
	if (t->w8) {
		id = t->w8;
		g_60ad228[id].w0 = 0;
		t->w8 = 0;
	}
}

void f_27862(int idx)
{
    short player;

    player = g_606005c->player;
    g_60b13b0 = g_606005c->regs[idx] >> 16;
    g_60b13b2 = g_606005c->regs[idx];
    g_60b13ae = 1;
    f_26f64(player, 0);
    g_60b13ae = 0;
}
