# Debrief — SSTI Preview Invoice

## Dari ekspresi ke eksekusi

SSTI terjadi saat input pengguna dievaluasi sebagai template di sisi server. Berbeda dengan
XSS yang berjalan di browser, SSTI dieksekusi di server dengan hak proses layanan. Di Jinja2,
objek bawaan seperti `cycler` dapat menjangkau `__globals__`, lalu modul `os`, lalu
environment atau perintah sistem.

## Mitigasi

1. Jangan merender template buatan pengguna.
2. Gunakan sandbox dan allowlist ketat bila terpaksa.
3. Pisahkan rahasia dari environment proses aplikasi web.
4. Lakukan code review untuk pemakaian `render_template_string`, `eval`, dan `exec`.
