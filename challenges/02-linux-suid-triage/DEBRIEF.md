# Debrief — Triase SUID & Capability

## Pelajaran utama

Tidak semua file dengan pemilik root adalah temuan. Auditor harus membandingkan bukti dengan
allowlist dan konteks. Yang berbahaya adalah mekanisme yang memungkinkan user biasa
mendapat hak lebih: SUID di luar allowlist, capability pada interpreter, dan file yang dapat
ditulis sembarang orang lalu dieksekusi root.

## Mitigasi

- Inventarisasi berkala dengan `find / -perm -4000 -type f 2>/dev/null` dan `getcap -r /`.
- Gunakan paket manajemen izin (mis. `dpkg-statoverride`), bukan `chmod` manual.
- Terapkan monitoring integritas file (AIDE/Tripwire) pada path eksekusi.
