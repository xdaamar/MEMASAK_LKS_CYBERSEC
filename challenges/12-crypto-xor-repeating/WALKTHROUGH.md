# Walkthrough — XOR Berulang

1. Periksa prefix dan pulihkan kunci:

   ```python
   from pathlib import Path
   ct = Path("ciphertext.bin").read_bytes()
   prefix = Path("known_prefix.txt").read_bytes()
   leak = bytes(a ^ b for a, b in zip(ct, prefix))
   print(leak[:32])
   # Karena prefix 23 byte dan kunci 8 byte, 16 byte pertama leak adalah kunci berulang.
   key = leak[:8]
   print(key)  # b'dapur26!'
   ```

2. Dekripsi:

   ```python
   pt = bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))
   print(pt)
   import re
   print(re.search(rb"LKS\{[0-9a-f]{24}\}", pt).group(0).decode())
   ```

3. Plaintext berisi `Rahasia sekolah: LKS{...}`. Submit flag.

# Mengapa berhasil

XOR bersifat invertibel: `C = P XOR K`, jadi `K = C XOR P` jika P diketahui. Karena kunci
hanya 8 byte dan diulang, 8 byte pertama prefix sudah membocorkan seluruh kunci. Prefix yang
lebih panjang dari kunci hanya mengonfirmasi pengulangannya.

# Mitigasi

Gunakan enkripsi terautentikasi modern (AES-GCM/ChaCha20-Poly1305) dan nonce acak unik per
pesan. Jangan mengandalkan panjang kunci atau header rahasia.
