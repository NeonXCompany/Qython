#include "qython.h"
#include <ctype.h>
#include <string.h>

static const QyHost* H;

static qy_int kuadrat(const qy_int* a, int n) { (void)n; return a[0] * a[0]; }

static qy_int gcd(const qy_int* a, int n) {
    (void)n;
    qy_int x = a[0], y = a[1];
    while (y) { qy_int t = x % y; x = y; y = t; }
    return x;
}

/* string diteruskan sebagai handle; baca dengan host->str_get, buat baru dengan host->str_new */
static qy_int kapital(const qy_int* a, int n) {
    (void)n;
    char buf[256];
    const char* s = H->str_get(a[0]);
    int i = 0;
    for (; s[i] && i < 255; i++) buf[i] = (char)toupper((unsigned char)s[i]);
    buf[i] = 0;
    return H->str_new(buf);
}

static qy_int ulang(const qy_int* a, int n) {
    (void)n;
    char buf[512];
    const char* s = H->str_get(a[0]);
    int len = (int)strlen(s), pos = 0;
    for (qy_int k = 0; k < a[1] && pos + len < 511; k++) { memcpy(buf + pos, s, len); pos += len; }
    buf[pos] = 0;
    return H->str_new(buf);
}

static const QyFunc funcs[] = {
    {"kuadrat", kuadrat, 1}, {"gcd", gcd, 2}, {"kapital", kapital, 1}, {"ulang", ulang, 2},
    {0, 0, 0}
};

const QyFunc* qy_module_init(const QyHost* h) { H = h; return funcs; }
