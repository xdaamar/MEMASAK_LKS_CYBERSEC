# Status Implementasi — BELAJAR_MEMASAK_LKS_CYBER

Status keseluruhan: **IMPLEMENTASI SELESAI DAN TERUJI** (paket spesifikasi direkonstruksi
dari tiga dokumen handoff; lihat `SPEC_PACKAGE_STATUS.md`).

## Ringkasan

| Area | Status | Bukti |
| --- | --- | --- |
| 30 challenge playable (1 per hari, 10 domain) | Selesai | `challenges/*`, `tests/test_offline_challenges.py`, `tests/test_live_challenges.py` |
| Backend FastAPI + SQLite + migrasi | Selesai | `backend/app/`, `tests/test_learning_flow.py` |
| Flag aman (HMAC, vault digest, constant-time, attempt log tanpa plaintext) | Selesai | `backend/app/flags.py`, `tests/test_api_security.py` |
| Hint bertahap & walkthrough terkunci | Selesai | `backend/app/store.py`, `tests/test_learning_flow.py`, UI test |
| Frontend React/TS/Vite (Dapur LKS) | Selesai & build bersih | `frontend/`, `npm run build` |
| UI Playwright 22 skenario | Lulus, 0 console/page error | `tests/ui/run_ui_tests.mjs` |
| Screenshot 16 gambar desktop/mobile | Tersedia | `docs/screenshots/` |
| Setup satu perintah + run loopback | Selesai | `scripts/setup.sh`, `scripts/run.sh` |
| Verifikasi salinan bersih | Lulus | `scripts/verify_clean_setup.sh` |
| Dokumentasi `docs/00`–`10`, katalog, README, security notes, laporan test | Selesai | file terkait |

Angka hasil verifikasi terakhir (jumlah test, durasi, output) ada di `docs/TEST_REPORT.md`.

## Matriks runtime dan kejujuran cakupan

| Runtime | Jumlah | Challenge | Apa yang benar-benar dijalankan |
| --- | --- | --- | --- |
| `artifact` | 17 | 01–04, 11–13, 15–18, 21–25, 30 | Builder deterministik menghasilkan berkas sintetis di `data/build/<id>/public`; start menyalin ke workspace; peserta menganalisis dan mengunduh. Tidak ada daemon. |
| `service` | 8 | 05–10, 14, 26 | Layanan Flask rentan nyata berjalan sebagai child process di `127.0.0.1:<port acak>` (09 menyertakan admin bot Chromium headless). Peserta mengeksploitasi target melalui HTTP. |
| `binary` | 2 | 19, 20 | Binary ELF x86_64 nyata (stack BOF, format string) di balik wrapper TCP loopback; peserta mengunduh binary dan mengeksploitasi target TCP. |
| `guided` | 3 | 27–29 | **Simulasi offline deterministik** `boot2root_sim.py` + `README_GUIDED.md` + `VM_GUIDE.md` (panduan VM opsional). Bukan VM Windows/Linux nyata yang dijalankan otomatis; banner UI menyatakannya eksplisit. |

Catatan kejujuran:

- Hardening Windows (03), Active Directory (04), dan Boot2Root Windows (29) tidak
  menjalankan Windows Server/AD/VM; menggunakan export sintetis dan simulator offline.
  Peserta tetap berlatih analisis konfigurasi, audit ACL/layanan, dan jalur eskalasi.
- Seluruh target rentan hanya loopback dan data sintetis; tidak ada Docker/VM.
- Layanan web dan binary rentan berjalan tanpa isolasi container/VM (single-user lokal);
  dijelaskan di `SECURITY_NOTES.md`.

## Fitur yang terverifikasi

1. **Registry & schema**: 30 manifest valid JSON Schema; runtime artifact 17 / service 8 /
   binary 2 / guided 3; hari 1–30; ≥3 hint unik berurutan; mitigasi & pertanyaan refleksi.
2. **Keamanan API**: tidak ada flag/digest/secret/walkthrough/hint/debrief terkunci di
   respons publik atau bundle frontend; attempt log/DB tanpa plaintext flag; vault & secret
   0600; header keamanan; traversal & symlink ditolak; input malformed ditolak; reset lab
   wajib konfirmasi dan mempertahankan progress.
3. **Alur belajar**: hint berbayar menurunkan skor saat solve; hint terkunci setelah
   solve; surrender sebelum solve → skor 0, status `walkthrough_open`, debrief/refleksi
   terbuka; submit setelah surrender → `solved` skor tetap 0; surrender setelah solve
   mempertahankan skor; refleksi & review queue (reflection_pending, flagged_for_review,
   retry_recommended, mark reviewed); timer start/pause/resume/reset; catatan per
   challenge; dashboard, rencana 30 hari (minggu 1–5), peta skill, filter katalog,
   resource eksternal.
4. **Lab lifecycle**: artifact prepare/list/download/stop; guided menyiapkan simulator &
   VM guide; service start → bind loopback → pidfile → health → stop (port tertutup);
   binary TCP start/stop; reset memulihkan workspace pristine; pidfile stale berisi PID
   asing tidak membunuh proses asing; endpoint tak dikenal 404.
5. **Solve 30 challenge lewat jalur peserta**:
   - Live (10): 05 IDOR, 06 SQLi, 07 SSTI, 08 LFI, 09 XSS + admin bot, 10 JWT weak
     secret, 14 AES-CBC bit-flip, 26 SSRF, 19 stack BOF, 20 format string.
   - Offline artifact (17): 01–04, 11–13, 15–18, 21–25, 30.
   - Guided simulator (3): 27, 28, 29.
6. **UI Playwright**: 22 skenario lulus tanpa console/page error (dashboard, katalog,
   filter, pencarian, empty state, mobile drawer, challenge 06 live solve + notes +
   refleksi + timer + stop, challenge 08 hint + modal surrender batal/konfirmasi,
   guided 27, artifact 01, review queue, rencana, skill, referensi, 404).
7. **Screenshot**: 16 gambar di `docs/screenshots/` (dashboard, katalog, challenge lab,
   hint/walkthrough, modal surrender, debrief, review, rencana, skill, referensi, guided,
   mobile).
8. **Setup bersih**: `bash scripts/verify_clean_setup.sh` menyalin repo tanpa
   `node_modules`/`dist`/`data`, menjalankan `scripts/setup.sh` dan `scripts/run.sh` di
   port loopback acak, memeriksa SPA, manifest, 30 challenge, guided honesty, API tanpa
   flag leak, vault 0600, dan port tertutup setelah SIGTERM.

## Perbaikan bug yang ditemukan saat pengujian

- **Zombie process lab**: setelah `SIGKILL`/`SIGTERM`, child belum direap sehingga
  dianggap masih hidup; ditambahkan `os.waitpid(pid, os.WNOHANG)` di loop verifikasi
  `backend/app/labs.py`.
- **Checkbox `needs_review` tidak bisa diubah** setelah refleksi pertama tersimpan di
  `ChallengePage.tsx`; ekspresi state disederhanakan ke `checked={needsReview}`.
- **Modal surrender terpotong/tergeser** karena ancestor `.page` memakai animasi
  `fill-mode: both` yang meninggalkan `transform`; animasi `.page` diubah agar tidak
  mempertahankan transform, dan backdrop sekarang menutup viewport penuh (diuji).
- **Isolasi test**: workspace lab dari test sebelumnya terbawa ke test berikutnya dalam
  satu sesi pytest; `tests/conftest.py` kini membersihkan `workspaces/` per test.
- **Solver test**: XOR berulang tidak lagi mengharuskan panjang kunci membagi habis
  panjang ciphertext; solver binary lisensi memindai kandidat XOR 0x5A lalu memverifikasi
  lewat stdin/argv.

## Batasan dan penyimpangan kecil yang diungkap

- Paket spesifikasi awal tidak ada di repo; direkonstruksi dan dicatat di
  `SPEC_PACKAGE_STATUS.md`.
- Node.js dipasang lokal di `~/.local/node/bin` karena tidak ada di `PATH` sistem;
  scripts mendeteksinya otomatis.
- Chromium headless dijalankan dengan `--no-sandbox` (kebutuhan lingkungan ini) untuk
  admin bot XSS dan Playwright.
- Playwright diimpor dari `node_modules` root; Chromium sistem `/usr/bin/chromium`.
- Uji solver live memakai `requests`/`socket` nyata terhadap layanan child; uji XSS bot
  memakai Chromium headless.
- Tidak ada mode multi-pengguna/login; aplikasi single-user loopback.
- Panduan VM (27–29) bersifat opsional dan tidak diverifikasi otomatis oleh platform.

## Cara menjalankan ulang verifikasi

```bash
bash scripts/setup.sh
python3 tests/validate_spec_pack.py
python3 -m pytest tests -q
npm run build && npm run test:ui
npm run screenshots
bash scripts/verify_clean_setup.sh
```
