/* rom: 0x3106c len: 0x210 func: _slow_mvn flags: --sh2cc=1.3.0 --regparm --unroll 4 --table-shifts --share-right */
/* Copy in ascending order even if the ranges overlap. */
void _slow_mvn(unsigned int count, unsigned char *dst, const unsigned char *src)
{
    if (count != 0) {
        const unsigned char *end = src + count;
        do {
            *dst++ = *src++;
        } while (src < end);
    }
}

unsigned int _sftl(unsigned int x, int count)
{
    if (count < 0)
        return x;
    if (count >= 32)
        return 0;
    return x << count;
}

int _sftra(int x, int count)
{
    if (count < 0)
        return x;
    if (count >= 32)
        return x < 0 ? -1 : 0;
    return x >> count;
}
