# 00 — Audit, Ruang Lingkup, dan Target

## 1. Titik awal

Repo `BELAJAR_MEMASAK_LKS_CYBER` dimulai hanya dengan tiga dokumen handoff:
`README.md`, `START_HERE_FOR_OPENCODE.md`, dan `OPEN_CODE_EXECUTION_BRIEF.md`.
Dokumen yang dirujuk ketiganya (`docs/00`–`docs/10`, `assets/BRAND_AND_MICROCOPY.md`,
`challenges/CHALLENGE_CATALOG.md`, 30 folder challenge, schema manifest, dan
`tests/validate_spec_pack.py`) belum ada saat discovery. Paket spesifikasi direkonstruksi
dari mandat eksplisit dalam tiga dokumen tersebut; lihat `SPEC_PACKAGE_STATUS.md`.

Folder tetangga `KILAS_LAB` tidak dibaca, disalin, atau diubah. Seluruh implementasi
berada di repo ini dan hanya memakai data sintetis.

## 2. Lingkungan target

| Komponen | Kondisi saat implementasi |
| --- | --- |
| OS | Linux x86_64 |
| Python | 3.13.12; dependensi di `requirements.txt` terpasang di Python sistem |
| Node.js / npm | v22.14.0 / 10.9.2 (tersedia di `~/.local/node/bin`; dideteksi oleh scripts) |
| Browser | `/usr/bin/chromium` untuk admin bot XSS dan Playwright |
| Docker | Tidak tersedia dan tidak diwajibkan |
| Git remote | `git@github.com:xdaamar/MEMASAK_LKS_CYBERSEC.git` |

Implikasi: tidak boleh ada asumsi Docker Compose atau VM otomatis. Runtime lab harus
bisa dijalankan aman tanpa container, dan challenge yang secara alami membutuhkan
VM/Windows/Boot2Root nyata harus disajikan sebagai simulator offline yang jujur atau
panduan VM opsional.

## 3. Target produk

- Aplikasi web lokal single-user dengan backend FastAPI + SQLite dan frontend
  React + TypeScript + Vite, dilayani di `http://127.0.0.1:8000` (loopback saja).
- **30 challenge** yang playable, satu per hari, dengan brief, minimal 3 hint bertahap,
  walkthrough terkunci, debrief, pertanyaan refleksi, dan mitigasi.
- **30 jalur solve teruji** melalui jalur peserta (start lab → analisis/eksploit target
  atau artefak → flag → submit API) dan bukan sekadar pemanggilan fungsi internal.
- **Flag aman**: diturunkan dari secret server-side, disimpan sebagai digest vault
  HMAC-SHA256, diverifikasi constant-time, dan tidak tercatat sebagai plaintext di log
  attempt.
- **Alur belajar**: hint berbayar, surrender eksplisit untuk membuka walkthrough,
  scoring yang menjaga skor yang sudah diperoleh, debrief/refleksi, review queue, timer,
  catatan, rencana 30 hari, peta skill, dan katalog terfilter.
- **Bukti**: test suite pytest, uji UI Playwright, screenshot, setup bersih satu perintah,
  dokumentasi status, laporan test, dan catatan keamanan.

## 4. Audit kebutuhan → keputusan

| Kebutuhan handoff | Keputusan implementasi |
| --- | --- |
| Aman secara default, bind `127.0.0.1` | `scripts/run.sh` meng-hard-code host `127.0.0.1`; layanan lab memilih port bebas dan bind loopback; SSRF lab membatasi host loopback |
| Tanpa Docker | Tiga runtime lokal non-container (artifact, service Flask child-process, binary TCP wrapper) + guided simulator; tidak ada mount host |
| Jangan `fuser -k`/kill by port | Lab manager mencatat PID/PGID/start-time dan memverifikasi cmdline `/proc/<pid>/cmdline` + start-time sebelum `SIGTERM`/`SIGKILL` ke PGID child; ada test proses asing tidak terbunuh |
| Hint tidak spoiler | 3 level per challenge: arah perhatian → keluarga teknik/hipotesis → area pemeriksaan; tidak ada payload final |
| Walkthrough hanya setelah menyerah eksplisit | `POST /surrender` wajib `{confirm:true}`, tercatat `walkthrough_unlocked_at`, `GET /walkthrough` 403 sebelum itu, termasuk setelah solve |
| Skor & status belajar tidak hilang | Surrender sebelum solve → skor 0; solve setelahnya → status `solved` skor tetap 0; surrender setelah solve → status `solved` dan skor tetap; hint setelah solve tidak mengurangi skor |
| Refleksi, debrief, mitigasi | Debrief terbuka setelah solve atau walkthrough terbuka; `POST /reflection` 403 sebelum debrief; review queue menandai refleksi tertunda, tanda ulang, dan retry |
| Tidak ada flag/walkthrough di frontend | Frontend hanya memuat tipe data, bukan data challenge; bundle diuji bebas token flag dan isi walkthrough |
| Boot2Root jujur | 27–29 memakai simulator `boot2root_sim.py` + `VM_GUIDE.md`; `needs_docker:false`, `vm_required:false`, `vm_optional:true`, banner UI menyatakan “bukan VM nyata” |
| Seed/artefak reproducible | Builder deterministik (turunan secret + seed tetap) ke `data/build/<id>/{public,private}`; helper simulator & layanan disalin ke workspace saat start |

## 5. Risiko utama dan mitigasi

1. **Kebocoran flag lewat API/error/log** — flag tidak disimpan di manifest; API publik
   hanya mengirim metadata, hint yang sudah dibuka, walkthrough setelah unlock, dan
   debrief setelah terbuka. Test keamanan memindai payload publik, vault, database,
   attempt log, dan bundle frontend.
2. **Proses lab yatim/zombie** — child dijalankan dengan `start_new_session=True`,
   direap dengan `waitpid(WNOHANG)` setelah dihentikan, dan start berikutnya mengabaikan
   pidfile stale yang tidak lolos verifikasi. `cleanup_orphans` + `stop_all` saat startup/
   shutdown.
3. **Path traversal/unduhan file** — nama file divalidasi regex
   `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`, symlink ditolak, `resolve()` harus berada
   langsung di direktori publik challenge.
4. **XSS di UI** — markdown dirender dengan `marked` + `DOMPurify`; React meng-escape
   teks; CSP ketat `default-src 'self'`, `script-src 'self'`.
5. **Target rentan disalahgunakan** — seluruh target loopback, data sintetis, tidak ada
   egress internet yang diperlukan; dokumentasi dan UI menegaskan batas etika.

## 6. Definisi selesai (terpenuhi)

- Setup bersih dari salinan tanpa dependensi/artefak berhasil (`scripts/verify_clean_setup.sh`).
- Dashboard, katalog 30 challenge, dan halaman challenge dapat dibuka di browser.
- Semua lab artifact/service/binary/guided dapat start/stop/reset.
- Ke-30 jalur solve lulus test melalui API peserta.
- Gating hint/walkthrough, scoring, refleksi, review, timer, catatan lulus test.
- Tidak ada flag bocor di API publik maupun bundle frontend.
- Test UI Playwright dan screenshot UI tersedia di `docs/screenshots/`.
- Status, laporan test, dan catatan keamanan diperbarui di `docs/IMPLEMENTATION_STATUS.md`,
  `docs/TEST_REPORT.md`, dan `SECURITY_NOTES.md`.
