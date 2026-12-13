/* rom: 0x238a8 len: 0x54 func: f_238a8 flags: -macsave=1 -optimize=1 -speed */
struct node {
	unsigned char v;           /* 0x0 */
	char pad1[3];
	struct node *prev;         /* 0x4 */
	struct node *next;         /* 0x8 */
};
extern struct node g_6077608[16];

/* The scratch table holds sixteen 12-byte nodes. SHC keeps separate
 * copies of its address for the splice and the final back link. */
#define STRIDE sizeof(struct node)
#define FIRST_BYTE (&g_6077608[0].v)
#define AT(off) ((struct node *)((unsigned int)FIRST_BYTE + (off)))
#define NODE_AT(off) ((struct node *)((unsigned int)g_6077608 + (off)))
#define LEFT_OFF(n) ((unsigned char)((n) * STRIDE))
#define RIGHT_OFF(n) ((short)((n) * STRIDE))

/* Cut after node 13 and insert the pair 14, 15 after node n - 1. */
void f_238a8(register int n)
{
	g_6077608[13].next = 0;
	n--;
	AT(LEFT_OFF(n))->next = AT(14 * STRIDE);
	AT(14 * STRIDE)->prev = AT(LEFT_OFF(n));
	AT(15 * STRIDE)->next = AT(RIGHT_OFF(n)) + 1;
	(NODE_AT(RIGHT_OFF(n)) + 1)->prev = NODE_AT(15 * STRIDE);
}
