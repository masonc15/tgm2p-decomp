/* rom: 0xec0c len: 0x2f8 func: f_ec0c flags: -macsave=1 -optimize=1 -speed */
/* The VM draws three rows, with separate sprites for the four letters
 * at the reveal boundary. The five following commands share this unit. */
struct vm {
	char pad0[0x80];
	long regs[4];              /* 0x80 */
};
struct spr {
	char pad0[0x14];
	unsigned char b14;
	unsigned char b15;
	char pad1[0x1a - 0x16];
	short x1a;
	char pad2[0x40 - 0x1c];
};
struct s2 { char a, b; };
extern struct vm *g_606005c;
extern struct spr g_606006c[];
struct letter { char c; };
extern struct letter g_607930c[90];
extern struct s2 g_6079366[];
extern short g_607936e;
extern short g_603585a[];
extern struct s2 g_603343c;

extern short f_2bf58(void *, short, short);
extern long _divls(long, long);

#pragma inline(spr_bri)
static void spr_bri(short k, unsigned char a, unsigned char b)
{
	g_606006c[k].b14 = a;
	g_606006c[k].b15 = b;
}

#pragma inline(spr_depth)
static void spr_depth(short k)
{
	g_606006c[k].x1a = 0xfe;
}

/* Copy complete characters into the current 30-byte row. Draw the
 * changing letters separately, then draw all three strips at full depth. */
void f_ec0c(unsigned long a)
{
	long col;
	short spr;
	char (*line)[30];
	long row;
	short done;
	char *str;
	struct s2 bufs;
	char *buf;
	struct s2 *p;
	long i;
	long x;
	short y;

	p = &bufs;
	bufs = g_603343c;
	done = 0;
	str = (char *)g_606005c->regs[a];
	row = 0;
	col = row;
	i = col;
	x = 24;
	buf = &p->a;

	do {
		*(&line) = (char (*)[30])&g_607930c[(char)(row * 30)].c;
		y = 62 - (short)((short)row * 29);
		/* SHC ranks these uses before removing them. Keep the width table
		 * in R8, y in R9 and the fourth letter address at SP + 16. */
		if (0) {
			y = 62;
			y = y - (short)((short)row * 29);
			y = y - g_603585a[buf[0]];
			str = &g_6079366[3].a;
		}
		for (;; i++) {
			buf[0] = str[i];
			if (!buf[0]) {
				done++;
				break;
			}
			if (i <= g_607936e - 4) {
				(*line)[col] = buf[0];
				x += g_603585a[buf[0]];
				col++;
				((char *)line)[col] = 0;
				if (i == g_607936e - 4)
					((char *)line)[col] = 0;
			} else if (i == g_607936e - 3) {
				g_6079366[0].a = buf[0];
				spr = f_2bf58(&g_6079366[0].a, x, y);
				x += g_603585a[buf[0]];
				g_606006c[spr].x1a = 0xfe;
				spr_bri(spr, 63, 59);
			} else if (i == g_607936e - 2) {
				g_6079366[1].a = buf[0];
				spr = f_2bf58(&g_6079366[1].a, x, y);
				x += g_603585a[buf[0]];
				g_606006c[spr].x1a = 0xfe;
				spr_bri(spr, 63, 49);
			} else if (i == g_607936e - 1) {
				g_6079366[2].a = buf[0];
				spr = f_2bf58(&g_6079366[2].a, x, y);
				x += g_603585a[buf[0]];
				g_606006c[spr].x1a = 0xfe;
				spr_bri(spr, 63, 35);
			} else if (i == g_607936e) {
				g_6079366[3].a = buf[0];
				spr = f_2bf58(&g_6079366[3].a, x, y);
				x += g_603585a[buf[0]];
				g_606006c[spr].x1a = 0xfe;
				spr_bri(spr, 63, 20);
			} else
				break;
		}
		i++;
		row++;
		col = 0;
		x = 24;
	} while (row < 3);
	if (done == 3)
		g_606005c->regs[1] = 1;
	{
		char *rows_base;
		spr_depth(f_2bf58(rows_base = (char *)&g_607930c, 24, 62));
		spr_depth(f_2bf58(rows_base + 30, 24, 34));
		spr_depth(f_2bf58(rows_base + 60, 24, 4));
	}
}

void f_ee9c(unsigned long a)
{
	g_607936e = g_606005c->regs[a];
}

void f_eeb0(void)
{
}

void f_eeb4(void)
{
}

void f_eeb8(void)
{
}

void f_eebc(unsigned long a)
{
	long m = (unsigned char)(a >> 8);
	short d = a & 0xff;
	a &= 0xffff0000;
	g_606005c->regs[d] = (long)a / m;
}
