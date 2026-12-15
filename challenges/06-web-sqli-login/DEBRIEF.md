# Debrief — SQL Injection pada Login

## Mengapa berhasil

String interpolation membuat input pengguna menjadi bagian dari sintaks SQL, bukan data.
Tanda kutip tunggal menutup literal string, lalu `-- -` mengomentari sisa query termasuk
pemeriksaan password. Ini adalah SQLi klasik berbasis error/logika.

## Dampak lanjutan

Di luar login bypass, SQLi bisa dipakai untuk membaca seluruh tabel, menulis file, atau
bahkan mengeksekusi perintah bergantung DBMS dan hak akses.

## Mitigasi

- Prepared statement untuk semua query, tanpa pengecualian.
- Hash password yang kuat dan jangan pernah menyimpan password plaintext.
- Log dan pantau respons error; berikan pesan generik ke pengguna.
- WAF bukan pengganti perbaikan kode.
