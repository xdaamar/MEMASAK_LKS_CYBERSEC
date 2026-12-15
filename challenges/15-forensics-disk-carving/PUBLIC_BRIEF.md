# Cerita

Sebuah citra disk dari komputer laboratorium disita untuk investigasi internal. File arsip
rahasia sudah "dihapus", tetapi data mungkin masih tertinggal di dalam citra. Berkas yang
kamu terima adalah citra sintetis untuk latihan carving.

# Misi

1. Unduh `disk.img` dan periksa tipenya (mis. `file`, `xxd`, `binwalk`).
2. Cari signature arsip ZIP (`50 4B 03 04`) di dalam citra.
3. Ekstrak kandidat arsip dan temukan berkas flag di dalamnya. Ada arsip decoy—periksa isinya.
4. Ambil `LKS{...}` dan submit.

# Berkas

- `disk.img` — citra disk sintetis berisi data acak dan arsip tertanam

# Ruang Lingkup Aman

Analisis salinan berkas di workspace. Jangan mount image atau menjalankan berkas apa pun dari
dalamnya.
