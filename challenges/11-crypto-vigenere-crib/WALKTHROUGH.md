# Walkthrough — Vigenère dengan Crib Header

1. Baca berkas. Baris pertama ciphertext adalah enkripsi dari `LAPORAN RAHASIA HARIAN`.

2. Pulihkan kunci:

   ```python
   from pathlib import Path
   ct = Path("ciphertext.txt").read_text()
   crib = "LAPORANRAHASIAHARIAN"
   letters = [c for c in ct.splitlines()[0] if "A" <= c <= "Z"]
   key = "".join(chr((ord(c) - ord(p)) % 26 + ord("A")) for c, p in zip(letters, crib))
   print(key)  # DAPURDAPURDAPURDAPUR
   ```

   Kunci periodiknya adalah `DAPUR`.

3. Dekripsi seluruh ciphertext:

   ```python
   key = "DAPUR"
   out, i = [], 0
   for ch in ct:
       if "A" <= ch <= "Z":
           out.append(chr((ord(ch) - ord("A") - (ord(key[i % len(key)]) - ord("A"))) % 26 + ord("A")))
           i += 1
       else:
           out.append(ch)
   plain = "".join(out)
   print(plain)
   import re
   print(re.search(r"LKS\{[0-9a-f]{24}\}", plain).group(0))
   ```

4. Plaintext memuat baris `TOKEN LATIHAN: LKS{...}`. Submit flag tersebut.

# Mitigasi

Vigenere adalah cipher klasik yang tidak layak untuk keamanan modern. Untuk kebutuhan nyata,
gunakan enkripsi terautentikasi (AES-GCM atau ChaCha20-Poly1305) dengan manajemen kunci yang
benar. Pola judul yang dapat diprediksi adalah crib klasik yang membocorkan kunci.
