# Cerita

Kamu mendapat akses awal sebagai user biasa `target\player` pada workstation Windows
latihan. Di sana ada layanan `BackupSvc` yang dijalankan sebagai SYSTEM. Sebuah catatan
menyebut tim IT memasang layanan itu "terburu-buru". Tujuanmu membaca
`C:\Windows\System32\flag.txt` yang hanya dapat diakses SYSTEM.

> **Label jujur:** tantangan ini memakai **simulator offline** berbasis Python, **bukan
> Windows nyata**. Flag platform diverifikasi dari simulator. `VM_GUIDE.md` hanya pengayaan
> opsional.

# Misi

1. Unduh `boot2root_sim.py`, `README_GUIDED.md`, dan `VM_GUIDE.md`.
2. Jalankan `python3 boot2root_sim.py` (atau `--script perintah.txt`). Ketik `help`.
3. Periksa layanan (`sc query`, `sc qc BackupSvc`), izin direktori (`icacls`), dan isi folder user (`dir`).
4. Manfaatkan konfigurasi layanan untuk membuat SYSTEM menyalin flag ke lokasi yang dapat kamu baca.
5. Submit `LKS{...}`.

# Perintah simulator

`whoami [/priv]`, `dir [path]`, `type <file>`, `copy <src> <dst>`, `sc query [svc]`,
`sc qc <svc>`, `sc start <svc>`, `icacls <path>`, `cd <dir>`, `help`, `exit`.

# Ruang Lingkup Aman

Simulasi hanya di memori proses Python. Tidak ada registry, layanan, atau filesystem Windows
nyata yang disentuh.
