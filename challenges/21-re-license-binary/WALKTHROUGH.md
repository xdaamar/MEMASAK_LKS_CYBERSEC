# Walkthrough — Pemeriksa Lisensi

1. Jalankan binary untuk baseline:

   ```bash
   chmod +x license_check
   ./license_check DAPUR-2026-AMAN
   # Lisensi tidak valid.
   ./license_check
   # Kode lisensi: (ketik sesuatu, lalu enter)
   ```

2. Cari fungsi utama dan loop perbandingan:

   ```bash
   strings -a license_check | head -30
   objdump -d -M intel license_check | grep -n -A8 -B8 "5a" | head -80
   objdump -s -j .rodata license_check
   ```

   Di `main` terlihat pemeriksaan `strlen == 0x1d` (29), lalu loop:

   ```asm
   movzx eax, BYTE PTR [rbp-...]
   xor   eax, 0x5a
   ; bandingkan dengan enc[i]
   ```

3. Tabel `enc` berada di `.rodata` sebagai 29 byte. Contoh cara mengambilnya dengan Python
   dari disassembly atau debugger cukup manual: salin 29 byte dari `objdump -s -j .rodata`
   (perhatikan urutan byte little-endian pada tampilan hexdump) lalu:

   ```python
   enc = bytes.fromhex("<58 digit hex dari .rodata>")  # 29 byte
   flag = bytes(b ^ 0x5A for b in enc).decode()
   print(flag)  # LKS{...}
   ```

   Alternatif tanpa menyalin manual: gunakan gdb `x/29xb &enc` (jika simbol lokal masih
   tersedia di tabel dinamis) atau cari deretan 29 byte di file dan uji kandidat dengan
   XOR 0x5A sampai hasilnya diawali `LKS{` dan `./license_check` menerima flag.

4. Verifikasi:

   ```bash
   ./license_check 'LKS{...}'
   # Lisensi valid. Selamat datang, teknisi.
   ```

5. Submit flag `LKS{...}`.

# Mitigasi

- Jangan memakai obfuscation XOR konstan sebagai pengaman lisensi; itu hanya memperlambat.
- Gunakan skema tanda tangan digital (mis. Ed25519) dan verifikasi kunci publik di binary.
- Terapkan integritas binary dan monitoring distribusi.
