#include "qython.h"

static qy_int det2(const qy_int* a, int) { return a[0] * a[3] - a[1] * a[2]; }

static qy_int fib_native(const qy_int* a, int) {
    qy_int x = 0, y = 1;
    for (qy_int i = 0; i < a[0]; i++) { qy_int t = x + y; x = y; y = t; }
    return x;
}

static const QyFunc funcs[] = { {"det2", det2, 4}, {"fib_native", fib_native, 1}, {nullptr, nullptr, 0} };

extern "C" const QyFunc* qy_module_init(const QyHost*) { return funcs; }
