#include "qython.h"
static qy_int fibn(const qy_int* a, int) { qy_int x = 0, y = 1; for (qy_int i = 0; i < a[0]; i++) { qy_int t = x + y; x = y; y = t; } return x; }
static const QyFunc funcs[] = { {"fib_native", fibn, 1}, {nullptr, nullptr, 0} };
extern "C" const QyFunc* qy_module_init(const QyHost*) { return funcs; }
