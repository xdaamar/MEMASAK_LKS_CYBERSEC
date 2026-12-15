# Walkthrough — AES-CBC Bit-Flipping

1. Start lab: `BASE=http://127.0.0.1:<port>`.

2. Ambil token:

   ```bash
   curl -s "$BASE/api/token" > token.json
   cat token.json
   ```

   Contoh: `{"iv":"<32 hex>","ciphertext":"<64 hex>","cipher":"AES-128-CBC"}`.

3. Hitung IV baru:

   ```python
   import json, urllib.request, urllib.parse
   base = "http://127.0.0.1:<port>"
   tok = json.load(open("token.json"))
   iv = bytearray.fromhex(tok["iv"])
   old = b"role=guest;;;;;;"
   new = b"role=admin;;;;;;"
   for i, (a, b) in enumerate(zip(old, new)):
       iv[i] ^= a ^ b
   # Hanya offset 5..9 berubah: 'guest' -> 'admin'
   query = urllib.parse.urlencode({"iv": iv.hex(), "ciphertext": tok["ciphertext"]})
   with urllib.request.urlopen(f"{base}/api/flag?{query}") as r:
       print(r.read().decode())
   ```

   Respons: `{"peran":"admin","flag":"LKS{...}"}`.

4. Submit flag.

# Penjelasan

Saat dekripsi CBC, `P1 = Dec(C1, K) XOR IV`. Dengan mengganti IV menjadi
`IV' = IV XOR P1_lama XOR P1_baru`, diperoleh `P1' = P1_lama XOR P1_lama XOR P1_baru = P1_baru`.
Ciphertext tidak berubah sehingga blok kedua tetap utuh. Tidak perlu mengetahui kunci.

# Mitigasi

- Gunakan AES-GCM/ChaCha20-Poly1305 (AEAD) atau Encrypt-then-MAC.
- Jangan memakai nilai terdekripsi sebagai keputusan otorisasi tanpa integritas.
- Rotasi kunci dan format token baru bila kerentanan ditemukan.
