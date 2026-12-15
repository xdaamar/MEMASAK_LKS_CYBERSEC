# Laporan Test — BELAJAR_MEMASAK_LKS_CYBER

Laporan ini diperbarui dengan hasil eksekusi aktual terakhir di lingkungan
`/home/kali/Documents/MEMASAK_LKS_CYBER` (Linux x86_64, Python 3.13.12, Node v22.14.0 /
npm 10.9.2, Chromium `/usr/bin/chromium`).

## Ringkasan hasil

| Verifikasi | Perintah | Hasil |
| --- | --- | --- |
| Validasi paket spesifikasi | `python3 tests/validate_spec_pack.py` | **VALIDASI LULUS: 740 pemeriksaan**, 30 challenge, runtime `{artifact: 17, service: 8, binary: 2, guided: 3}` |
| Pytest penuh | `python3 -m pytest tests -q` | **73 passed in 27.42s** |
| Build frontend | `npm run build` | `tsc --noEmit && vite build` sukses (sebelumnya: 49 modul, JS ~309.55 kB, CSS ~50.31 kB) |
| UI Playwright | `npm run test:ui` | **22 skenario, 0 console/page error** |
| Screenshot | `npm run screenshots` | **16 gambar**, 0 error browser |
| Verifikasi salinan bersih | `bash scripts/verify_clean_setup.sh` | **LULUS**: 25 assertion runtime (SPA, 30 challenge, guided honest, API tanpa flag leak, vault 0600), port 45801 tertutup kembali setelah SIGTERM |

## Detail pytest

Perintah: `python3 -m pytest tests -q` (dari root repo).

```
........................................................................ [ 98%]
.                                                                        [100%]
73 passed in 27.42s
```

Cakupan file test:

| File | Fokus | Jumlah |
| --- | --- | --- |
| `tests/test_registry_spec.py` | 30 folder & 5 berkas wajib, validasi schema, distribusi runtime, guided honesty, hint ≥3, tanpa token flag, dokumen handoff | 11 |
| `tests/test_api_security.py` | Kebocoran flag/digest/secret/walkthrough/hint/debrief, progressive hint, gating surrender, attempt log/DB, vault 0600, bundle frontend, header keamanan, traversal/symlink, input malformed, reset confirm, 404 JSON | 13 |
| `tests/test_learning_flow.py` | Scoring & hint math, solve, surrender sebelum/sesudah solve, hint setelah solve/surrender, refleksi & review queue, batas jawaban, timer, notes, dashboard/plan/skills, filter katalog, resources | 12 |
| `tests/test_labs_lifecycle.py` | Artifact prepare/list/download/stop, guided files, service loopback/pidfile/health/stop, binary TCP start/stop, reset pristine, PID asing tidak dibunuh, 404 | 7 |
| `tests/test_live_challenges.py` | Solve nyata via lab start → target HTTP/TCP → submit → stop untuk 05, 06, 07, 08, 09, 10, 14, 26, 19, 20 | 10 (parametrisasi) |
| `tests/test_offline_challenges.py` | Solve nyata via artefak workspace + API submit untuk 01–04, 11–13, 15–18, 21–25, 30; simulator guided 27–29 | 20 (parametrisasi) |

Total: 11 + 13 + 12 + 7 + 10 + 20 = **73 test**, semuanya lulus.

Perintah lain yang dijalankan pada verifikasi akhir: `python3 tests/validate_spec_pack.py`
→ **VALIDASI LULUS: 740 pemeriksaan, 30 challenge, runtime {'artifact': 17, 'service': 8,
'binary': 2, 'guided': 3}**.

## Detail UI Playwright

Perintah: `npm run test:ui` (`node tests/ui/run_ui_tests.mjs`), server Uvicorn sementara
di port loopback acak + Chromium `/usr/bin/chromium` (`--no-sandbox`,
`--disable-dev-shm-usage`, `--disable-gpu`).

Skenario yang lulus:

1. Dashboard: hero, CTA, grid 30 hari.
2. Katalog: filter domain Kriptografi → 4 challenge.
3. Katalog: pencarian `ssti` → SSTI Preview Invoice.
4. Katalog: empty state + tombol bersihkan filter.
5. Mobile 390×844: drawer buka/tutup, tautan menutup drawer, tanpa overflow horizontal.
6. Challenge 06 live: tombol mulai lab menampilkan target URL.
7. Challenge 06: flag salah ditolak, flag benar diterima, skor `100 / 100`, status
   `Selesai`, 2 attempt tanpa plaintext flag.
8. Challenge 06: catatan tersimpan dan persisten setelah reload.
9. Challenge 06: debrief + mitigasi + refleksi tersimpan (ditandai perlu diulang).
10. Challenge 06: timer mulai, jeda menahan waktu, reset mengembalikan `00:00`.
11. Challenge 06: lab dihentikan dari UI, `target-url` hilang.
12. Challenge 08: hint 1 membuka, skor potensial `100 → 90`, hint 3 tetap terkunci.
13. Challenge 08: modal surrender dibatalkan → walkthrough tetap terkunci, skor 90.
14. Challenge 08: modal surrender dikonfirmasi → walkthrough terbuka, skor 0, status
    `Walkthrough terbuka`, debrief/refleksi terlihat; modal dalam viewport & backdrop
    menutup penuh.
15. Challenge 27 guided: banner jujur, tombol siapkan menampilkan `boot2root_sim.py` dan
    `VM_GUIDE.md`, tanpa `target_url`.
16. Challenge 01 artifact: tombol siapkan menampilkan tautan `baseline.md`.
17. Review queue: 06 (flagged/retry) dan 08 (refleksi tertunda) muncul.
18. Review queue: `Tandai sudah ditinjau` pada 06 menghapus hanya 06.
19. Rute `/rencana` tampil.
20. Rute `/skill` tampil.
21. Rute `/referensi` tampil.
22. Rute tidak dikenal → halaman 404.

## Detail screenshot

Perintah: `npm run screenshots` (`node tests/ui/capture_screenshots.mjs`). Server
sementara dengan secret screenshot sekali pakai; seed via API: 5 challenge selesai
(05, 06, 07, 10, 13), hint 10 dibuka, refleksi lengkap, 07 ditandai perlu diulang,
08 surrender sebelum solve, lab 26 berjalan + timer, guided 27 disiapkan. Hasil:
seed `solved=5, walkthrough=1, skor=760, review=2`; 16 PNG di `docs/screenshots/`;
0 console/page error.

## Detail clean setup

Perintah: `bash scripts/verify_clean_setup.sh`. Skrip menyalin working tree ke direktori
sementara tanpa `.git`, `node_modules`, `frontend/node_modules`, `frontend/dist`, `data`,
`.venv`, cache; menjalankan `scripts/setup.sh` (Python deps sudah lengkap di sistem, `npm
ci` untuk frontend & root, build Vite, build 30 lab, validasi spec pack), lalu
`scripts/run.sh` di port loopback acak dengan `LKS_DATA_DIR` dan `LKS_FLAG_SECRET`
sementara. Output aktual:

```
Python OK: Python 3.13.12 (python3)
added 30 packages in 1s
added 2 packages in 743ms
✓ 49 modules transformed.
dist/index.html                   0.68 kB
frontend/dist/assets/index-CmscFY4N.css   50.31 kB
dist/assets/index-C7QQCy5M.js   309.55 kB
✓ built in 1.38s
Built 30 challenge: ... (30 ID)
VALIDASI LULUS: 740 pemeriksaan, 30 challenge, runtime {'artifact': 17, 'service': 8, 'binary': 2, 'guided': 3}
Pemeriksaan runtime lulus: 25 assertion (SPA, 30 challenge, guided honest, API tanpa flag leak, vault 0600).
Port 45801 tertutup kembali setelah server dihentikan.

VERIFIKASI CLEAN SETUP LULUS.
```

## Keterbatasan pengujian

- Pengujian dijalankan di satu lingkungan Linux x86_64 dengan Python 3.13 dan Node 22;
  versi lain dalam rentang `requirements.txt` tidak diuji di sini.
- Challenge Windows/AD/Boot2Root tidak diuji terhadap Windows/VM nyata karena memang
  dirancang sebagai artefak/simulator offline (lihat `docs/IMPLEMENTATION_STATUS.md`).
- UI Playwright berjalan dengan Chromium sistem (`--no-sandbox`); Safari/Firefox tidak
  diuji.
