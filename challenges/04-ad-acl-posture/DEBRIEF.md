# Debrief — Postur Active Directory

## Ancaman nyata di balik temuan

- **Kerberoasting**: user biasa meminta tiket layanan untuk SPN lalu men-crack hash offline.
  Password 8 karakter tanpa kedaluwarsa adalah target empuk.
- **AS-REP roasting**: akun dengan preauth off mengembalikan hash yang dapat di-crack tanpa
  autentikasi.
- **DCSync**: dengan `Replicating Directory Changes All`, grup helpdesk dapat menarik hash
  seluruh akun termasuk `krbtgt`, yang setara kompromi domain.

## Mitigasi berlapis

- Tiering admin: akun admin hanya logon ke tier yang sesuai; helpdesk tidak menyentuh DC.
- Monitoring Event 4662 untuk replikasi direktori dan 4768 tanpa preauth.
- Rotasi password `krbtgt` dua tahap bila ada indikasi kompromi.
