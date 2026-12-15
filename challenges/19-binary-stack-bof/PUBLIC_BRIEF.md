# Cerita

Sebuah layanan latihan menerima "nama panggilan" melalui koneksi TCP. Binary di belakangnya
berusia lama: x86_64, no PIE, tanpa stack canary, dan membaca input ke buffer berukuran 64
byte tanpa batas yang memadai. Ada fungsi istimewa di dalam binary yang mencetak flag jika
dipanggil.

# Misi

1. Unduh `vuln` dari panel Lab dan jalankan lab agar target TCP aktif (`target_url` berformat `tcp://127.0.0.1:<port>`).
2. Analisis binary secara statis: cari fungsi win, pahami stack frame vuln.
3. Tentukan offset dari awal buffer ke alamat kembalian (saved RIP).
4. Kirim payload ke target TCP yang menimpa saved RIP dengan alamat win.
5. Tangkap flag `LKS{...}` dari output koneksi dan submit.

# Berkas

- `vuln` — binary ELF x86_64 (no PIE, no stack protector)
- `README.txt` — catatan singkat

# Ruang Lingkup Aman

Hanya target TCP loopback yang dijalankan lab ini. Jangan mengarahkan payload ke host lain.
