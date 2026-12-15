# Debrief — SSRF URL Preview

## Inti

SSRF terjadi saat server membuat request ke URL yang dikendalikan pengguna. Di sini
pembatasan "hanya loopback" justru mengizinkan fetcher memanggil layanan lain di host yang
sama, dan fetcher menambahkan header internal yang dipercaya `/internal/metadata`. Ini
menggabungkan SSRF dengan kepercayaan berlebihan pada header internal.

## Mitigasi

- Allowlist tujuan fetcher dan resolusi DNS yang aman; tolak semua alamat non-publik.
- Autentikasi antar layanan dengan token rahasia per layanan, bukan header tetap.
- Jangan mengekspos metadata internal lewat HTTP polos.
- Terapkan egress firewall default-deny dari server aplikasi.
