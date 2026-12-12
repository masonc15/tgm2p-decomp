/* rom: 0x8b20 len: 0x660 func: f_8b20 flags: -macsave=1 -optimize=1 -speed */
/* VS preparation and round decisions. The pools at 0x8c2a and 0x90be
 * serve multiple entry points in this unit. */
struct field {
	char pad0[0x2f4];
	struct field *other;       /* 0x2f4 */
	char pad2f8[0x304 - 0x2f8];
	short w304;                /* 0x304 */
	char pad306[2];
	unsigned long l308;        /* 0x308 */
	unsigned short w30c;       /* 0x30c */
	unsigned char b30e;        /* 0x30e */
	char pad30f[0x322 - 0x30f];
	unsigned short w322;       /* 0x322 */
	char pad324[0x350 - 0x324];
	unsigned long l350;        /* 0x350 */
	char pad354[0x35c - 0x354];
	short w35c;                /* 0x35c */
	char pad35e[0x3b4 - 0x35e];
};

struct gs {
	unsigned char b0;          /* 0x6064884 */
	char pad1;
	short w2;
	unsigned char b4[2];
	unsigned char b6;
	unsigned char b7;
	unsigned char b8;
	char pad9;
	unsigned short w10[2];     /* 0x606488e */
	unsigned short w14;        /* 0x6064892 */
};

struct scores {
	char pad[0x44];
	struct {
		unsigned long a, b;
	} section[10];
};

extern struct field g_6064898[2];
extern struct gs g_6064884;
extern unsigned long g_6064880;
extern long g_6064750;
extern unsigned char g_606475e[2];
extern unsigned char g_606488a;
extern short g_6060036[1];
extern short g_6060038[1];
extern unsigned char d_3a8cc[];
extern short d_36314[];
extern unsigned long g_6065750[];
extern struct scores g_6065650;

extern void f_19074(void);
extern void f_2af5e(int, int, long);
extern int f_2b4e8(void);
extern void f_331a(struct field *);
extern void f_29cc6(int, int, int, int);
extern void f_20250(void);
extern void f_3510(struct field *);
extern int f_2b816(void);

void f_8b20(void)
{
	struct field *a = &g_6064898[0];
	struct field *b = &g_6064898[1];
	register unsigned long mask = 2;

	if ((a->l308 & mask) && (b->l308 & mask)) {
		g_6064884.b0 = 0;
		g_6064880 &= ~0x4001;
		g_6064880 |= 0x802;
		g_6064880 &= ~0x700;
		a->l308 = 0x13004;
		b->l308 = 0x13004;
		a->l308 &= 0xfff9bfff;
		b->l308 &= 0xfff9bfff;
		f_19074();
		f_20250();
	}
}

unsigned char f_8b7c(void)
{
	return d_3a8cc[g_6060036[0]];
}

short f_8b86(unsigned char id)
{
	struct field *a = &g_6064898[0];
	struct field *b = &g_6064898[1];
	struct field *f;

	/* Assign inside the call to keep id and f in their own stack slots. */
	f_331a(f = &g_6064898[id]);
	f->w30c &= 0x1083;
	a->w30c &= 0xfff7;
	b->w30c &= 0xfff7;
	if (!(a->l308 & 0x40))
		a->l308 |= 0x2000;
	if (!(0x40 & b->l308))
		b->l308 |= 0x2000;
	g_6064880 &= ~0xc6;
	g_6064880 |= 1;
	g_606488a = 0;
	f_2af5e(15, 1, 0x68ad0);
	f_2af5e(14, 1, 0x68b10);
	while (g_6064750)
		if (f_2b4e8())
			return 7;
	return 0;
}

#pragma inline(level_of)
static unsigned short level_of(unsigned char i) { return g_6064898[i].w322; }

#pragma inline(is_left)
static int is_left(unsigned char i) { return i == 0; }

#pragma inline(round_limit)
static unsigned char round_limit(void) { return d_3a8cc[g_6060036[0]]; }

/* Decide the round on level or timeout, then wait out the result screen.
 * The three inactive assignments steer SHC register allocation. */
int f_8c96(void)
{
	short r = 0;
	unsigned short w1 = 0;
	unsigned short w2 = 0;
	struct field *a = &g_6064898[0];
	struct field *b = &g_6064898[1];
	unsigned char cur = g_6064884.b8;
	unsigned char oth = is_left(cur);
	short lim = d_36314[g_6060038[0]];
	unsigned short s0, s1;
	unsigned char need;
	unsigned short k;

	if (0)
		g_6064884.w2 = r;
	switch (g_6064884.b0) {
	case 0:
		if (!(g_6064880 & 0x300)) {
			g_6064880 &= 0xfff3ffff;
			if ((a->w322 >= (unsigned short)lim) | (b->w322 >= (unsigned short)lim)) {
				s0 = level_of(cur);
				s1 = g_6064898[oth].w322;
				if (0)
					g_6064880 = s0;
				if (a->w322 >= (unsigned short)lim)
					a->w322 = lim;
				if (b->w322 >= (unsigned short)lim)
					b->w322 = lim;
				if (s0 >= s1)
					g_6064880 |= cur == 0 ? 0x100 : 0x200;
				else
					g_6064880 |= oth == 0 ? 0x100 : 0x200;
			} else if (!(a->l350 > 0)) {
				s1 = g_6064898[cur].w322;
				s0 = g_6064898[oth].w322;
				if (s1 >= s0)
					g_6064880 |= cur == 0 ? 0x100 : 0x200;
				else
					g_6064880 |= oth == 0 ? 0x100 : 0x200;
				if (s1 == s0)
					g_6064880 |= 0x80000;
				else
					g_6064880 |= 0x40000;
			}
		}
		if (g_6064880 & 0x300) {
			g_6064884.b0 = 1;
			g_6064884.w2 = 300;
			if (g_6064880 & 0x100)
				g_6064884.b4[0]++;
			if (g_6064880 & 0x200)
				g_6064884.b4[1]++;
			f_3510(&g_6064898[0]);
			f_3510(&g_6064898[1]);
			f_19074();
			if (!(g_6064880 & 0x100))
				break;
			else if (!(g_6064880 & 0x200))
				break;
			g_6064884.w2 = 120;
			g_6064880 &= ~0x300;
			g_6064880 |= 0x400;
			g_6064880 &= 0xfff3ffff;
		}
		break;
	case 1:
		if ((g_606475e[0] & 1) || (g_606475e[1] & 1)) {
			if (g_6064884.w2 > 10)
				g_6064884.w2 = 10;
		}
		if (0)
			w2 = g_6064884.b4[oth];
		if (g_6064884.w2 == 10) {
			/* SHC retains this comparison before the decrement. */
		}
		if (--g_6064884.w2 != 0)
			break;
		need = round_limit();
		if (g_6064884.b4[cur] >= need)
			w1 = 1;
		need = round_limit();
		if (g_6064884.b4[oth] >= need)
			w2 = 1;
		if (g_6064880 & 0x400) {
			if (w1 || w2) {
				g_6064880 &= ~0x400;
				if (w1)
					g_6064880 |= cur == 0 ? 0x100 : 0x200;
				else
					g_6064880 |= cur == 0 ? 0x200 : 0x100;
				g_6064884.w2 = 300;
			} else {
				g_6064880 |= 0x800;
				g_6064880 |= 0x2000;
			}
		} else {
			g_6064880 |= 0x800;
			for (k = 0; k < 10; k++)
				g_6065750[k] = g_6065650.section[k].b & 0xfffff;
			if (w1 || w2) {
				if (w1) {
					if (g_6064884.b7 < 99)
						g_6064884.b7++;
					else
						g_6064884.b7 = 99;
					g_6064898[cur].w30c = g_6064884.w10[cur];
				} else {
					g_6064884.b7 = 1;
					g_6064884.b8 = oth;
					g_6064898[oth].w30c = g_6064884.w10[cur];
					oth = cur;
				}
				r = f_8b86(oth);
			} else {
				g_6064880 |= 0x800;
				g_6064880 |= 0x2000;
			}
			break;
		}
	}
	return r;
}

void f_907c(void)
{
	g_6064880 &= ~0x2000;
	g_6064880 |= 0x4000;
	g_6064884.b6++;
}

short f_9098(void)
{
	switch (g_6064884.b0) {
	case 0:
		g_6064884.b0++;
		f_29cc6(2, 20, 0, 6);
		/* fall through */
	case 1:
		while (g_6064750)
			if (f_2b816())
				return 7;
		g_6064884.b0++;
		f_29cc6(0, 10, 0, 6);
		/* fall through */
	case 2:
		g_6064880 &= ~0x20000;
		g_6064898[0].l308 &= 0x7fffffff;
		g_6064898[1].l308 &= 0x7fffffff;
		g_6064898[0].l308 = 0x3004;
		g_6064898[1].l308 = 0x3004;
		g_6064898[1].w30c = 4;
		g_6064898[0].w30c = 4;
		g_6064880 = 4;
		g_6064884.b0 = 0;
	}
	return 0;
}
