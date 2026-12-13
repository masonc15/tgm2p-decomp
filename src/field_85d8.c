/* rom: 0x85d8 len: 0x15b8 func: f_85d8 flags: -macsave=1 -optimize=1 -speed */
/* VS setup, field selection, round control and music. */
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

struct snd {
	char pad0[0x10];
	unsigned char b10;
	char pad11;
	unsigned char b12;
};

struct scores {
	char pad[0x44];
	struct {
		unsigned long a, b;
	} section[10];
};

extern struct field g_6064898[2];
extern struct gs g_6064884;
extern struct snd g_6066188;
extern unsigned long g_6064880;
extern long g_6064750;
extern long g_6064878;
extern unsigned long g_6060008;
extern long g_6079538;
extern long g_606487c;
extern short g_6079294;
extern unsigned short g_6079290;
extern unsigned short g_6079292;
extern unsigned char g_6079296;
extern unsigned char g_6079297;
extern signed char g_6079298;
extern signed char g_6079299;
extern unsigned char g_607929a;
extern unsigned char g_606475a[2];
extern unsigned char g_606475e[2];
extern unsigned char g_606488a;
extern short g_6060036[1];
extern short g_6060038[1];
extern unsigned char d_3a8cc[];
extern unsigned char d_3a8cf[][2];
extern short d_36314[];
extern unsigned long g_6065750[];
extern struct scores g_6065650;
extern unsigned short g_6066184;
extern short g_60661a6;
extern long g_60657a0;
extern char g_6032884[], g_60328c4[], g_6033748[], g_6032904[];

extern void f_2b1cc(void);
extern void f_29f94(int, int, int, int);
struct task;
extern void f_247b0(struct task *);
extern void f_2491c(void);
extern void f_2b31e(void);
extern void f_2ab56(int);
extern void f_2ed3e(void);
extern void f_1278(void);
extern void f_19074(void);
extern void f_2af5e(int, int, long);
extern void f_18fec(void);
extern int f_2b4e8(void);
extern void f_2ecea(void);
extern void f_b2f4(void);
extern void f_331a(struct field *);
extern void f_29cc6(int, int, int, int);
extern void f_20250(void);
extern void f_3510(struct field *);
extern int f_2b816(void);
extern void f_29f70(void);
extern void f_247ee(void);
extern void f_2f2cc(void);
extern void f_2f3dc(void);
extern void f_2ee38(void);
extern void f_2ed06(void);
extern void f_2eeaa(char);
extern void f_175c4(void);
extern void f_1340(unsigned char);
extern void f_1715c(void);
extern void f_2774a(short, int);
extern void f_2a576(int, char *, long, int, int, int, int);
extern long f_2beca(int);
extern void f_e750(int, int, char *, int);
extern short f_149b4(void);
extern void f_1326c(void);
extern void f_2e5aa(char);

#define SPR0 ((unsigned char *)0x2405ffe0)

int f_881a(void);
int f_9180(void);
void f_96ac(void);

void f_85d8(void)
{
	struct task *t;

	f_2b1cc();
	f_29f94(0, 0, 0, 0xff);
	t = (struct task *)g_6064750;
	if (t)
		f_247b0(t);
	f_2491c();
	f_2b31e();
	f_2ab56(500);
	g_6064884.b6 = 0;
	g_6064884.b4[0] = g_6064884.b4[1] = 0;
	f_2ed3e();
	g_6079296 = 0;
	g_6079297 = 0;
	g_607929a = 0;
	g_6079298 = 0;
	g_6079299 = 0;
	g_6064878 = 5;
	f_1278();
	f_19074();
	f_2af5e(0x94, 1, 0x65710);
	f_2af5e(0xb0, 1, 0x65750);
	f_18fec();
	f_2af5e(48, 10, 0x65810);
	f_2af5e(58, 10, 0x65a90);
	f_2af5e(68, 10, 0x65d10);
	f_2af5e(78, 10, 0x65f90);
	f_2af5e(88, 10, 0x66210);
	f_2af5e(98, 10, 0x66490);
	f_2af5e(108, 10, 0x66710);
	f_2af5e(118, 10, 0x66990);
	f_2af5e(128, 10, 0x66c10);
	f_2af5e(0x8a, 10, 0x66e90);
	f_2af5e(0xdc, 1, (long)g_6032884);
	f_2af5e(0xdd, 1, (long)g_6032884);
	f_2af5e(0xde, 1, (long)g_6032884);
	f_2af5e(0xdf, 1, (long)g_6032884);
	f_2af5e(0xcb, 5, 0x68990);
	SPR0[0] = 0;
	*(unsigned char *)0x2405ffe4 = 5;
	*(unsigned char *)0x2405ffe1 = 0x80;
	SPR0[2] = 0;
	*(unsigned char *)0x2405ffe8 = 19;
	*(unsigned char *)0x2405ffe9 = 102;
	f_2b4e8();
}

short f_87b8(void)
{
	unsigned short run = 1;

	f_85d8();
	g_6064878 = 5;
	g_6060008 = 0;
	do {
		switch (g_6064878) {
		case 8:
			g_6064878 = f_9180();
			break;
		case 5:
			g_6064878 = f_881a();
			break;
		case 2:
			run = 0;
			break;
		case 7:
			return 2;
		default:
			g_6064878 = 8;
			break;
		}
	} while (run);
	g_6079538 = 7;
	return 0;
}

int f_881a(void)
{
	g_6064880 = 1;
	f_1278();
	g_606487c = 0;
	g_6079294 = 0;
	g_6064884.b7 = 0;
	g_6064884.b8 = 0;
	f_2af5e(0xe2, 10, 0x67110);
	f_2af5e(0xec, 10, 0x67390);
	f_2af5e(0xf6, 10, 0x67610);
	f_2ecea();
	f_b2f4();
	return 8;
}

void f_88b4(struct field *f)
{
	g_6079290 = g_6079292 = 0;
	(*(unsigned long *)0x06064880) &= ~0xc0;
	if (f->other->l308 & 0x1000) {
		if (f->other->l308 & 0x60)
			(*(unsigned long *)0x06064880) |= 0x40;
		else
			(*(unsigned long *)0x06064880) |= 0x80;
	} else {
		(*(unsigned long *)0x06064880) |= 0x40;
	}
}

short f_88fe(void)
{
	struct field *a = &g_6064898[0];
	struct field *b = &g_6064898[1];
	unsigned short w;

	if ((a->l308 & 2) && (b->l308 & 2)) {
	if ((*(unsigned long *)0x06064880) & 0x10000) {
		unsigned char pa, pb;
		g_6079299 = 2;
		a->l308 |= 0x80000000;
		b->l308 |= 0x80000000;
		pa = g_606475a[0]; pb = g_606475a[1];
		if (pa == 1 && pb == 1)
			g_6079290++;
		if (pa == 13 && pb == 13)
			g_6079292++;
	} else {
	f_2af5e(15, 1, 0x63ed0);
	f_2af5e(14, 1, 0x63e90);
	g_6079299 = 10;
	g_6064884.b0 = 0;
	(*(unsigned long *)0x06064880) &= ~0x81;
	(*(unsigned long *)0x06064880) |= 0x802;
	(*(unsigned long *)0x06064880) &= ~0x700;
	g_6064884.w10[0] = a->w30c;
	g_6064884.w10[1] = b->w30c;
	w = g_6064884.w10[g_6064884.b8] & 0xffe0;
	w &= 0xfdff;
	a->w30c &= 31;
	b->w30c &= 31;
	a->w30c |= w;
	b->w30c |= w;
	a->l308 = 0x3004;
	b->l308 = 0x3004;
	a->l308 &= 0xfff9ffff;
	b->l308 &= 0xfff9ffff;
	a->w30c |= 8;
	b->w30c |= 8;
	g_6066188.b12 = 10;
	g_6066188.b10 |= 1;
	g_6064884.b6 = g_6064884.b4[0] = g_6064884.b4[1] = 0;
	f_19074();
	f_20250();
	if (g_6079292 >= 60) {
		a->w30c |= 0x100;
		b->w30c |= 0x100;
	} else if (g_6079290 >= 60) {
		a->w30c |= 0x800;
		b->w30c |= 0x800;
	}
	while (g_6064750)
		if (f_2b4e8())
			return 7;
	f_29cc6(0, 20, 0, 6);
	}
	}
	return 0;
}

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
	/* The member access keeps the call at 0x948c out of line. */
	{
		struct byte_counter { unsigned char value; };
		((struct byte_counter *)&g_6064884.b6)->value += 1U;
	}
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

/* The task pointer and match state use the same fixed RAM views as
 * the flag word in the setup helpers. SHC keeps the poll address in R11. */
#define VS_TASK (*(long *)0x06064750)
#define VS_STATE ((struct gs *)0x06064884)

int f_9180(void)
{
	struct field *a, *b;
	short r = 0;
	short i;
	struct field *p;
	unsigned short blink, cnt;

	f_2b1cc();
	if (f_2b4e8())
		return 7;
	f_29cc6(4, 0, 0, 0);
	while (VS_TASK)
		if (f_2b4e8())
			return 7;
	f_29f70();
	f_247ee();
	f_2f2cc();
	f_2f3dc();
	f_2ee38();
	f_2ed06();
	f_2ed3e();
	f_2eeaa(5);
	VS_STATE->w14 = 0xffff;
	f_175c4();
	for (i = 0; i <= 1; i++) {
		p = &g_6064898[i];
		p->w30c |= VS_STATE->w10[i] & 0xffe0;
		if ((1 << i) & g_6066184) {
			p->l308 = 0x1001;
			f_1340(i);
		}
	}
	if (g_6064898[0].l308 & 0x1000)
		VS_STATE->b8 = 0;
	else
		VS_STATE->b8 = 1;
	while (VS_TASK)
		if (f_2b4e8())
			return 7;
	f_1715c();
	f_2774a(g_60661a6, 1);
	f_2af5e(0xca, 1, (long)g_60328c4);
	f_2a576(0x9f, g_6033748, 0x67910, 1, 64, 1, 63);
	blink = 0;
	cnt = 0;
	f_29cc6(0, 10, 0, 6);
	a = &g_6064898[0];
	b = &g_6064898[1];
	g_6060008 = 0;
	do {
		if (f_2b816()) {
			f_247ee();
			return 7;
		}
		f_96ac();
		f_e750(0x11d, 0xda, g_6032904, 1);
		cnt++;
		if (cnt % 64 == 0) {
			blink = !blink;
			if (blink)
				f_2a576(0x9f, g_6033748, 0x67910, 1, 68, 1, 63);
			else
				f_2a576(0x9f, g_6033748, 0x67910, 1, 64, 1, 63);
		}
		g_60657a0 = f_2beca(0x37e);
		if (g_6064880 & 0x20000) {
			r = f_9098();
		} else {
			if (g_6064880 & 0x10)
				f_88b4(a);
			else if (g_6064880 & 0x20)
				f_88b4(b);
			g_6064880 &= ~0x30;
			if (g_6064880 & 0x80)
				r = f_88fe();
			if (g_6064880 & 0x4000)
				f_8b20();
			if ((g_6064880 & 2) && !(g_6064880 & 0x800))
				r = f_8c96();
			if ((g_6064880 & 2) && (g_6064880 & 0x2000))
				f_907c();
			if (g_6064880 & 2) {
				/* An active pair skips the reset at 0x9496. */
			} else if (g_6064880 & 4) {
				if (!(a->l308 & 0x1000) || !(0x1000 & b->l308)) {
					g_6064880 &= ~0xc6;
					g_6064880 = 1;
					a->l308 |= 0x2000;
					b->l308 |= 0x2000;
					f_29cc6(0, 10, 0, 6);
				}
			}
		}
		if ((a->l308 & 0x10000000) && (0x10000000 & b->l308)) {
			g_6079299 = 2;
			if ((unsigned short)++g_6079294 >= 180)
				r = 2;
			if (f_149b4())
				g_6079294 = 0;
		} else {
			g_6079294 = 0;
		}
	} while (!r);

	/* Sequence the update with this test. Each switch sign-extends r
	 * independently, even across the intervening cleanup calls. */
	switch ((g_60657a0 += f_2beca(0x4a8) + 1, r)) {
	case 2:
		f_29cc6(2, 30, 72, 6);
	}
	while (VS_TASK)
		if (f_2b4e8()) {
			f_247ee();
			return 7;
		}
	f_1326c();
	f_247ee();
	f_2ed06();
	/* The original compares r with 2 again at 0x959c. Both paths
	 * reach the same return at 0x95a0. */
	switch (r) {
	case 2:
	default:
		return 2;
	}
}

#undef VS_TASK
#undef VS_STATE

short f_95b8(short x)
{
	if (x < 495)
		return 1;
	if (x >= 495 && x < 500)
		return 2;
	if (x >= 500 && x < 695)
		return 3;
	if (x >= 695 && x < 700)
		return 4;
	if (x >= 700 && x < 880)
		return 5;
	if (x >= 880 && x < 900)
		return 6;
	if (x >= 900)
		return 7;
}

short f_9648(short x)
{
	if (x < 280)
		return 1;
	if (x >= 280 && x < 300)
		return 2;
	if (x >= 300)
		return 3;
}

short f_966c(short x)
{
	if (x < 280)
		return 3;
	if (x >= 280 && x < 300)
		return 2;
	if (x >= 300 && x < 480)
		return 5;
	if (x >= 480 && x < 500)
		return 2;
	if (x >= 500)
		return 7;
}

void f_96ac(void)
{
	struct field *a, *b;
	short s1, s2;
	short st;
	unsigned long m;
	short v;
	unsigned long t;
	short trk;

	a = &g_6064898[0];
	b = &g_6064898[1];
	st = a->w35c;
	/* The inactive stores rank 1 and 2. The empty branches below
	 * preserve SHC's scratch register choice in each player test. */
	if (0) b->w304 = 1;
	if ((m = g_6064880 & 1, !(a->l308 & 0x1000) || (a->w30c & 8))) {
		s1 = -1;
		goto track_a_done;
	} else if ((a->l308 & 1) && (!(b->l308 & 4) || (b->l308 & 0x40)))
		s1 = 0;
	else if ((a->l308 & 1) && (b->l308 & 4) && !(b->l308 & 0x40))
		s1 = -1;
	else if (a->l308 & 0x100)
		s1 = 8;
	else if ((a->l308 & 0x20) && (a->w30c & 2) && ((*(unsigned long *)0x06064880) & 1))
		s1 = 9;
	else if ((a->l308 & 0x20) && (a->w30c & 1) && ((*(unsigned long *)0x06064880) & 1))
		s1 = 3;
	else if ((a->l308 & 0x20) && (a->w30c & 0x1080) && ((*(unsigned long *)0x06064880) & 1))
		s1 = 7;
	else if (a->l308 & 2)
		s1 = -1;
	else if ((unsigned char)st == 10 && !(b->l308 & 4))
		goto pair_a;
	else if (a->l308 & 0x40) {
		if (0) {}
		if (a->w304)
			goto no_track_a;
		else {
pair_a:
			s1 = 2;
		}
	} else if (m && (a->w30c & 0x1000)) {
		v = a->w322;
		if (v > 500)
			v = 500;
		s1 = f_966c(v);
	} else if ((m && (a->w30c & 1)) || (a->w30c & 4))
		s1 = f_9648(a->w322);
	else
		s1 = f_95b8(a->w322);

	goto track_a_done;
no_track_a:
	s1 = -1;
track_a_done:
	st = b->w35c;
	if (!(b->l308 & 0x1000) || (b->w30c & 8)) {
		s2 = -1;
		goto track_b_done;
	} else if ((b->l308 & 1) && (!(a->l308 & 4) || (a->l308 & 0x40)))
		s2 = 0;
	else if ((b->l308 & 1) && (a->l308 & 4) && !(a->l308 & 0x40))
		s2 = -1;
	else if (b->l308 & 0x100)
		s2 = 8;
	else if ((b->l308 & 0x20) && (b->w30c & 2) && ((*(unsigned long *)0x06064880) & 1))
		s2 = 9;
	else if ((b->l308 & 0x20) && (b->w30c & 1) && ((*(unsigned long *)0x06064880) & 1))
		s2 = 3;
	else if ((0x20 & b->l308) && (b->w30c & 0x1080) && ((*(unsigned long *)0x06064880) & 1))
		s2 = 7;
	else if (b->l308 & 2)
		s2 = -1;
	else if ((unsigned char)st == 10 && !(a->l308 & 4))
		goto pair_b;
	else if (b->l308 & 0x40) {
		if (0) {}
		if (b->w304)
			goto no_track_b;
		else {
pair_b:
			s2 = 2;
		}
	} else {
		m = *(unsigned long *)0x06064880 & 1;
		if (m && (b->w30c & 0x1000)) {
			v = b->w322;
			if (v > 500)
				v = 500;
			s2 = f_966c(v);
		} else if ((m && (b->w30c & 1)) || (b->w30c & 4))
			s2 = f_9648(b->w322);
		else
			s2 = f_95b8(b->w322);
	}

	goto track_b_done;
no_track_b:
	s2 = -1;
track_b_done:
	if (s1 >= 0 && s2 >= 0) {
		if (s1 < s2)
			s1 = s2;
		if (g_6064884.w14 != s1)
			g_6079298 = s1;
	} else if (s1 > -1 || s2 > -1) {
		if (s1 == -1)
			s1 = s2;
		if (g_6064884.w14 != s1)
			g_6079298 = s1;
	}
	if (g_6079299 > -1) {
		g_6079298 = g_6079299;
		g_6079299 = -1;
	}

	/* The switch captures the frame counter once. Each break keeps
	 * SHC's saved address available for the following case. */
	switch ((t = g_6060008, g_607929a)) {
	case 0:
		if (g_6079298 > -1) {
			if (g_6079298 != g_6064884.w14) {
				g_607929a = 1;
				g_6079297 = 0;
			} else {
				g_6079298 = -1;
			}
		}
		break;
	case 1:
		if (g_6079296 > g_6079297) {
			if (d_3a8cf[g_6079298][0]) {
				if (!(t % d_3a8cf[g_6079298][0]))
					g_6079296--;
			} else {
				g_6079296 = g_6079297;
			}
		} else {
			g_607929a++;
			g_6079297 = 5;
			switch (g_6079298) {
			case 1:
			default:
				trk = 0;
				break;
			case 3:
				trk = 1;
				break;
			case 5:
				trk = 2;
				break;
			case 7:
				trk = 3;
				break;
			case 0:
				trk = 7;
				break;
			case 8:
				trk = 6;
				break;
			case 10:
				trk = 4;
				break;
			case 9:
				trk = 5;
				break;
			case 2:
			case 4:
			case 6:
				trk = -1;
				break;
			}
			if (trk > -1)
				f_2e5aa(trk);
			else
				f_2ed3e();
			g_6064884.w14 = g_6079298;
		}
		f_2eeaa(g_6079296);
		break;
	case 2:
		if (g_6079296 < g_6079297) {
			if (d_3a8cf[g_6079298][1]) {
				if (!(t % d_3a8cf[g_6079298][1]))
					g_6079296++;
			} else {
				g_6079296 = g_6079297;
			}
		} else {
			g_6079298 = -1;
			g_607929a = 0;
			if (0) g_607929a = 2;
		}
		f_2eeaa(g_6079296);
		break;
	}
}
