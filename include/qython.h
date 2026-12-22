/* ABI ekstensi Qython (bukan C-API CPython). Bangun: gcc -shared -fPIC -Iinclude x.c -o x.so
   Ekstensi mengekspor qy_module_init(host) yang mengembalikan daftar QyFunc diakhiri name=NULL.
   Nilai = int64. String dibuat/dibaca lewat host->str_new / host->str_get. nargs=-1 berarti variadik. */
#ifndef QYTHON_H
#define QYTHON_H
#include <stdint.h>
typedef int64_t qy_int;
typedef struct { qy_int (*str_new)(const char*); const char* (*str_get)(qy_int); } QyHost;
typedef struct { const char* name; qy_int (*fn)(const qy_int* args, int nargs); int nargs; } QyFunc;
#ifdef __cplusplus
extern "C" {
#endif
const QyFunc* qy_module_init(const QyHost* host);
#ifdef __cplusplus
}
#endif
#endif
