/* rom: 0x163fc len: 0xd60 func: f_163fc flags: -macsave=1 -optimize=1 -speed */
/* Draw occupied cells directly or queue them in batches. */
struct frame {
	short y;
	short x;
	short w4;
	short w6;
	unsigned char pal;
	char b9;
	short w10;
};
struct cell {
	unsigned short w;
	signed char b2;
	unsigned char b3;
	short timer;
};
struct field {
	struct cell *cells;        /* 0x000 */
	char pad0[0xde - 4];
	unsigned char height;      /* 0x0de */
	unsigned char width;       /* 0x0df */
	short pos[2];              /* 0x0e0 */
	char pad1[0x2f8 - 0xe4];
	struct field *other;       /* 0x2f8 */
	char pad2[0x308 - 0x2fc];
	unsigned long l308;        /* 0x308 */
	unsigned short mode;       /* 0x30c */
	unsigned char b30e;        /* 0x30e */
	char pad3[0x314 - 0x30f];
	short shake[2];            /* 0x314 */
	char pad4[0x379 - 0x318];
	unsigned char b379;        /* 0x379 */
};
extern void f_1159c(struct frame *, short, short, unsigned char, short);
extern unsigned long g_6064880;
extern struct frame d_a5d44[], d_a5d38[], d_a5d50[], d_a5d5c, d_a5e28[], d_a5e1c[];
extern struct frame d_a5d68[], d_a5d74[], d_a5d80[], d_a5d8c[], d_a5d98[], d_a5da4[], d_a5db0[];
extern struct frame d_a5dbc[], d_a5dc8[], d_a5dd4[], d_a5de0[], d_a5dec[], d_a5df8[], d_a5e04[], d_a5e10[];
extern struct frame d_a7334[], d_a7328[];
extern struct frame g_6077608[];
extern short d_3b340[], d_3b356[];

void f_163fc(struct field *f)
{
	short x0, y0;
	struct frame *frm;
	short size;
	int width;
	unsigned short py;
	short x;
	short row, col;
	unsigned short cell;
	unsigned short mask;
	unsigned short w;
	short n;
	short pal;
	unsigned short lv;

	x0 = f->shake[0] + f->pos[0];
	y0 = f->shake[1] + f->pos[1];
	if (g_6064880 & 4) {
		frm = d_a5d44;
		size = 16;
	} else {
		if (f->mode & 10)
			frm = d_a5d38;
		else
			frm = d_a5d50;
		if (f->b30e == 0)
			size = 16;
		else
			size = 32;
	}
	f_1159c(frm, y0, x0, size, 80);
	py = y0 - (f->height - 1) * 8 - 6;
	for (row = 0; row < f->height; row++) {
		x = x0 - (f->width / 2) * 8;
		for (col = 0; col < f->width; col++) {
			cell = f->cells[(f->height - row - 1) * f->width + col].w;
			switch (cell & 15) {
			case 0:
			case 1:
				break;
			default:
				/* SHC allocation hint for the special frame flag. */
				if (0) mask = 0x2000;
				/* Each bit marks a neighboring empty cell. */
				mask = 0;
				if (row != 0 && !f->cells[(f->height - row - 2) * f->width + col].w)
					mask = 2;
				if (row != f->height - 1 && !f->cells[(f->height - row) * f->width + col].w)
					mask |= 1;
				if (col != 1 && !f->cells[(f->height - row - 1) * f->width + col - 1].w)
					mask |= 4;
				width = f->width;
				if (col != width - 2 && !f->cells[(f->height - row - 1) * width + (col + 1)].w)
					mask |= 8;
				frm = &d_a5d5c;
				if (f->other->b379 != 3 && f->b379 != 0xff) {
					switch (mask) {
					case 4: frm = d_a5d68; break;
					case 1: frm = d_a5d74; break;
					case 8: frm = d_a5d80; break;
					case 2: frm = d_a5d8c; break;
					case 5: frm = d_a5d98; break;
					case 9: frm = d_a5da4; break;
					case 10: frm = d_a5db0; break;
					case 6: frm = d_a5dbc; break;
					case 13: frm = d_a5dc8; break;
					case 11: frm = d_a5dd4; break;
					case 14: frm = d_a5de0; break;
					case 7: frm = d_a5dec; break;
					case 3: frm = d_a5df8; break;
					case 12: frm = d_a5e04; break;
					case 15: frm = d_a5e10; break;
					default: frm = &d_a5d5c; break;
					}
				}
				if (cell & 0x2000) {
					frm = d_a5e28;
					frm += f->cells[(f->height - row - 1) * f->width + col].b3 - 1;
				}
				if (cell & 0x80) {
					n = (cell & 0x70) >> 4;
					pal = 0x89;
					if (--n == 0)
						w = cell & 0xff7f;
					else {
						w = cell & 0xff8f;
						w |= n << 4;
					}
					f->cells[(f->height - row - 1) * f->width + col].w = w;
				} else {
					w = cell & 15;
					pal = d_3b340[w - 2] + 5;
					if (f->b379 == 0xff) {
						lv = f->cells[(f->height - row - 1) * f->width + col].b2;
						if (lv > 5)
							lv = 5;
						pal -= lv;
					} else {
						if (cell & 0x400) {
							frm = d_a5e1c;
							pal = 0x89;
						}
						if (cell & 0x2000)
							pal = d_3b356[f->cells[(f->height - row - 1) * f->width + col].b3 - 1] + 5;
						if (f->other->b379 == 3) {
							if (f->cells[row * f->width + col].b2 >= 0 && f->cells[row * f->width + col].b2 <= 9) {
								pal += f->cells[row * f->width + col].b2;
								pal--;
							} else
								pal = 0x89;
						}
					}
				}
				if (cell & 0x4000)
					break;
				f_1159c(frm, py, x, pal, 80);
				break;
			}
			x += 8;
		}
		py += 8;
	}
	if (g_6064880 & 4)
		frm = d_a7334;
	else
		frm = d_a7328;
	f_1159c(frm, y0, x0, 0x94, 60);
}

/* Queue cells, then submit at most 31 frames per call. */
void f_16938(struct field *f)
{
	short x0, y0;
	short count;
	struct frame *buf;
	struct frame *frm;
	struct frame *wide;
	short size;
	int width;
	unsigned short py;
	short py10;
	short x;
	short row, col;
	unsigned short cell;
	short mask;
	unsigned short w;
	short n;
	short pal;
	short lv;
	short flag;

	count = 0;
	buf = g_6077608;
	x0 = f->shake[0] + f->pos[0];
	y0 = f->shake[1] + f->pos[1];
	if (g_6064880 & 4) {
		frm = d_a5d44;
		size = 16;
	} else {
		wide = d_a5d38 + 2;
		if (f->mode & 0x1000)
			frm = wide;
		else if (f->mode & 0x8a)
			frm = d_a5d38;
		else
			frm = wide;
		if ((f->l308 & 1) && (f->mode & 4))
			frm = d_a5d38;
		if (f->b30e == 0)
			size = 16;
		else
			size = 32;
	}
	/* SHC allocation hint for the shared size on both paths. */
	if (0) size = 16;
	f_1159c(frm, y0, x0, size, 80);
	flag = (f->l308 & 4) == 0;
	py = y0 - (f->height - 1) * 8 - 6;
	for (row = 0; row < f->height; row++) {
		x = x0 - (f->width / 2) * 8;
		col = 0;
		py10 = py & 0x3ff;
		for (; col < f->width; col++) {
			cell = f->cells[(f->height - row - 1) * f->width + col].w;
			switch (cell & 15) {
			case 0:
			case 1:
				break;
			default:
				/* SHC allocation hint for the column and queue cursor. */
				if (0) {
					if (col) buf += 31;
				}
				mask = 0;
				if (row != 0 && !f->cells[(f->height - row - 2) * f->width + col].w)
					mask = 2;
				if (row != f->height - 1 && !f->cells[(f->height - row) * f->width + col].w)
					mask |= 1;
				if (col != 1 && !f->cells[(f->height - row - 1) * f->width + col - 1].w)
					mask |= 4;
				width = f->width;
				if (col != width - 2 && !f->cells[(f->height - row - 1) * width + (col + 1)].w)
					mask |= 8;
				frm = &d_a5d5c;
				if (f->other->b379 != 3 && f->b379 != 0xff && !(cell & 0x1000)) {
					if (flag == 0) {
						switch (mask) {
						case 4: frm = d_a5d68; break;
						case 1: frm = d_a5d74; break;
						case 8: frm = d_a5d80; break;
						case 2: frm = d_a5d8c; break;
						case 5: frm = d_a5d98; break;
						case 9: frm = d_a5da4; break;
						case 10: frm = d_a5db0; break;
						case 6: frm = d_a5dbc; break;
						case 13: frm = d_a5dc8; break;
						case 11: frm = d_a5dd4; break;
						case 14: frm = d_a5de0; break;
						case 7: frm = d_a5dec; break;
						case 3: frm = d_a5df8; break;
						case 12: frm = d_a5e04; break;
						case 15: frm = d_a5e10; break;
						default: frm = &d_a5d5c; break;
						}
					}
				}
				if (cell & 0x2000) {
					frm = d_a5e28;
					frm += f->cells[(f->height - row - 1) * f->width + col].b3 - 1;
				}
				if (cell & 0x80) {
					n = (cell & 0x70) >> 4;
					pal = 0x89;
					if (--n == 0)
						w = cell & 0xff7f;
					else {
						w = cell & 0xff8f;
						w |= n << 4;
					}
					f->cells[(f->height - row - 1) * f->width + col].w = w;
				} else {
					w = cell & 15;
					pal = d_3b340[w - 2] + 5;
					if (f->b379 == 0xff) {
						if (cell & 0x2000)
							pal = d_3b356[f->cells[(f->height - row - 1) * f->width + col].b3 - 1] + 5;
						lv = f->cells[(f->height - row - 1) * f->width + col].b2;
						if (lv > 5)
							lv = 5;
						pal -= lv;
					} else {
						if (cell & 0x400) {
							frm = d_a5e1c;
							pal = 0x89;
						}
						if (cell & 0x2000)
							pal = d_3b356[f->cells[(f->height - row - 1) * f->width + col].b3 - 1] + 5;
						if (f->other->b379 == 3 || f->other->b379 == 19) {
							if (f->cells[row * f->width + col].b2 >= 0 && f->cells[row * f->width + col].b2 <= 9) {
								if (cell & 0x400)
									pal = 0x80;
								else if (cell & 0x2000)
									pal = d_3b356[f->cells[(f->height - row - 1) * f->width + col].b3 - 1];
								else
									pal = d_3b340[w - 2];
								pal += f->cells[row * f->width + col].b2;
							} else
								pal = 0x89;
						} else if (cell & 0x1000) {
							if (f->cells[(f->height - row - 1) * f->width + col].timer != 0) {
								f->cells[(f->height - row - 1) * f->width + col].timer--;
								if (f->cells[(f->height - row - 1) * f->width + col].timer < 10)
									pal -= 5 - f->cells[(f->height - row - 1) * f->width + col].timer / 2;
							} else {
								f->cells[(f->height - row - 1) * f->width + col].w |= 0x4000;
								pal = d_3b340[w - 2];
							}
						}
					}
				}
				if ((cell & 0x1000) && f->cells[(f->height - row - 1) * f->width + col].timer == 0)
					break;
				if (cell & 0x4000)
					break;
				*buf = *frm;
				buf->x = (x & 0x3ff) | 0x400;
				buf->y = py10;
				buf->pal = pal;
				buf++;
				count++;
				break;
			}
			x += 8;
		}
		py += 8;
	}
	buf = g_6077608;
	while (count != 0) {
		if (count > 31)
			n = 31;
		else
			n = count;
		buf->x &= 0x3ff;
		buf->x |= (unsigned short)n << 10;
		f_1159c(buf, 0, 0, 0, 80);
		buf += (unsigned short)n;
		count -= n;
	}
	if (g_6064880 & 4)
		frm = d_a7334;
	else
		frm = d_a7328;
	f_1159c(frm, y0, x0, 0x94, 60);
}
