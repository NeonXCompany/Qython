#!/bin/bash
# bangun ekstensi .so dari C dan C++ (ABI Qython, lihat include/qython.h)
cd "$(dirname "$0")"
${CC:-gcc} -shared -fPIC -I../../include statistik.c -o statistik.so
${CXX:-g++} -shared -fPIC -I../../include matriks.cpp -o matriks.so
