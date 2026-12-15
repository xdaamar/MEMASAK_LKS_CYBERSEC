# Walkthrough — Reverse Engineering Bytecode Python

1. Jalankan cepat:

   ```bash
   chmod +x verifier.pyc 2>/dev/null || true
   echo "uji" | python3 verifier.pyc
   # Kunci akses: Akses ditolak.
   ```

2. Muat dan inspeksi:

   ```python
   import marshal, types
   raw = open("verifier.pyc", "rb").read()
   code = marshal.loads(raw[16:])  # header pyc 16 byte (Python 3.7+)
   def walk(c):
       print("CODE", c.co_name, c.co_consts)
       for const in c.co_consts:
           if isinstance(const, tuple) and len(const) > 20 and all(isinstance(x, int) for x in const):
               key = "".join(chr(x ^ 42) for x in const)
               print("KUNCI:", key)
           elif isinstance(const, types.CodeType):
               walk(const)
   walk(code)
   ```

   Keluaran menunjukkan tuple `_T` di `co_consts` modul; XOR 42 menghasilkan `LKS{...}`.

   Kamu juga bisa memakai `dis.dis(code)` untuk membaca bytecode `check` dan melihat
   konstanta 42.

3. Verifikasi dengan binary bytecode:

   ```bash
   printf '%s\n' 'LKS{...}' | python3 verifier.pyc
   # Akses diterima.
   ```

4. Submit flag `LKS{...}`.

# Mitigasi

- Jangan pernah menganggap bytecode/kompilasi sebagai enkripsi atau obfuscation kuat.
- Untuk verifikasi lisensi, gunakan signature asimetris atau cek di server.
- Jika perlu melindungi rahasia, jangan menaruhnya di kode klien sama sekali.
