/* rom: 0x7c08 len: 0x330 func: f_7c08 flags: -macsave=1 -optimize=1 -speed */
/* Slide the READY and GO sprites, refresh the preview, then apply initial rotation. */
struct field {
	char pad0[0x2fc];
	unsigned char state;
	char pad2fd[3];
	short timer[2];
	char pad304[8];
	unsigned short mode;
	char id;
	char pad30f[5];
	short column;
	char pad316[0x362-0x316];
	unsigned char rotation;
	char pad363[0x388-0x363];
	unsigned char b388;
};
struct menu { char pad[7]; char active, player; };
struct piece {
	short x, y;
	unsigned char b4, pad5, b6, pad7, b8, b9;
	short w10;
};
extern struct piece d_a6e0c, d_a6e18;
extern unsigned long g_6064880;
extern struct menu g_6064884;
extern unsigned char g_606475a[];
extern void f_2efc(struct field *);
extern void f_2f68(struct field *, int);
extern void f_35a0(struct field *);
extern void f_2e6fc(short);
extern void f_1159c(struct piece *, long, long, unsigned char, short);
extern void f_11680(struct piece *, short, short, unsigned char, short, short, short, unsigned char);

void f_7c08(struct field *f)
{
	unsigned char id;
	unsigned long *global;

	id = f->id;
	if ((global = &g_6064880, f->mode) & 8) {
		if (!((*global) & 0x8000)) {
			f->b388 = 0;
			{
				struct field *call_field = f;
				f_2f68(call_field, 1);
			}
			(*global) &= ~0x800;
		}
	} else {
		if (g_6064884.player != f->id || !(g_6064884.active & 0xffu)) {
			if (!(f->mode & 0x1005))
				f_2efc(f);
		}
		switch (f->state) {
		case 0:
			f->state++;
			f->timer[0] = 10;
			f->timer[1] = 70;
			/* fall through */
		case 1:
			f_11680(&d_a6e0c, f->timer[1], f->column, 0, 110, 63 - f->timer[0] * 5, 63, 0);
			if (--f->timer[0] != 0)
				f->timer[1] += 5;
			else {
				f->state++;
				f->timer[0] = 30;
				f_2e6fc(29);
			}
			break;
		case 2:
			f_1159c(&d_a6e0c, f->timer[1], f->column, 0, 110);
			if (--f->timer[0] != 0) {
				/* Hold the sprite until the timer expires. */
			} else {
				f->state++;
				f->timer[0] = 10;
			}
			break;
		case 3:
			f_11680(&d_a6e0c, f->timer[1], f->column, 0, 110, f->timer[0] * 5 + 13, 63, 0);
			if (--f->timer[0] != 0)
				f->timer[1] += 5;
			else {
				f->state++;
				f->timer[0] = 10;
				f->timer[1] = 70;
			}
			break;
		case 4:
			f_11680(&d_a6e18, f->timer[1], f->column, 0, 110, 63 - f->timer[0] * 5, 63, 0);
			if (--f->timer[0] != 0)
				f->timer[1] += 5;
			else {
				f->state++;
				f->timer[0] = 30;
				f_2e6fc(16);
			}
			break;
		case 5:
			f_1159c(&d_a6e18, f->timer[1], f->column, 0, 110);
			if (--f->timer[0] != 0) {
				/* Hold the sprite until the timer expires. */
			} else {
				f->state++;
				f->timer[0] = 10;
			}
			break;
		case 6:
			f_11680(&d_a6e18, f->timer[1], f->column, 0, 110, f->timer[0] * 5 + 13, 63, 0);
			if (--f->timer[0] != 0)
				f->timer[1] += 5;
			else {
				f->b388 = 0;
				{
					struct field *call_field = f;
					f_2f68(call_field, 1);
				}
				(*global) &= ~0x800;
			}
			break;
		}
	}
	f_35a0(f);
	if (((*global) & 2) && f->timer[0] < 70) {
		unsigned long idx;
		unsigned char *keys = g_606475a;

		idx = id;
		/* SHC allocation hint for the widened input index. */
		if (0) idx = id + id;
		if (*(unsigned char *)((unsigned long)keys + idx) & 14) {
			unsigned char rotation;

			keys += idx;
			if (*keys & 10)
				rotation = (f->rotation + 1) % 4;
			else
				rotation = (f->rotation + 3) % 4;
			f->rotation = rotation;
		}
	}
}
