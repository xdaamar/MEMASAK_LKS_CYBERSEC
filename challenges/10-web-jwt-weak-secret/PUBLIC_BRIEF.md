# Cerita

Portal Siswa memakai JWT HS256 untuk sesi. Pengembang memilih secret dari daftar kata yang
pernah dipakai tim—wordlist itu bocor dan disertakan di lab ini. Token login biasa hanya
berisi role `user`, sedangkan data nilai akhir ada di endpoint admin.

# Misi

1. Jalankan lab dan catat `target_url`.
2. Login `siswa` / `siswa123` ke `POST /api/login` untuk memperoleh token Bearer.
3. Dekode header dan payload JWT (base64url).
4. Temukan secret HMAC dari `wordlist.txt` dengan verifikasi offline.
5. Ubah payload `role` menjadi `admin`, tanda tangani ulang dengan secret tersebut, lalu akses `GET /api/admin`.
6. Submit flag.

# Endpoint

- `POST /api/login` — JSON `{"username":"siswa","password":"siswa123"}`
- `GET /api/me` — butuh `Authorization: Bearer <token>`
- `GET /api/admin` — butuh token valid dengan role admin

# Ruang Lingkup Aman

Hanya layanan lab lokal ini dengan secret sintetis.
