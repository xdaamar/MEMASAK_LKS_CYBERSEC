# Debrief — Boot2Root Windows: Unquoted Service Path

## Catatan kejujuran lab

Simulator memodelkan cara Windows mencari executable untuk path tanpa kutip, izin tulis pada
root drive, dan eksekusi payload sebagai SYSTEM. Ia tidak menjalankan Windows/service nyata.
Panduan VM hanya untuk pendalaman opsional.

## Rantai eskalasi

1. Layanan berjalan sebagai SYSTEM dengan `BINARY_PATH_NAME` tidak dikutip dan mengandung spasi.
2. Windows mencoba path lebih pendek lebih dulu, mis. `C:\Program.exe`.
3. Jika direktori tersebut dapat ditulis user biasa, user menempatkan executable berbahaya.
4. Saat layanan dijalankan, payload dieksekusi dengan hak SYSTEM.

## Mitigasi

- Kutip path layanan yang mengandung spasi.
- Terapkan ACL ketat pada direktori induk (root drive, Program Files, ProgramData).
- Gunakan tool audit (mis. PowerUp `Get-ServiceUnquoted`, `Get-ModifiablePath`) dan monitoring
  perubahan file di direktori yang tidak semestinya.
