# Screenshot UI Dapur LKS

Dihasilkan otomatis oleh `npm run screenshots` (`tests/ui/capture_screenshots.mjs`)
terhadap server sementara berisi data seed sintetis (5 challenge selesai, 1 walkthrough
terbuka, hint terbuka, refleksi, antrean review berisi 2 item, lab 26 berjalan, lab
guided 27 disiapkan). Tidak ada data pengguna asli yang disentuh. Viewport desktop
1440×1000; mobile 390×844. Semua screenshot diambil dengan 0 console/page error.

| Berkas | Halaman / state |
| --- | --- |
| `01-dashboard.png` | Dashboard dengan hero, progres, CTA, dan grid harian |
| `02-dashboard-perjalanan.png` | Dashboard full-page (perjalanan, review, aktivitas) |
| `03-katalog.png` | Katalog 30 challenge dengan filter |
| `04-challenge-lab.png` | Challenge 26 (SSRF) — tab Misi & Lab, ringkasan atas |
| `05-challenge-lab-target.png` | Challenge 26 — panel lab live dengan target URL dan timer |
| `06-challenge-hint-walkthrough.png` | Challenge 08 — walkthrough terbuka setelah surrender |
| `07-challenge-hints.png` | Challenge 09 — hint bertahap (hint 1 terbuka, hint 2/3 terkunci) |
| `08-modal-surrender.png` | Modal konfirmasi surrender yang eksplisit |
| `09-challenge-debrief-refleksi.png` | Challenge 07 — debrief, mitigasi, dan form refleksi |
| `10-review-queue.png` | Antrean review (2 item: ditandai ulang & refleksi tertunda) |
| `11-rencana-30-hari.png` | Rencana 30 hari per minggu |
| `12-peta-skill.png` | Peta skill per domain |
| `13-referensi.png` | Perpustakaan resource eksternal opsional |
| `14-guided-boot2root.png` | Challenge 27 — banner guided jujur + berkas simulator & VM guide (full-page) |
| `15-mobile-dashboard.png` | Dashboard mobile 390×844 |
| `16-mobile-challenge-lab.png` | Challenge 26 mobile — panel lab live |

Catatan: token acak `LKS{...}` dan secret tidak muncul di screenshot; data seed
menggunakan secret screenshot sekali pakai di direktori data sementara.
