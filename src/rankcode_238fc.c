/* rom: 0x238fc len: 0x60c func: f_238fc flags: -macsave=1 -optimize=1 -speed */
/* Build the 16-character ranking code and draw it as two rows of eight.
 * The table in shared scratch RAM is a ring of 12-byte nodes. */
struct node {
	unsigned char v;           /* 0x0 */
	char pad1[3];
	struct node *prev;         /* 0x4 */
	struct node *next;         /* 0x8 */
};
typedef struct node Ring[16];

struct rec {
	char pad00[0x14];
	unsigned char name[3];     /* 0x14 */
	char pad17[60 - 0x17];
};
struct player {
	char pad000[0x30c];
	unsigned short w30c;       /* 0x30c */
	char b30e;                 /* 0x30e */
	char pad30f[0x314 - 0x30f];
	short w314;                /* 0x314 */
	char pad316[0x322 - 0x316];
	unsigned short w322;       /* 0x322 */
	char pad324[0x330 - 0x324];
	unsigned long l330;        /* 0x330 */
	char pad334[0x339 - 0x334];
	unsigned char b339;        /* 0x339 */
	unsigned char g[6];        /* 0x33a */
	char pad340[0x354 - 0x340];
	unsigned long l354;        /* 0x354 */
	char pad358[0x38a - 0x358];
	unsigned short w38a;       /* 0x38a */
	char pad38c[0x3a1 - 0x38c];
	char b3a1;                 /* 0x3a1 */
	char code[16];             /* 0x3a2 */
};
extern struct {
	Ring nodes;
} g_6077608;
extern struct rec g_60794c0[2];
extern char d_3b5fc[];
extern char d_3b6fc[];
extern int f_2beca(int);
extern void f_e750(int, int, char *, int);

void f_238fc(struct player *p)
{
	struct node *n;
	Ring *ring;
	unsigned char *q;
	int i;
	int r, k;
	int bits;
	unsigned int sum;
	unsigned int t;
	unsigned int v;
	unsigned int cs;
	char *s;
	unsigned char *c;

	n = g_6077608.nodes;
	q = (unsigned char *)&g_60794c0[p->b30e];
	n[0].prev = &n[15];
	/* The long increment form raises the priority of i in SHC. */
	for (i = 0; i < 15; i = i + 1) {
		g_6077608.nodes[i].v = 0;
		g_6077608.nodes[i].next = &g_6077608.nodes[i + 1];
		g_6077608.nodes[i + 1].prev = &g_6077608.nodes[i];
	}
	/* Close the ring through the first node. Indexing
	 * the ring here keeps the checksum initializer an immediate. */
	ring = &g_6077608.nodes;
	g_6077608.nodes[15].next = &(*ring)[0];

	/* Sum the three initials from this player's record. */
	q += sizeof(g_60794c0[0].pad00);
	sum = 0;
	c = q;
	sum += c[0];
	sum += c[1];
	sum += c[2];

	/* Split the random seed and six two-bit values across nibbles. */
	r = f_2beca(32);
	g_6077608.nodes[15].v = r & 15;
	g_6077608.nodes[14].v = (r >> 4) & 1;
	bits = p->g[5] & 3;
	g_6077608.nodes[14].v |= bits << 1;
	t = p->g[4] & 3;
	g_6077608.nodes[14].v |= (t & 1) << 3;
	g_6077608.nodes[11].v = (t >> 1) & 1;
	bits = p->g[3] & 3;
	g_6077608.nodes[11].v |= bits << 1;
	t = p->g[2] & 3;
	g_6077608.nodes[11].v |= (t & 1) << 3;
	g_6077608.nodes[10].v = (t >> 1) & 1;
	bits = p->g[1] & 3;
	g_6077608.nodes[10].v |= bits << 1;
	t = p->g[0] & 3;
	g_6077608.nodes[10].v |= (t & 1) << 3;
	g_6077608.nodes[9].v = (t >> 1) & 1;

	if (p->w30c & 1)
		v = p->l330;
	else {
		v = p->l354;
		if (v > 0xd2f0)
			v = 0xd2f1;
	}
	bits = v & 7;
	bits <<= 1;
	g_6077608.nodes[9].v |= bits;
	bits = (v >> 3) & 15;
	g_6077608.nodes[8].v = bits;
	bits = (v >> 7) & 15;
	g_6077608.nodes[7].v = bits;
	bits = (v >> 11) & 15;
	g_6077608.nodes[6].v = bits;
	bits = (v >> 15) & 15;
	g_6077608.nodes[5].v = bits;
	g_6077608.nodes[4].v = (v >> 19) & 1;

	k = 0;
	if (p->w30c & 0x1000) {
		if (p->b3a1) {
			if (p->w322 == 999) {
				if (p->b339 & 0x20)
					k = 2;
				else
					k = 1;
			}
		} else if (p->w322 == 500) {
			if (p->b339 & 0x20)
				k = 2;
			else
				k = 1;
		}
	} else if (p->w30c & 1) {
		if (p->w322 == 300) {
			if (p->b339 & 0x20)
				k = 2;
			else
				k = 1;
		}
	} else if (p->w322 == 999) {
		if (p->b339 & 0x20)
			k = 2;
		else
			k = 1;
	}
	g_6077608.nodes[4].v |= k << 1;
	bits = (p->w322 & 1) << 3;
	g_6077608.nodes[4].v |= bits;
	bits = (p->w322 >> 1) & 15;
	g_6077608.nodes[3].v = bits;
	bits = (p->w322 >> 5) & 15;
	g_6077608.nodes[2].v = bits;
	bits = (p->w322 >> 9) & 1;
	g_6077608.nodes[1].v = bits;
	k = p->w38a;
	g_6077608.nodes[1].v |= (k & 7) << 1;
	g_6077608.nodes[0].v = ((unsigned int)k >> 3) & 3;
	/* k still holds w38a here, as in the ROM */
	if (p->w30c & 0x1000)
		k = 3;
	if (p->w30c & 0x80)
		k = 2;
	if (p->w30c & 2)
		k = 1;
	if (p->w30c & 1)
		k = 0;
	g_6077608.nodes[0].v |= k << 2;

	/* The two checksum nibbles occupy nodes 12 and 13. */
	cs = 0;
	for (i = 0; i < 12; i = i + 1)
		cs += g_6077608.nodes[i].v;
	cs += g_6077608.nodes[15].v;
	cs += g_6077608.nodes[14].v;
	cs += sum;
	cs = (unsigned char)cs;
	g_6077608.nodes[13].v = cs & 15;
	g_6077608.nodes[12].v = (cs >> 4) & 15;

	/* Scramble the first twelve values, then read the circular list
	 * from the position selected by the initials. */
	for (i = 0; i < 12; i++) {
		g_6077608.nodes[i].v += d_3b5fc[r];
		g_6077608.nodes[i].v %= 20;
		r = r + 1;
		r %= 256;
	}
	n = &g_6077608.nodes[sum & 15];
	i = 0;
	s = p->code;
	for (; i < 16; i++, s = s + 1) {
		*s = d_3b6fc[n->v % 20];
		n = n->next;
	}
}

void f_23e3e(struct player *p)
{
	int i, j, x;
	char *s;
	char buf[2];

	for (i = 0; i < 2; i++) {
		j = 0;
		x = 0;
		s = &p->code[i * 8];
		for (; j < 8; j++) {
			buf[0] = *s++;
			buf[1] = 0;
			f_e750(p->w314 + x - 40, i * 12 + 150, buf, 1);
			x = x + 10;
		}
	}
}
