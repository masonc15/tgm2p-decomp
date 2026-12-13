/* Signed 16.16 multiply. Keep product bits 16 through 47.
 * Shifting the unsigned product into the high word drops overflow before
 * the fractional bits are discarded, including for negative products. */
static inline int fixmul(int a, int b)
{
    return (int)((unsigned long long)((long long)b * a) << 16 >> 32);
}
