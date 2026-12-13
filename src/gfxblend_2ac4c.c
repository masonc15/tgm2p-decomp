/* rom: 0x2ac4c len: 0x374 func: f_2ac4c flags: -macsave=1 -optimize=1 -speed */
/* Deferred palette blend and the following copy task setter. */
typedef struct {
	short c[32];
} SPAL;
#define SPALS ((SPAL *)0x24040000)

/* The task packs the blend weight, palette count and start index in a.
 * Both register declarations on b and n control SHC's channel allocation. */
void f_2ac4c(long a, register long b, long c)
{
	unsigned long *s1 = (unsigned long *)b;
	unsigned long *s2 = (unsigned long *)c;
	char t = a >> 24;
	register unsigned char n = (unsigned long)a >> 16;
	unsigned char pal = a;
	short i;
	register short j;
	register unsigned long out;
	unsigned long c1, c2;
	unsigned char x1, x2;
	union {
		unsigned long words[16];
		short halves[32];
	} buf;

	for (i = 0; i < n; i++) {
		for (j = 0; j < 16; j++) {
			out = 0;
			/* Keep each source word for green and blue when extracting red. */
			x1 = 0xfc & ((c1 = *(unsigned long *)((int)s1 + j * 4)) >> 24);
			x2 = 0xfc & ((c2 = *(unsigned long *)((int)s2 + j * 4)) >> 24);
			out |= ((unsigned long)((64 - t) * x1 + x2 * t) << 18) & 0xfc000000;

			x1 = 0xfc & (c1 >> 16);
			x2 = 0xfc & (c2 >> 16);
			out |= (((64 - t) * x1 + x2 * t) << 10) & 0xfc0000;
			x1 = 0xfc & (c1 >> 8);
			x2 = 0xfc & (c2 >> 8);
			out |= (((64 - t) * x1 + x2 * t) << 2) & 0xfc00;
			*(unsigned long *)((int)buf.words + j * 4) = out;
		}

		/* Recompute the destination row and upload 32 halfwords. */
		for (j = 0; j < 32; j++)
			(SPALS + pal)[i].c[j] = buf.halves[j];
		s1 += 16;
		s2 += 16;
	}
}

struct task {
	void (*func)();
	long a;
	long b;
	long c;
};
extern struct task g_6064350[];
extern unsigned short g_606434c;
extern void f_2afc0(long a, long b, long c);

void f_2af5e(unsigned char pal, unsigned char n, long *src)
{
	g_6064350[g_606434c].func = f_2afc0;
	g_6064350[g_606434c].a = pal;
	g_6064350[g_606434c].b = n;
	g_6064350[g_606434c++].c = (long)src;
}
