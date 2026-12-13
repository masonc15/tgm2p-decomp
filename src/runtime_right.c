/* rom: 0x3127c len: 0x168 func: f_3127c prepend: runtime_strncmp.c flags: --sh2cc=1.3.0 --regparm --table-shifts --share-right */
/* The preceding SHC string comparison and these helpers form a linker group. */
extern unsigned int g_60b19b0;
enum { divide_by_zero = 1102 };

int _modws(short divisor, short dividend)
{
    if (divisor == 0) {
        g_60b19b0 = divide_by_zero;
        return divisor;
    }
    return dividend % divisor;
}

unsigned int _sftrl(unsigned int x, int count)
{
    if (count < 0)
        return x;
    if (count >= 32)
        return 0;
    return x >> count;
}
