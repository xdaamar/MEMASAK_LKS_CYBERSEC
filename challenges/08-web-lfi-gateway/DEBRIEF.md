# Debrief — Path Traversal Gateway Dokumen

## Dampak

LFI/path traversal dapat membocorkan kredensial, kunci, kode sumber, dan berkas konfigurasi.
Pada aplikasi yang mengeksekusi include (PHP `include`), dampaknya bisa naik menjadi RCE.

## Mitigasi

- Allowlist nama berkas yang sah.
- Normalisasi dan validasi path dengan `realpath`/`resolve` di bawah direktori yang diizinkan.
- Pisahkan hak akses proses layanan dari berkas rahasia.
- Log permintaan yang mengandung `..` atau pola traversal sebagai sinyal deteksi.
