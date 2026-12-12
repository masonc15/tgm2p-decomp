/* rom: 0x15f10 len: 0x4ec func: f_15f10 flags: -macsave=1 -optimize=1 -speed */
/* Select the preview palette and draw a piece from its occupied cells. */
struct piece {
	short x;              /* 0x0 */
	short y;              /* 0x2: low 10 bits y, top 6 bits piece count */
	unsigned char b4;     /* 0x4 */
	unsigned char pad5;
	unsigned char b6;     /* 0x6 */
	unsigned char pad7;
	unsigned char b8;     /* 0x8 */
	unsigned char b9;     /* 0x9 */
	short w10;            /* 0xa */
};
struct field {
	char pad0[0xde];
	unsigned char height;      /* 0x0de */
	unsigned char width;       /* 0x0df */
	short pos[2];              /* 0x0e0 */
	char pad1[0x30c - 0xe4];
	unsigned short mode;       /* 0x30c */
	unsigned char b30e;        /* 0x30e */
	char pad2[0x314 - 0x30f];
	short shake[2];            /* 0x314 */
	char pad3[0x347 - 0x318];
	signed char b347;          /* 0x347 */
	char pad4[0x35c - 0x348];
	union {
		unsigned short w;
		unsigned char b[2];
	} u35c;                    /* 0x35c */
	short w35e;                /* 0x35e */
	short w360;                /* 0x360 */
	char b362;                 /* 0x362 */
	char pad5;
	short p364[3];             /* 0x364 */
	char pad6[0x37f - 0x36a];
	unsigned char b37f;        /* 0x37f */
	unsigned char b380;        /* 0x380 */
};
extern void f_2af5e(int, int, void *);
extern void f_11680(struct piece *, short, short, unsigned char, short, short, short, unsigned char);
extern long f_3f92(struct field *, long);
extern unsigned long f_2beca(unsigned long);
extern unsigned long g_6064880;
extern char d_64310[], d_65310[], d_64b10[], d_63f10[], d_64710[];
extern char *d_3b37c[];
extern short d_3b340[];
extern short d_3b356[];
extern unsigned char d_363cc[][4][4][4];
extern struct piece d_a5e1c[], d_a5e28[], d_a5d5c[];

void f_15f10(struct field *f, unsigned char k)
{
	unsigned short size;

	size = f->b30e == 0 ? 16 : 32;
	if (k) {
		if (f->mode & 10)
			f_2af5e(size, 16, d_3b37c[k - 1]);
		else
			f_2af5e(size, 16, d_3b37c[k - 1]);
	} else if (g_6064880 & 4)
		f_2af5e(size, 16, d_64310);
	else if (f->mode & 0x80)
		f_2af5e(size, 16, d_65310);
	else if (f->mode & 0x1000)
		f_2af5e(size, 16, d_64b10);
	else if (f->mode & 10)
		f_2af5e(size, 16, d_63f10);
	else if (f->mode & 1)
		f_2af5e(size, 16, d_64710);
}

/* Draw the active piece (0), next preview (1) or drop shadow (2). */
void f_15fae(struct field *f, unsigned char k, int draw)
{
	short x0, y0;
	char state_byte;
	int state;
	short piece;
	char rot;
	short units, cx, cy;
	short px, py, color, x, i, j, scale;
	long piece_flags;
	struct piece *frame;
	short palette;
	unsigned char *row;
	unsigned long mode;

	if (!draw)
		return;
	state_byte = f->u35c.w;
	x0 = f->shake[0] + f->pos[0];
	y0 = f->shake[1] + f->pos[1];
	if (k == 1) {
		state = state_byte;
		if (state == 8)
			piece = f->w35e;
		else
			piece = f->w360;
		if (((mode = g_6064880) & 2) && state == 10)
			rot = f->b362;
		else
			rot = 0;
		if (mode & 4)
			units = (short)((f->b30e == 0 ? 0x30000 : 0xa0000) >> 16);
		else
			units = 4;
		py = 0;
		if (piece & 0x200) {
			py = 16;
			units--;
		}
		px = units * 8 + x0 - (f->width / 2) * 8;
		py = y0 - (f->height + 3) * 8 - py;
		color = 9;
	} else {
		piece = f->w35e;
		rot = f->b362;
		cx = f->p364[0];
		cy = f->p364[2];
		if (piece & 0x200) {
			cy++;
			cx -= 2;
		}
		px = cx * 8 + x0 - (f->width / 2) * 8;
		py = (f->height - cy - 2) * 8 + y0 - (f->height - 2) * 8 - 6;
		color = f->b347 / 6;
		if (f->b347 % 6 > 0)
			color++;
		if (color <= 0)
			color = 0;
		else if (color >= 4)
			color = 4;
		color += 4;
	}
	if (k == 2) {
		piece = f->w35e;
		rot = f->b362;
		cx = f->p364[0];
		cy = (short)(f_3f92(f, 0x140000) >> 16);
		if (piece & 0x200) {
			cy++;
			cx -= 2;
		}
		px = cx * 8 + x0 - (f->width / 2) * 8;
		py = (f->height - cy - 2) * 8 + y0 - (f->height - 2) * 8 - 6;
		color = 4;
	}
	piece_flags = piece;
	if ((unsigned long)piece_flags & 0x400)
		frame = d_a5e1c;
	else if ((unsigned long)piece_flags & 0x2000) {
		frame = d_a5e28;
		if (k == 1)
			frame += f->b380 - 1;
		else
			frame += f->b37f - 1;
	} else
		frame = d_a5d5c;
	if (piece_flags & 0x2000) {
		if (k == 1)
			palette = d_3b356[f->b380 - 1];
		else
			palette = d_3b356[f->b37f - 1];
	} else if (piece_flags & 0x800)
		palette = 48;
	else if (piece_flags & 0x400)
		palette = 0x80;
	else if (piece_flags & 0x100)
		palette = d_3b340[f_2beca(7)];
	else
		palette = d_3b340[(piece_flags & 15) - 2];
	/* SHC allocation hint. Keep the color in r12 across the row loop. */
	if (0) color = color + color;
	color += palette;
	if (piece_flags & 0x200) {
		units = 2;
		scale = 127;
	} else {
		units = 1;
		scale = 63;
	}
	piece &= 15;

	for (i = 0; i < 4; i++) {
		row = d_363cc[piece][i][rot];
		j = 0;
		x = px;
		for (; j < 4; row++, j++, x = x + units * 8) {
			if (*row)
				f_11680(frame, py, x, color, 100, scale, scale, 0);
		}
		py += units * 8;
	}
}
