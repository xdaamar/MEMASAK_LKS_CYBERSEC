# Walkthrough — RSA Low Exponent

1. Muat nilai:

   ```python
   import json
   pub = json.load(open("public_key.json"))
   n, e = int(pub["n"]), int(pub["e"])
   c = int(open("ciphertext.txt").read().strip())
   print(e, c.bit_length(), n.bit_length())
   ```

2. Hitung akar kubik bulat:

   ```python
   def iroot3(x):
       lo, hi = 0, 1 << ((x.bit_length() + 2) // 3)
       while lo < hi:
           mid = (lo + hi + 1) // 2
           if mid ** 3 <= x:
               lo = mid
           else:
               hi = mid - 1
       return lo
   m = iroot3(c)
   assert m ** 3 == c
   flag = m.to_bytes((m.bit_length() + 7) // 8, "big").decode()
   print(flag)
   ```

3. Hasilnya adalah `LKS{...}`. Submit flag.

# Mitigasi

- Gunakan RSA-OAEP dengan kunci 2048 bit atau lebih.
- Jangan memakai RSA textbook untuk enkripsi langsung.
- Untuk pesan simetris, gunakan hybrid encryption: enkripsi kunci sesi dengan RSA-OAEP, data dengan AES-GCM.
