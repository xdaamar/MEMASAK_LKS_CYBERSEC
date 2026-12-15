# Cerita

Kamu mendapat akses awal sebagai user biasa `player` di sebuah host latihan. Tujuanmu
membaca `/root/flag.txt` yang hanya dapat dibaca root. Petunjuk: ada layanan terjadwal yang
berjalan sebagai root setiap menit.

> **Label jujur:** tantangan ini memakai **simulator offline** berbasis Python yang meniru
> pemeriksaan izin dan eksekusi cron secara deterministik. Ini **bukan VM Linux nyata**.
> Flag platform diverifikasi dari simulator ini. Panduan VM (`VM_GUIDE.md`) hanya pengayaan
> opsional dan tidak dijalankan otomatis oleh platform.

# Misi

1. Unduh `boot2root_sim.py`, `README_GUIDED.md`, dan `VM_GUIDE.md`.
2. Jalankan `python3 boot2root_sim.py` (ketik `help` untuk daftar perintah) atau gunakan
   `python3 boot2root_sim.py --script perintah.txt`.
3. Audit filesystem simulasi: `id`, `ls -la`, `cat /etc/crontab`, periksa izin skrip backup.
4. Eskalasi ke root di dalam simulator dan baca flag.
5. Submit `LKS{...}`.

# Perintah simulator

`ls [-la] [path]`, `cat <file>`, `pwd`, `cd <dir>`, `whoami`, `id`, `find <path> -perm -4000`,
`sudo -l`, `sudo <cmd>`, `echo <teks> > <file>` / `>>`, `cp <src> <dst>`, `chmod <mode> <file>`,
`sleep <detik>`, `exit`.

# Ruang Lingkup Aman

Semua state berada di memori proses Python dan hilang saat keluar. Tidak ada akses ke
filesystem host atau jaringan.
