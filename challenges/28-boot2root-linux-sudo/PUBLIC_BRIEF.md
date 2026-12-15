# Cerita

Kamu memiliki akses sebagai `player` ke host latihan kedua. Administrator mengaku telah
menghapus semua jalan pintas, tetapi ada catatan tentang "izin sudo yang salah". Tujuanmu
tetap sama: baca `/root/flag.txt`.

> **Label jujur:** tantangan ini memakai **simulator offline** berbasis Python, **bukan VM
> Linux nyata**. Flag platform diverifikasi dari simulator. `VM_GUIDE.md` hanya pengayaan.

# Misi

1. Unduh `boot2root_sim.py`, `README_GUIDED.md`, dan `VM_GUIDE.md`.
2. Jalankan `python3 boot2root_sim.py`, lalu cek `id`, `cat /home/player/notes.txt`, dan `sudo -l`.
3. Temukan program yang boleh dijalankan sebagai root tanpa password, dan manfaatkan untuk
   membaca `/root/flag.txt`.
4. Submit `LKS{...}`.

# Ruang Lingkup Aman

Simulator berjalan sepenuhnya di memori proses Python. Tidak ada filesystem host atau
jaringan yang disentuh.
