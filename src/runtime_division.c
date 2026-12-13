/* rom: 0x30d40 len: 0x32c func: _divls flags: --sh2cc=1.1.0 --regparm */
/* SH-2 compiler support. The first argument of a division is the divisor.
 * Widen signed division so INT_MIN / -1 has a well-defined low word.
 * Word operations use only the low half of each input. */
extern unsigned int g_60b19b0;
enum { divide_by_zero = 1102 };

unsigned int _divls(int divisor, int dividend)
{
    if (divisor == 0) {
        g_60b19b0 = divide_by_zero;
        return 0;
    }
    return (unsigned int)((long long)dividend / divisor);
}

unsigned int _divlu(unsigned int divisor, unsigned int dividend)
{
    if (divisor == 0) {
        g_60b19b0 = divide_by_zero;
        return 0;
    }
    return dividend / divisor;
}

int _divws(short divisor, short dividend)
{
    if (divisor == 0) {
        g_60b19b0 = divide_by_zero;
        return divisor;
    }
    return dividend / divisor;
}

int _modls(int divisor, int dividend)
{
    if (divisor == 0) {
        g_60b19b0 = divide_by_zero;
        return 0;
    }
    return (int)((long long)dividend % divisor);
}

unsigned int _modlu(unsigned int divisor, unsigned int dividend)
{
    if (!divisor) {
        g_60b19b0 = divide_by_zero;
        return 0;
    }
    return dividend % divisor;
}
