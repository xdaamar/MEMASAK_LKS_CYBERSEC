# Cerita

Sebuah utilitas kecil menerima pesan lalu mencetaknya dengan `printf` tanpa format literal.
Flag latihan disimpan di variabel global `flag_buf` di memori proses. Binary x86_64 ini
dikompilasi tanpa PIE dan dijalankan per koneksi TCP oleh layanan lab.

# Misi

1. Unduh `fmt` dari panel Lab dan jalankan lab untuk mendapatkan target `tcp://127.0.0.1:<port>`.
2. Analisis binary: temukan alamat `flag_buf` (simbol tidak di-strip) dan pahami cara input dipakai sebagai format string.
3. Tentukan bagaimana cara menempatkan alamat `flag_buf` di stack sebagai argumen format.
4. Kirim payload ke target TCP agar flag tercetak, lalu submit.

# Berkas

- `fmt` — binary ELF x86_64 (no PIE)
- `README.txt` — catatan singkat

# Ruang Lingkup Aman

Hanya target TCP loopback lab ini. Jangan mengirim payload ke layanan lain.
