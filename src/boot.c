/* rom: 0x400 len: 0x380 func: f_400 flags: --sh2cc=1.1.0 --clear-xor --save-pair --reserve 7 */
/* Power-on checks and the ROM exception entries. All offsets used by the
 * tests and by the two backwards copies are byte offsets. */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef signed char s8;
enum { PASS = 0x35530f0f };

extern void f_780(void);
extern volatile u32 g_6060028, g_606002c, g_6060030;
extern volatile u32 g_60775a8[6], g_60b13c0;
extern const u32 d_4;
extern const u32 d_313fc, d_31400;
extern const u32 d_31404, d_31408, d_3140c;
extern const u32 d_31410, d_31414, d_31418;

/* ROM-resident hardware and image descriptors. The divider control
 * pair and both BSS boundaries are present but not read by this reset. */
static void (*const start)(void) = f_780;
static volatile u32 *const ticks = &g_6060028;
static volatile u32 *const frames = &g_606002c;
static volatile u32 *const ready = &g_6060030;
static volatile u32 *const results = g_60775a8;
static volatile u32 *const seed_slot = &g_60b13c0;
static volatile u32 *const divider = (volatile u32 *)0xffffff08u;
static const u32 divider_mode = 1;
static volatile u32 *const bcr1 = (volatile u32 *)0xffffffe0u;
static volatile u32 *const bcr2 = (volatile u32 *)0xffffffe4u;
static volatile u32 *const wcr = (volatile u32 *)0xffffffe8u;
static volatile u32 *const mcr = (volatile u32 *)0xffffffecu;
static volatile u32 *const rtcsr = (volatile u32 *)0xfffffff0u;
static volatile u32 *const rtcor = (volatile u32 *)0xfffffff8u;
static volatile u8 *const ccr = (volatile u8 *)0xfffffe92u;
static const u32 *const bss_first = &d_313fc;
static const u32 *const bss_limit = &d_31400;
static const u32 *const code_to = &d_31408;
static const u32 *const code_from = &d_31404;
static const u32 *const code_length = &d_3140c;
static const u32 *const data_to = &d_31414;
static const u32 *const data_from = &d_31410;
static const u32 *const data_length = &d_31418;

#pragma sh2cc startup(f_400, f_674, f_67a, f_680, f_686)
#pragma sh2cc entry(f_658)
#pragma sh2cc interrupt(f_6ac, f_6dc, f_710)
#pragma sh2cc global_register(entropy=R12)
u32 entropy;

void f_400(void)
{
    _builtin_set_cr(_builtin_get_cr() | 0xf0);
    *bcr1 = 0xa55a02e2u;
    *bcr2 = 0xa55a00e4u;
    *wcr = 0xa55a157fu;
    *mcr = 0xa55a8458u;
    *rtcsr = 0xa55a0008u;
    *rtcor = 0xa55a0071u;
    {
        static const u32 purge = 16, enable = 1;
        volatile u8 *cache = ccr;
        *cache = purge;
        *cache = enable;
    }
    {
        u32 base;
        int length, offset, value, period, actual;
        u32 outcome;
        volatile u32 *report = results;
        u32 mask;
        volatile u32 *seed = seed_slot;
        int sample;

        /* Cache-through work RAM. Fold each old signed byte into the
         * incoming accumulator before overwriting it, including on failure. */
        base = 0x26000000;
        length = 0x100000;
        offset = 0;
        value = 0;
        period = 255;
        outcome = PASS;
        mask = 255;
        _builtin_nop();
        do {
            sample = *(volatile s8 *)(base + offset);
            entropy += sample;
            *(volatile u8 *)(base + offset) = value;
            ++offset;
            if (++value >= period)
                value = 0;
        } while (offset < length);
        _builtin_nop();
        offset = 0;
        value = 0;
        do {
            actual = *(volatile s8 *)(base + offset);
            actual &= mask;
            if (actual != value)
                goto bad_work;
            ++offset;
            if (++value >= period)
                value = 0;
        } while (offset < length);
        _builtin_nop();
        goto clear_work;
    bad_work:
        outcome = 0;
    clear_work:
        offset = 0;
        value = 0;
        do {
            *(volatile u8 *)(base + offset) = value;
            ++offset;
        } while (offset < length);
        _builtin_nop();
        *report = outcome;
        ++report;
        *seed = entropy;

        /* Video RAM uses the same repeating pattern without the old-data sum. */
        base = 0x24000000;
        length = 0x10000;
        offset = 0;
        value = 0;
        period = 255;
        outcome = PASS;
        mask = 255;
        _builtin_nop();
        do {
            *(volatile u8 *)(base + offset) = value;
            ++offset;
            if (++value >= period)
                value = 0;
        } while (offset < length);
        _builtin_nop();
        offset = 0;
        value = 0;
        do {
            actual = *(volatile s8 *)(base + offset);
            actual &= mask;
            if (actual != value)
                goto bad_video;
            ++offset;
            if (++value >= period)
                value = 0;
        } while (offset < length);
        _builtin_nop();
        goto clear_video;
    bad_video:
        outcome = 0;
    clear_video:
        offset = 0;
        value = 0;
        do {
            *(volatile u8 *)(base + offset) = value;
            ++offset;
        } while (offset < length);
        _builtin_nop();
        *report = outcome;
        ++report;

        /* Check six bits of each color channel. Clear bytewise. */
        base = 0x24040000;
        length = 0x4000;
        offset = 0;
        value = 0xa8a8a8a8u;
        period = 0xa8a8a800u;
        outcome = PASS;
        mask = 0xfcfcfc00u;
        _builtin_nop();
        do {
            *(volatile u32 *)(base + offset) = value;
            offset += 4;
        } while (offset < length);
        _builtin_nop();
        offset = 0;
        do {
            actual = *(volatile u32 *)(base + offset);
            actual &= mask;
            if (actual != period)
                goto bad_palette;
            offset += 4;
        } while (offset < length);
        _builtin_nop();
        goto clear_palette;
    bad_palette:
        outcome = 0;
    clear_palette:
        offset = 0;
        value = 0;
        do {
            *(volatile u8 *)(base + offset) = value;
            ++offset;
        } while (offset < length);
        _builtin_nop();
        *report = outcome;
        ++report;

        /* The last bank holds all 256 pattern values without a wrap. */
        base = 0x24050000;
        length = 0x200;
        offset = 0;
        value = 0;
        period = 255;
        outcome = PASS;
        mask = 0xffff;
        _builtin_nop();
        do {
            *(volatile u16 *)(base + offset) = value;
            offset += 2;
            ++value;
        } while (offset < length);
        _builtin_nop();
        offset = 0;
        value = 0;
        do {
            actual = *(volatile short *)(base + offset);
            actual &= mask;
            if (actual != value)
                goto bad_lines;
            offset += 2;
            ++value;
        } while (offset < length);
        _builtin_nop();
        goto clear_lines;
    bad_lines:
        outcome = 0;
    clear_lines:
        offset = 0;
        value = 0;
        do {
            *(volatile u16 *)(base + offset) = value;
            offset += 2;
        } while (offset < length);
        _builtin_nop();
        *report = outcome;
        report += 2; /* Leave room for the EEPROM check. */

        /* Sum the ROM, including the vectors and the initialized data. */
        value = (u32)data_length;
        base = *(const u32 *)value;
        value = (u32)data_from;
        length = *(const u32 *)value;
        length += base;
        base = 0;
        outcome = 0;
        do {
            offset = *(const u32 *)base;
            outcome += offset;
            base += 4;
        } while ((int)base < length);
        *report = outcome;
    }
    {
        static volatile u16 *const iprb = (volatile u16 *)0xfffffe60u;
        static volatile u16 *const vcrc = (volatile u16 *)0xfffffe66u;
        static const u32 vector = 0x7f;
        *iprb = 0x300;
        *vcrc = vector;
    }
    {
        static const u32 word_mask = ~3u;
        u32 offset, from, to;
        offset = *code_length;
        from = *code_from;
        to = *code_to;

        /* Start with the word containing the end address, even if the
         * segment size is a multiple of four. The second pass overwrites
         * the extra word at the end of the first pass. */
        {
            u32 word;
            u32 alignment = word_mask;
            offset &= alignment;
            offset += 4;
            _builtin_nop();
            do {
                offset -= 4;
                word = *(const u32 *)(from + offset);
                *(volatile u32 *)(to + offset) = word;
            } while (offset);
        }
        _builtin_nop();
        offset = *data_length;
        from = *data_from;
        to = *data_to;
        {
            u32 word;
            u32 alignment = word_mask;
            offset &= alignment;
            offset += 4;
            _builtin_nop();
            do {
                offset -= 4;
                word = *(const u32 *)(from + offset);
                *(volatile u32 *)(to + offset) = word;
            } while (offset);
        }
    }
    _builtin_set_cr(_builtin_get_cr() & 0);
    start();
f_658:
    for (;;) {
        _builtin_nop();
        _builtin_nop();
    }
}

void f_674(void) { for (;;) _builtin_nop(); }
void f_67a(void) { for (;;) _builtin_nop(); }
void f_680(void) { for (;;) _builtin_nop(); }

void f_686(void)
{
    static const u32 *const initial_stack = &d_4;
    _builtin_set_vbr(0);
    _builtin_set_cr(_builtin_get_cr() | 0xf0);
    *(volatile u8 *)0xfffffe10u = 1;
    _builtin_set_sp(*initial_stack);
    f_400();
}

void f_6ac(void)
{
    {
        volatile u8 *timer = (volatile u8 *)0xfffffe10u;
        *timer = 1;
        timer = (volatile u8 *)0xfffffe11u;
        (void)*timer;
        *timer = 1;
    }
    ++*ticks;
    *(volatile u8 *)0xfffffe10u = 9;
}

/* This older handler uses a different port from the installed RAM version. */
void f_6dc(void)
{
    static const u32 raised = 1, acknowledge = 0xc0;
    *(volatile u8 *)0x0305ffdd = 0;
    {
        volatile u32 *flag;
        u32 state = raised;
        flag = ready;
        *flag = state;
    }
    ++*frames;
    *(volatile u8 *)0x0305ffdd = acknowledge;
}

void f_710(void)
{
    _builtin_set_cr(_builtin_get_cr() & 0);
}
