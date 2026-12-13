/* rom: 0xf200 len: 0x3cc func: f_f200 flags: -macsave=1 -optimize=1 -speed */
/* Sprite commands and the two rotation variants. The fifteen functions
 * at f4dc through f514 are empty callbacks in the original program. */
/* The two argument tails preserve the original register ABI. f_2c6fc
 * consumes low16 of the long coordinate/mode arguments; its short result
 * is ignored by this void VM handler. */
struct obj {
	char pad0[0x1a];
	short x1a;                 /* 0x1a */
	char pad1[0x31 - 0x1c];
	unsigned char b31;         /* 0x31 */
	char pad2[0x34 - 0x32];
	short x34;                 /* 0x34 */
};
struct vm {
	char pad0[0x20];
	struct obj *obj;           /* 0x20 */
	char pad1[0x80 - 0x24];
	long regs[1];              /* 0x80 */
};
struct spr {
	char pad0[0x18];
	short x18;                 /* 0x18 */
	char pad1[0x1c - 0x1a];
	unsigned char b1c;         /* 0x1c */
	char pad2[0x22 - 0x1d];
	short x22;                 /* 0x22 */
	char pad3[0x40 - 0x24];
};
extern struct vm *g_606005c;
extern struct spr g_606006c[];
extern long g_6060004;
extern void f_2c3ca(long);
extern short f_2ce54(long, long, long, long);
extern short f_2c042(long, long, long);
extern short f_2443c(void (*)(void), unsigned short, short, short, short, short, short, short);
extern void f_2418e(struct vm *, void (*)(void), long, long, long);
extern void f_29c50(long);
extern short f_2cf62(long, long, long);
extern void f_2c6fc(long *, long, long, long);

void f_f200(unsigned long a)
{
	register long *tbl = (long *)g_606005c->regs[a];
	short y = g_606005c->regs[a + 1];
	short x = g_606005c->regs[a + 2];
	register short k = g_606005c->regs[a + 3];
	register long *e;
	register long v0;
	long v3;
	register short spr;

	tbl += y * 21;
	e = (long *)tbl[x];
	v0 = e[k];
	v3 = e[k + 3];

	if (g_6060004) {
		f_2c3ca(15);
		spr = f_2ce54(v3, 65, 15, 0);
	} else
		spr = f_2c042(v0, 20, 68);
	{
		short zero = 0;
		struct spr *s = &g_606006c[spr];

		s->x18 = zero;
		s->x22 = zero;
	}
}

void f_f292(void)
{
}

void f_f296(void)
{
}

/* Immediate rotation. Check the raw angle before treating zero as a
 * full turn. Keep the high field ahead of the frame count for SHC. */
void f_f29a(long a)
{
	short angle = (a & 0xff0000) >> 16;
	short reverse = 0;
	struct obj *o = g_606005c->obj;
	long frames = (short)a;
	short current = o->b31;
	short distance;
	long delta;
	long p0, p1, p3;
	void (*p2)(void);

	if (frames > 0 && current != angle) {
		o->x1a |= 2;
		if (!angle)
			a = angle | 0x100;
		else
			a = (unsigned char)angle;

		/* SHC ranks this use of the expanded target before folding it. */
		if (0)
			a = (short)a;
		distance = (short)a - current;
		if (distance < 0) {
			reverse = 1;
			distance = distance < 0 ? -distance : distance;
		} else if ((distance < 0 ? -distance : distance) > 128) {
			if ((distance < 0 ? -distance : distance) >= 0x100)
				goto finish;
			reverse = 1;
			distance = 0xff - distance;
		}

	finish:
		angle = (unsigned char)distance;
		/* Keep the narrowed step in R5 until the signed conversion. */
		if (0)
			angle = distance < 0 ? -distance : distance;
		distance = angle;
		delta = distance;

		/* Addressing the first two words gives both task calls the
		 * original stack layout. */
		*(&p1) = ((unsigned char)delta << 8) | (frames << 16) | (unsigned char)current;
		*(&p0) = ((delta << 8) / frames) << 16;
		p3 = (o->x34 << 16) | reverse;
		f_2443c(p2 = f_f296, 16, 0, 0, 0, 0, o->x34, 0);
		f_2418e(g_606005c, p2, p1, p0, p3);
	}
}

/* Register rotation. Compare the expanded target and clear the busy
 * flag if there is no rotation to schedule. */
void f_f3a2(unsigned long a)
{
	long angle = ((g_606005c->regs[a] & 0xffff0000) >> 16);
	short frames = g_606005c->regs[a];
	struct obj *o = g_606005c->obj;
	short reverse = 0;
	short current;
	long goal;
	short distance;
	short step;
	long delta;
	long p0, p1, p3;
	void (*p2)(void);

	o->x1a |= 2;
	goal = (angle == 0) ? ((short)angle | 0x100) : (unsigned char)angle;
	current = g_606005c->obj->b31;

	/* Rank the object ahead of the current angle. Only the early
	 * return below performs the clear. */
	if (0)
		o->x1a &= 0xfffd;
	if (frames <= 0 || current == (short)goal) {
		o->x1a &= 0xfffd;
		return;
	}
	distance = (short)goal - current;
	if (distance < 0) {
		reverse = 1;
		distance = distance < 0 ? -distance : distance;
	} else if ((distance < 0 ? -distance : distance) > 128) {
		if ((distance < 0 ? -distance : distance) >= 0x100)
			goto finish;
		reverse = 1;
		distance = (unsigned char)(0xff - distance);
	}

finish:
	distance = (unsigned char)distance;
	step = distance;
	delta = step;
	*(&p1) = ((unsigned char)delta << 8) | (frames << 16) | (unsigned char)current;
	*(&p0) = ((delta << 8) / frames) << 16;
	p3 = (o->x34 << 16) | reverse;
	f_2443c(p2 = f_f296, 16, 0, 0, 0, 0, o->x34, 0);
	f_2418e(g_606005c, p2, p1, p0, p3);
}

void f_f4c6(unsigned long a)
{
	f_29c50(g_606005c->regs[a]);
}

void f_f4dc(void)
{
}

void f_f4e0(void)
{
}

void f_f4e4(void)
{
}

void f_f4e8(void)
{
}

void f_f4ec(void)
{
}

void f_f4f0(void)
{
}

void f_f4f4(void)
{
}

void f_f4f8(void)
{
}

void f_f4fc(void)
{
}

void f_f500(void)
{
}

void f_f504(void)
{
}

void f_f508(void)
{
}

void f_f50c(void)
{
}

void f_f510(void)
{
}

void f_f514(void)
{
}

void f_f518(unsigned long a)
{
	short x = g_606005c->regs[1];
	short y = g_606005c->regs[2];
	short spr = f_2cf62(g_606005c->regs[3], x, y);

	g_606006c[spr].b1c = (g_606006c[spr].b1c & 0x8f) | (a << 4);
	g_606006c[spr].x18 = 2;
	g_606006c[spr].x22 = 0;
}

void f_f574(unsigned long a)
{
	long x = g_606005c->regs[a + 1];
	long y = g_606005c->regs[a + 2];

	f_2c6fc(&g_606005c->regs[a], x, y, 2);
}
