/* rom: 0x30880 len: 0x4c0 func: f_30880 flags: -macsave=1 -optimize=1 -speed */
/* Sound and banked ROM checksums, status display and hexadecimal digits. */
struct chk {
	unsigned short flags;
	short w2;
	short w4;
	short w6;
};
#define ROM_TABLE (*(struct chk **)0x20040040)
#define OPL_STAT (*(volatile unsigned char *)0x23100000)
#define OPL_REG (*(volatile unsigned char *)0x23100004)
#define OPL_DATA (*(volatile unsigned char *)0x23100005)
extern struct chk *g_60b19a0;
extern struct chk *g_60b19a4;
extern unsigned long g_60b19a8;
extern long g_60b19ac;
extern struct chk g_60b1880[];
extern short g_6035b28[];
extern char g_6035b48[], g_6035b50[], g_6035b54[], g_6035b58[], g_6035b5c[];
extern long d_3b9fc[];
void f_2f3ec(void);
void f_2c3d0(int);
void f_2c3d8(int);
void f_e490(int, int, char *, int, int);
void f_1865e(long, int, int, int, int, int, int, int);
void f_30c2e(long v, short x, short y, short n, int lz, unsigned char mode, unsigned short color, unsigned char pri);

int f_30880(void)
{
	struct chk *p;
	struct chk *q;
	unsigned long *rom;
	unsigned long bankCount;
	unsigned long bytes;
	unsigned long bank;
	unsigned long word;
	long index;
	long samples;
	unsigned long lo, hi;
	int ok;
	unsigned char sample;

	if (g_60b19a0->flags != 0) {
		if (g_60b19a0->flags & 0x8000) {
			f_2f3ec();
			OPL_REG = 2;
			f_2f3ec();
			OPL_DATA = 1;
			f_2f3ec();
			OPL_REG = 3;
			f_2f3ec();
			OPL_DATA = 0;
			f_2f3ec();
			OPL_REG = 4;
			f_2f3ec();
			OPL_DATA = 0;
			f_2f3ec();
			OPL_REG = 5;
			f_2f3ec();
			OPL_DATA = 0;
			f_2f3ec();
			OPL_REG = 6;
			g_60b19a4->w6 = 0;
			for (samples = 0x400000; samples != 0; samples--) {
				while (OPL_STAT & 1)
					;
				sample = OPL_DATA;
				g_60b19a4->w6 += sample;
			}
			f_2f3ec();
			OPL_REG = 2;
			f_2f3ec();
			OPL_DATA = 0;
		} else if (0) {
			/* Discarded reset keeps the bank calculation in r1 without a store. */
			g_60b19a4->w6 = 0;
		} else {
			/* Convert megabits to bytes, then count 128 KiB banks. */
			bytes = ((unsigned long)g_60b19a0->flags << 20) / 8;
			bankCount = bytes / 0x20000;
			lo = 0;
			hi = 0;
			for (bank = 0; bank < bankCount; bank++) {
				rom = (unsigned long *)0x24060000;
				/* The bank selectors use byte writes as in f_780. */
				if (g_60b19a8 & 0x100)
					*(unsigned char *)0x2405fff2 = ((g_60b19a8 & 0x300) >> 8) | 0x30;
				*(unsigned char *)0x2405fff3 = g_60b19a8++;
				for (index = 0; index < 0x8000; index++) {
					word = *rom++;
					hi += word >> 16;
					lo += word;
				}
			}
			g_60b19a4->w6 = lo + hi;
			g_60b19a4->w2 = lo;
			g_60b19a4->w4 = hi;
		}
		g_60b19a4++;
		g_60b19a0++;
	} else {
		/* A zero flag ends the table. Compare all completed entries. */
		p = ROM_TABLE;
		q = g_60b1880;
		ok = 1;
		while (p->flags) {
			if (p->flags & 0x8000) {
				if (p->w6 != q->w6)
					ok = 0;
			} else if (p->w2 != q->w2 || p->w4 != q->w4 || p->w6 != q->w6)
				ok = 0;
			p++;
			q++;
		}
		return ok;
	}
	return 1;
}

int f_30a44(void)
{
	struct chk *p;
	struct chk *q;
	short n;
	unsigned long y;
	short initial;

	p = ROM_TABLE;
	q = g_60b1880;
	initial = 0;
	y = initial;
	n = initial;
	if (g_60b19a0 == 0) {
		g_60b19a0 = ROM_TABLE;
		g_60b19a4 = g_60b1880;
		g_60b19ac = 120;
		g_60b19a8 = 0x60;
		f_2c3d0(0);
	}
	f_30880();
	f_2c3d8(125);
	while (p->flags) {
		if (p->flags & 0x8000) {
			f_e490(56, y + 96, g_6035b48, 81, 0);
			if (p->w6 == q->w6)
				f_e490(130, y + 96, g_6035b50, 81, 0);
			else if (!q->w6)
				f_e490(130, y + 96, g_6035b54, 81, 0);
			else
				f_e490(130, y + 96, g_6035b58, 10, 0);
		} else {
			f_e490(56, y + 96, g_6035b5c, 81, 0);
			f_30c2e(g_6035b28[n], y + 96, 92, 4, 1, 2, 81, 0);
			if (p->w2 == q->w2)
				f_e490(130, y + 96, g_6035b50, 81, 0);
			else if (!q->w6)
				f_e490(130, y + 96, g_6035b54, 81, 0);
			else
				f_e490(130, y + 96, g_6035b58, 10, 0);
			if (p->w4 == q->w4)
				f_e490(162, y + 96, g_6035b50, 81, 0);
			else if (!q->w6)
				f_e490(162, y + 96, g_6035b54, 81, 0);
			else
				f_e490(162, y + 96, g_6035b58, 10, 0);
		}
		y += 12;
		p++;
		n = n + 1;
		q++;
	}
	f_2c3d8(127);
	if (g_60b19a0->flags != 0)
		return 1;
	if (g_60b19ac)
		g_60b19ac--;
	else
		return 0;
	return 1;
}

void f_30c2e(long v, short x, short y, short n, int lz, unsigned char mode, unsigned short color, unsigned char pri)
{
	long div;
	long d;
	long g;
	int c;

	c = n;
	div = 1;
	for (--n; n; --n)
		div *= 16;
	while (c != 0) {
		d = v / div;
		v -= d * div;
		if (d > 15)
			d %= 16;
		if (d == 0) {
			if (lz || c == 1)
				g = d_3b9fc[0];
			else
				g = 0;
		} else {
			g = d_3b9fc[d];
			lz = 1;
		}
		if (g) {
			f_1865e(g, x, y, color, 125, 63, 63, pri);
			y += 8;
		} else if (mode == 2)
			y += 8;
		c--;
		div /= 16;
	}
}
