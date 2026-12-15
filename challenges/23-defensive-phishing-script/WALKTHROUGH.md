# Walkthrough — Analisis Skrip Phishing

1. Temukan payload:

   ```bash
   grep -n "_0x4a" invoice_update.js
   # var _0x4a = "4c4b53..."; (hex)
   ```

2. Decode secara statis:

   ```python
   import re
   js = open("invoice_update.js").read()
   blob = re.search(r'_0x4a\s*=\s*"([0-9a-f]+)"', js).group(1)
   print(bytes.fromhex(blob).decode())
   ```

   Hasilnya adalah `LKS{...}`. Submit flag.

3. Indikator phishing yang terlihat di `email.eml`:
   - lampiran `.js` yang tidak lazim untuk invoice;
   - urgensi waktu ("sebelum jam 12.00");
   - domain sintetis yang tidak cocok dengan institusi.

# Mitigasi

- Blokir lampiran eksekusi skrip di email gateway, atau detonasi di sandbox.
- Jangan menjalankan lampiran di workstation; laporkan ke tim keamanan.
- Latih pengguna memverifikasi pengirim lewat kanal terpisah.
- Kalau terlanjur dijalankan: putus jaringan, reset kredensial, periksa persistensi.
