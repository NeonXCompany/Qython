#include "qython.h"
#include <ctype.h>
static const QyHost* H;
static qy_int add3(const qy_int* a, int n) { (void)n; return a[0] + a[1] + a[2]; }
static qy_int gcd(const qy_int* a, int n) { (void)n; qy_int x = a[0], y = a[1]; while (y) { qy_int t = x % y; x = y; y = t; } return x; }
static qy_int shout(const qy_int* a, int n) { (void)n; char buf[256]; const char* s = H->str_get(a[0]); int i = 0; for (; s[i] && i < 255; i++) buf[i] = (char)toupper((unsigned char)s[i]); buf[i] = 0; return H->str_new(buf); }
static const QyFunc funcs[] = { {"add3", add3, 3}, {"gcd", gcd, 2}, {"shout", shout, 1}, {0, 0, 0} };
const QyFunc* qy_module_init(const QyHost* h) { H = h; return funcs; }
