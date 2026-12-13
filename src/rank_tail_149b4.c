/* rom: 0x14bce len: 0xbc6 func: f_14bce context-rom: 0x149b4 literal-tail-calls: 1 flags: -macsave=1 -optimize=1 -speed */
/* Verified middle range 0x14bce-0x15794 (f_14bce, f_14d50, f_14f1c,
 * f_15104, f_152d4). All other genuine functions are unlinked compiler context.
 * One short r3 tail requires CFG/ELF proof. */
struct field { char pad[0x308]; unsigned long flags308; unsigned short mode; char pad2[0x3b4 - 0x30e]; };
extern char g_60b161c[], g_60b1620[], g_60b1630;
extern unsigned char g_6064758, g_6064759;
extern long g_6064750, g_606487c, g_6065648, g_6079538;
extern unsigned long g_6060008;
extern char g_607953c;
extern unsigned short g_6066184;
extern short g_60661a6;
extern struct field g_6064898[2];
extern int f_2da90(int, int);
extern void f_29f94(unsigned long, unsigned long, unsigned char, unsigned char);
extern void f_2b1cc(void);
extern void f_247b0(long);
extern void f_23f10(void);
extern void f_2b31e(void);
extern void f_2ab56(unsigned short);
extern void f_2491c(void);
extern void f_1715c(void);
extern void f_2eeaa(int);
extern void f_1278(void);
extern void f_2d06(struct field *);
extern int f_2b4e8(void);
extern void f_2b196(void);
extern void f_2488c(void);
extern void f_29f70(void);
extern void f_247ee(void);
extern void f_175c4(void);
extern void f_2774a(short, int);
extern void f_29c18(short);
extern void f_29c50(long);
extern void f_277ac(short, long);
extern void f_29cc6(short, short, long, long);
extern void f_2af5e(int, int, void *);
extern int f_12fa8(int );
extern char d_65790[], d_657d0[], d_681d0[], d_67d90[], d_68590[];
struct frame { char pad[12]; };
extern struct frame d_aa928[], d_aa7a8[], d_aacb8[];
extern short g_606000a;
extern void f_185f0(struct frame *, int, int, int, int);
extern char g_6033748[], g_6033788[], d_67910[];
extern unsigned char g_606475e[2];
extern unsigned long g_6065680;
extern void f_2a576(int, char *, char *, int, int, int, int);
extern void f_e3b8(void);
extern void f_e750(int, int, char *, int);
extern void f_103d0(void);
extern void f_23828(void);
extern void f_23830(void);
extern char f_2d54(struct field *);
extern void f_10942(struct field *);
extern void f_2db32(int, int);
extern void f_2ecea(void);
extern void f_2edc2(void);
extern void f_10788(void);
extern struct {
	char pad[7];
	char b7;
	char b8;
	char pad2;
	unsigned short mode[2];
	short we;
} g_6064884;
extern short g_606003c;
extern long g_60657a0;
extern char g_6079299;
extern unsigned long g_6064880;
extern char g_60341bf[], g_60337e7[], g_6034b97[], g_6033790[], g_60337d0[];
extern char d_67110[], d_67390[], d_67610[], d_68410[], d_63ed0[], d_63e90[];
extern struct frame d_aa790[];
extern void f_21206(void);
extern void f_2ed06(void);
extern void f_2ed3e(void);
extern void f_2eeaa(int);
extern void f_2ece0(void);
extern void f_2edb8(void);
extern void f_2f2cc(void);
extern void f_2f3dc(void);
extern void f_2ee38(void);
extern void f_85d8(void);
extern void f_20250(void);
extern void f_1340(int);
extern void f_2f7a(struct field *);
extern int f_2ba08(char *, char *);
extern void f_96ac(void);
extern int f_2beca(int);
extern int f_e39c(char *, int);
extern void f_e490(int, int, char *, int);
extern void f_1278(void);
int f_14bce(void);
int f_14d50(void);
int f_14f1c(void);
int f_15104(void);
int f_152d4(void);
int f_15794(void);

short f_149b4(void)
{
	if (g_60b161c[0] || g_60b1620[0] || g_60b1630 || (f_2da90(0, 0) && (g_6064758 & 15)) || (f_2da90(1, 0) && (g_6064759 & 15)))
		return 1;
	return 0;
}

void f_14a08(void)
{
	f_29f94(0, 0, 0, 255);
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 102;
	f_2b1cc();
	if (g_6064750)
		f_247b0(g_6064750);
	f_23f10();
	f_2b31e();
	f_2ab56(500);
	f_2491c();
	f_1715c();
	f_2eeaa(0);
	f_1278();
	f_2d06(&g_6064898[0]);
	f_2d06(&g_6064898[1]);
	{
		long z = 0;
		char c;

		g_6064750 = z;
		g_606487c = z;
		g_6060008 = z;
		g_607953c = c = z;	/* the char copy gives the ROM's second zero register */
		g_6065648 = c;
		g_6066184 = z;
	}
	f_2b4e8();
	f_2b196();
}

int f_14b10(void)
{
	unsigned short run;

	run = 1;
	f_14a08();
	f_2488c();
	do {
		if (f_2b4e8())
			return 2;
		switch (g_6079538) {
		case 1:
			g_6079538 = f_14d50();
			break;
		case 2:
			g_6079538 = f_14f1c();
			break;
		case 3:
			g_6079538 = f_15104();
			if (g_6079538 == 13)
				run = 0;
			break;
		case 12:
			g_6079538 = f_152d4();
			if (g_6079538 == 13)
				run = 0;
			break;
		case 4:
		case 5:
		case 6:
			g_6079538 = f_15794();
			break;
		case 7:
		case 8:
		case 9:
		case 10:
			g_6079538 = f_14bce();
			break;
		case 11:
			return 2;
		case 13:
			return 1;
		default:
			g_6079538 = 1;
			break;
		}
	} while (run);
	return 1;
}

/* Verified retained range begins here. */
int f_14bce(void)
{
	short i;
	char  k;

	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_2b31e();
	f_2ab56(500);
	f_29f94(0, 0, 0, 255);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
			if (f_149b4() == 1)
				return 12;
		} while (g_6064750);
	}
	f_29f70();
	f_247ee();
	f_175c4();
	f_1715c();
	f_2774a(g_60661a6, 1);
	i = 0;
	do {
		if (f_2b4e8())
			return 11;
		i++;
	} while (i < 3);
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 102;
	f_29c18(6);
	f_29c50(0);
	f_277ac(g_60661a6, 24);
	*(char *)0x2405ffe4 = 31;
	f_29cc6(0, 20, 0, 6);
	f_2af5e(159, 1, d_65790);
	f_2af5e(202, 1, d_657d0);
	switch (g_6079538) {
	case 7:
		k = 1;
		break;
	default:
	case 8:
		k = 0;
		break;
	case 9:
		k = 2;
		break;
	case 10:
		k = 3;
		break;
	}
	return f_12fa8(k);
}

int f_14d50(void)
{
	short timer;
	int done;
	short i;
	struct frame *fr;
	int j;

	timer = 300;
	done = 0;
	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_2b31e();
	f_2ab56(500);
	f_29f94(0, 0, 0, 255);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
			if (f_149b4() == 1)
				return 12;
		} while (g_6064750);
	}
	f_29f70();
	f_247ee();
	f_175c4();
	f_2774a(g_60661a6, 0);
	f_2af5e(160, 16, d_681d0);
	i = 0;
	do {
		if (f_2b4e8())
			return 11;
		i++;
	} while (i < 3);
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 102;
	f_29c18(6);
	f_29c50(0);
	*(char *)0x2405ffe4 = 31;
	f_29cc6(0, 20, 0, 6);
	do {
		if (f_2b4e8()) {
			f_247ee();
			return 11;
		}
		if (f_149b4()) {
			f_247ee();
			return 12;
		}
		fr = d_aa928;
		f_185f0(fr, 0, 0, 160, 40);
		if (timer)
			timer--;
		else
			done = 1;
		if (done) {
			if (g_6064750) {
				do {
					if (f_2b4e8())
						return 11;
				} while (g_6064750);
			}
			f_2b4e8();
			f_247ee();
			f_29cc6(2, 10, 0, 6);
			j = 0;
			do {
				if (f_2b4e8()) {
					f_247ee();
					return 11;
				}
				j++;
			} while ((short)j < 10);
			return 3;
		}
	} while (1);
}

int f_14f1c(void)
{
	short timer;
	int done;
	short i;
	int j;
	short k;

	timer = 300;
	done = 0;
	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_2b31e();
	f_2ab56(500);
	f_29f94(0, 0, 0, 255);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
			if (f_149b4() == 1)
				return 12;
		} while (g_6064750);
	}
	f_29f70();
	f_247ee();
	f_175c4();
	f_2774a(g_60661a6, 0);
	/* Dead use: one more #160 use ranks the constant's web ahead of
	 * done and i, giving the ROM's r11/r10/r9 homes. */
	if (0) done = 160;
	f_2af5e(160, 16, d_67d90);
	i = 0;
	do {
		if (f_2b4e8())
			return 11;
		i = i + 1;
	} while (i < 3);
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 102;
	f_29c18(6);
	f_29c50(0);
	*(char *)0x2405ffe4 = 31;
	f_29cc6(0, 20, 0, 6);
	do {
		if (f_2b4e8()) {
			f_247ee();
			return 11;
		}
		if (f_149b4()) {
			f_247ee();
			return 12;
		}
		k = g_606000a & 15;
		f_185f0(&d_aa7a8[k], 0, 0, 160, 40);
		if (timer)
			timer--;
		else
			done = 1;
		if (done) {
			if (g_6064750) {
				do {
					if (f_2b4e8())
						return 11;
				} while (g_6064750);
			}
			f_2b4e8();
			f_247ee();
			f_29cc6(2, 10, 0, 6);
			j = 0;
			do {
				if (f_2b4e8()) {
					f_247ee();
					return 11;
				}
				j++;
			} while ((short)j < 10);
			return 3;
		}
	} while (1);
}

int f_15104(void)
{
	short timer;
	int done;
	short i;
	struct frame *fr;
	int j;

	timer = 300;
	done = 0;
	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_2b31e();
	f_2ab56(500);
	f_29f94(0, 0, 0, 255);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
			if (f_149b4() == 1)
				return 12;
		} while (g_6064750);
	}
	f_29f70();
	f_247ee();
	f_175c4();
	f_2774a(g_60661a6, 0);
	f_2af5e(160, 16, d_68590);
	i = 0;
	do {
		if (f_2b4e8())
			return 11;
		i++;
	} while (i < 3);
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 102;
	f_29c18(6);
	f_29c50(0);
	*(char *)0x2405ffe4 = 31;
	f_29cc6(0, 20, 0, 6);
	do {
		if (f_2b4e8()) {
			f_247ee();
			return 11;
		}
		if (f_149b4()) {
			f_247ee();
			return 12;
		}
		fr = d_aacb8;
		f_185f0(fr, 0, 0, 160, 40);
		if (timer)
			timer--;
		else
			done = 1;
		if (done) {
			if (g_6064750) {
				do {
					if (f_2b4e8())
						return 11;
				} while (g_6064750);
			}
			f_2b4e8();
			f_247ee();
			f_29cc6(2, 10, 0, 6);
			j = 0;
			do {
				if (f_2b4e8()) {
					f_247ee();
					return 11;
				}
				j++;
			} while ((short)j < 10);
			return 12;
		}
	} while (1);
}

/* Each blink reloads the same palette record. */
#define TITLE_PALETTE ((char *)0x67910)

int f_152d4(void)
{
	short timer;
	int done;
	int i;
	int k;
	unsigned short frame;
	unsigned short bright;
	short blinkTicks;
	int remaining;
	char *palette;

	timer = 600;
	done = 0;
	g_606487c = 0;
	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_29cc6(4, 0, 0, 0);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
		} while (g_6064750);
	}
	f_29f70();
	f_247ee();
	f_175c4();
	g_6066184 = 0;
	f_1278();
	f_2af5e(160, 16, d_67d90);
	f_e3b8();

	/* This pointer is needed only by the two setup calls. */
	f_2af5e(202, 1, palette = g_6033748);
	f_2a576(159, palette, TITLE_PALETTE, 1, 64, 1, 63);
	bright = 0;
	blinkTicks = 0;
	f_29f94(0, 0, 0, 255);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
		} while (g_6064750);
	}
	f_2774a(g_60661a6, 0);
	i = 0;
	do {
		if (f_2b4e8())
			return 11;
		i++;
	} while ((short)i < 3);
	f_2ecea();
	f_2edc2();
	f_2b196();

	f_29c18(6);
	f_29c50(0);
	f_29cc6(0, 20, 0, 6);
	frame = 0;
	f_23828();

	for (;;) {
		if (f_2b4e8()) {
			f_247ee();
			return 11;
		}
		if (!(g_6060008 & 1))
			frame++;
		frame &= 15;
		/* The title advances by two 12-byte records per frame. */
		f_185f0(&d_aa7a8[(unsigned short)frame * 2], 0, 0, 160, 16);
		f_103d0();
		f_23830();

		if (f_2da90(0, 0) && f_2d54(&g_6064898[0]))
			timer += 300;
		if (f_2da90(1, 0) && f_2d54(&g_6064898[1]))
			timer += 300;
		f_10942(&g_6064898[0]);
		f_10942(&g_6064898[1]);

		remaining = timer;
		if ((g_606475e[0] & 1) && !(g_6066184 & 1) && !(g_6066184 & 2)) {
			if (f_2da90(0, 0)) {
				f_2db32(0, 0);
				g_6066184 |= 1;
				g_6064884.mode[0] = g_6064898[0].mode;
				g_6064884.mode[1] = g_6064898[1].mode;
				if (remaining > 5)
					timer = 5;
			}
		} else if ((g_606475e[1] & 1) && !((g_6066184 & 2) || (g_6066184 & 1)) && f_2da90(1, 0)) {
			f_2db32(1, 0);
			g_6066184 |= 2;
			g_6064884.mode[0] = g_6064898[0].mode;
			g_6064884.mode[1] = g_6064898[1].mode;
			if (remaining > 5)
				timer = 5;
		}
		if (timer)
			timer--;
		else
			done = 1;
		f_e750(256, 160, g_6033788, 0);
		blinkTicks++;
		if ((unsigned short)blinkTicks % 64 == 0) {
			bright = !bright;
			if (bright)
				f_2a576(159, g_6033748, TITLE_PALETTE, 1, 68, 1, 63);
			else
				f_2a576(159, g_6033748, TITLE_PALETTE, 1, 64, 1, 63);
		}
		if (done) {
			if (g_6064750) {
				do {
					if (f_2b4e8())
						return 11;
				} while (g_6064750);
			}
			f_2b4e8();
			f_247ee();
			if (g_6066184) {
				f_29cc6(2, 10, 0, 6);
				k = 0;
				do {
					if (f_2b4e8()) {
						f_247ee();
						return 11;
					}
					k++;
				} while ((short)k < 10);
				{
					unsigned long frameCount = g_6065648;
					if (g_6065680 < frameCount)
						g_6065680 = frameCount;
				}
				return 13;
			} else {
				g_607953c++;
				if ((unsigned char)g_607953c >= 7)
					g_607953c = 1;
				switch ((unsigned char)g_607953c) {
				case 1:
				case 4:
					return 4;
				case 3:
				case 6:
				case 7:
					return 6;
				case 2:
				case 5:
					return 5;
				default:
					return 4;
				}
			}
		} else {
			f_10788();
		}
	}
}

#undef TITLE_PALETTE

/* The demo controller below supplies compiler context only. */
int f_15794(void)
{
	short code;
	short cnt;
	short fr;
	int tog;
	short side;
	short n20;
	char *tbl;
	struct field *p0;
	struct field *p1;
	long save;
	short off;
	short xx;

	code = 0;
	g_606487c = 1;
	*(char *)0x2405ffe8 = 19;
	*(char *)0x2405ffe9 = 100;
	f_2b1cc();
	if (f_2b4e8())
		return 11;
	f_21206();
	f_29cc6(4, 0, 0, 0);
	if (g_6064750) {
		do {
			if (f_2b4e8())
				return 11;
			if (f_149b4() == 1) {
				g_606487c = 0;
				return 12;
			}
		} while (g_6064750);
	}
	f_29f70();
	f_2ed06();
	f_2ed3e();
	f_2eeaa(7);
	f_2ece0();
	if (g_606003c == 0)
		f_2edb8();
	f_2f2cc();
	f_2f3dc();
	f_2ee38();
	f_175c4();
	f_85d8();
	g_6064884.b7 = 0;
	g_6064884.b8 = 0;
	f_2af5e(226, 10, d_67110);
	f_2af5e(236, 10, d_67390);
	f_2af5e(246, 10, d_67610);
	f_2af5e(157, 1, d_68410);
	f_1715c();
	p0 = &g_6064898[0];
	p1 = &g_6064898[1];
	p0->flags308 = 0x1004;
	p1->flags308 = 0x1004;
	g_6064884.we = -1;
	switch (g_6079538) {
	case 4:
		tbl = g_60337e7;
		cnt = 7;
		fr = 615;
		g_6064880 = 1;
		p0->mode = (p0->mode & 0xfff0) | 2;
		p1->mode = (p1->mode & 0xfff0) | 1;
		g_6079299 = 1;
		break;
	case 5:
		tbl = g_6034b97;
		cnt = 555;
		fr = 555;
		g_6064880 = 2;
		p0->mode = (p0->mode & 0xfff0) | 10;
		p1->mode = (p1->mode & 0xfff0) | 9;
		g_6079299 = 10;
		f_2af5e(15, 1, d_63ed0);
		f_2af5e(14, 1, d_63e90);
		f_20250();
		break;
	case 6:
		tbl = g_60341bf;
		cnt = 7;
		fr = 615;
		g_6064880 = 4;
		p0->mode = (p0->mode & 0xfff0) | 4;
		p1->mode = (p1->mode & 0xfff0) | 4;
		g_6079299 = 1;
		break;
	}
	save = g_60657a0;
	g_60657a0 = cnt;
	f_1340(0);
	g_60657a0 = fr;
	f_1340(1);
	g_60657a0 = save;
	f_2f7a(p0);
	f_2f7a(p1);
	f_2af5e(179, 1, d_67910);
	f_2af5e(202, 1, g_6033790);
	f_2a576(159, g_6033748, d_67910, 1, 64, 1, 63);
	tog = 0;
	n20 = 0;
	f_2774a(g_60661a6, 1);
	f_29c18(6);
	f_29cc6(0, 20, 0, 6);
	g_6060008 = 0;
	fr = 0;
	cnt = 0;
	for (;;) {
		if (f_2ba08(tbl, tbl + g_6060008 + 1260)) {
			code = 11;
			fr = 1141;
		}
		if (f_149b4() == 1) {
			f_2b1cc();
			f_1278();
			g_606487c = 0;
			f_2ed3e();
			f_2ed06();
			return 12;
		}
		cnt++;
		if (cnt >= 10 && g_6064750 == 0) {
			f_29f70();
			f_185f0(d_aa790, 108, 164, 157, 115);
			cnt = 0;
			side = 0;
			for (;;) {
				if (f_2ba08(tbl, tbl + g_6060008 + 1260)) {
					code = 11;
					fr = 1141;
				}
				fr++;
				f_96ac();
				f_e750(285, 218, g_6033788, 1);
				n20++;
				if (n20 % 64 == 0) {
					tog = !tog;
					f_2a576(159, g_6033748, d_67910, 1, tog ? 68 : 64, 1, 63);
				}
				if (f_149b4()) {
					code = 12;
					fr = 1141;
				}
				g_60657a0 += f_2beca(357) + 1;
				f_103d0();
				off = 164 - cnt;
				xx = 484 - cnt;
				if (side) {
					f_185f0(d_aa790, 108, off, 202, 115);
					f_185f0(d_aa790, 108, xx, 157, 115);
					xx = f_e39c(g_60337d0, 0);
					f_e490(160 + (-(xx + (xx < 0)) >> 1) - 0, 112, g_60337d0, 179);
				} else {
					f_185f0(d_aa790, 108, off, 157, 115);
					f_185f0(d_aa790, 108, xx, 202, 115);
					xx = f_e39c(g_60337d0, 0);
					f_e490(480 + (-(xx + (xx < 0)) >> 1) - 0, 112, g_60337d0, 179);
				}
				cnt++;
				if ((unsigned short)cnt > 320) {
					side ^= 1;
					cnt -= 320;
				}
				if ((unsigned short)fr > 1140)
					break;
			}
			p0->flags308 |= 0x80000000;
			p1->flags308 |= 0x80000000;
			if (code) {
				g_60657a0 += f_2beca(1192) + 1;
				f_2b1cc();
				f_1278();
				g_606487c = 0;
				f_2ed3e();
				f_2ed06();
				return code;
			}
			g_60657a0 += f_2beca(1192) + 1;
			if (g_6064750) {
				do {
					if (f_2ba08(tbl, tbl + g_6060008 + 1260)) {
						f_2b1cc();
						f_1278();
						g_606487c = 0;
						f_2ed3e();
						f_2ed06();
						return 11;
					}
				} while (g_6064750);
			}
			f_247ee();
			f_29cc6(2, 10, 0, 6);
			if (g_6064750) {
				do {
					if (f_2ba08(tbl, tbl + g_6060008 + 1260)) {
						f_2b1cc();
						f_1278();
						g_606487c = 0;
						f_2ed3e();
						f_2ed06();
						return 11;
					}
				} while (g_6064750);
			}
			f_2b1cc();
			f_1278();
			g_606487c = 0;
			f_2ed3e();
			f_2ed06();
			switch (g_6079538) {
			case 4:
				return 7;
			case 5:
				return 12;
			case 6:
				g_607953c = 0;
				return 10;
			}
		}
	}
}
