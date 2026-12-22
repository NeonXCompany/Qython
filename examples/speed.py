import time

jumlah = 1000000

mulai = time.perf_counter()

for i in range(1, jumlah + 1):
    print(i)

selesai = time.perf_counter()

waktu_ms = (selesai - mulai) * 1000
print(f"\n-> Selesai {jumlah} iterasi dalam {waktu_ms:.2f} ms")
