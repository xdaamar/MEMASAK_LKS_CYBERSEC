# 07 — Operasional dan Keselamatan

## 1. Prasyarat

- Linux x86_64 dengan Python 3.11+ (diuji pada 3.13.12).
- Node.js ≥ 18 dan npm (diuji pada v22.14.0 / npm 10.9.2). Bila Node tidak ada di
  `PATH`, `scripts/env.sh` otomatis menambahkan `~/.local/node/bin`.
- Chromium di `/usr/bin/chromium` (atau set `LKS_CHROMIUM`) untuk admin bot XSS
  challenge 09 dan uji/screenshot Playwright.
- Tidak membutuhkan Docker, VM, akses internet, atau layanan eksternal.

## 2. Instalasi dan menjalankan

```bash
bash scripts/setup.sh     # cek/instal dependensi Python, npm ci, build frontend,
                          # build artefak 30 challenge, validasi spec pack
bash scripts/run.sh       # Uvicorn di 127.0.0.1:8000 (loopback saja)
```

Variabel lingkungan yang dikenali:

| Variabel | Default | Guna |
| --- | --- | --- |
| `LKS_PORT` | `8000` | Port loopback `scripts/run.sh` (divalidasi 1–65535) |
| `LKS_DATA_DIR` | `<repo>/data` | Lokasi DB, vault, secret, build, workspace |
| `LKS_FLAG_SECRET` | dibuat di `data/flag_secret.key` (0600) | Secret HMAC flag |
| `LKS_CHROMIUM` | `/usr/bin/chromium` | Path Chromium untuk bot XSS/Playwright |
| `LKS_PYTHON` | auto | Interpreter Python yang dipakai scripts |

Reset seluruh data belajar: hentikan server, hapus `$LKS_DATA_DIR` (atau hanya
`app.db`), lalu jalankan ulang; build artefak dan vault akan dibuat kembali. **Jangan
menghapus `flag_secret.key` bila flag peserta masih ingin valid** — menghapus secret
membuat flag baru tidak cocok dengan vault lama (vault ikut dibuat ulang).

## 3. Isolasi runtime

| Runtime | Proses | Binding | Catatan keamanan |
| --- | --- | --- | --- |
| artifact | Tidak ada daemon | — | Hanya berkas di `workspaces/<id>/public` |
| service | Child Flask/Uvicorn (`start_new_session=True`) | `127.0.0.1:<port acak>` | Health check `/healthz`; pidfile `workspaces/<id>/private/lab.pid` (`{pid, pgid, start_ticks, service, port}`) |
| binary | Child wrapper TCP + binary ELF x86_64 | `127.0.0.1:<port acak>` | Health check TCP; input dibatasi; binary dijalankan tanpa privilese tambahan |
| guided | Tidak ada daemon | — | `boot2root_sim.py` dijalankan peserta secara manual; panduan VM opsional |

Aturan proses:

- Port dipilih dengan bind `("127.0.0.1", 0)`.
- Sebelum `SIGTERM`/`SIGKILL` ke PGID, manager memverifikasi `/proc/<pid>/cmdline`
  memuat service yang diharapkan dan start-time proses cocok dengan pidfile.
- Tidak ada `fuser -k`, `killall`, `pkill`, atau kill berdasarkan port.
- Setelah dihentikan, child direap (`os.waitpid(pid, os.WNOHANG)`) sehingga tidak ada
  zombie.
- PID asing yang kebetulan dipakai ulang oleh sistem tidak dibunuh (diuji di
  `tests/test_labs_lifecycle.py::test_stop_never_kills_foreign_pid_from_stale_pidfile`).
- `cleanup_orphans()` saat startup dan `stop_all()` saat shutdown membersihkan child
  terverifikasi.

## 4. Batas aman (scope)

- Semua target hanya loopback dan memakai data sintetis. Jangan mengekspos port ke
  jaringan (`scripts/run.sh` hard-code `127.0.0.1`; jangan menjalankan `uvicorn --host
  0.0.0.0`).
- Layanan tidak melakukan egress internet. Challenge SSRF (26) hanya mengizinkan host
  loopback internal lab.
- Webshell/defensive (24) dan phishing (23) dianalisis secara pasif; skrip inert tidak
  dieksekusi.
- Boot2Root (27–29) adalah **simulasi offline** dan panduan VM opsional; tidak ada VM
  yang dijalankan otomatis, tidak ada perubahan sistem host, cron, sudoers, registry,
  atau layanan Windows nyata.
- Jangan gunakan teknik dari lab ini terhadap sistem tanpa izin tertulis.

## 5. Teardown dan pembersihan

- Hentikan server dengan Ctrl+C / `SIGTERM` (bukan `kill -9`); lifespan shutdown
  menghentikan seluruh layanan lab terverifikasi.
- Bila proses induk mati paksa, jalankan server sekali lagi untuk `cleanup_orphans()`,
  atau hentikan PID/PGID yang tercatat di `data/workspaces/<id>/private/lab.pid` setelah
  memverifikasi cmdline-nya.
- Workspace challenge dapat di-reset dari UI/API (`Reset lab`, wajib `{confirm: true}`);
  reset hanya menghapus workspace dan menyalakan ulang lab, tidak menghapus progress.

## 6. Backup dan privasi

- State belajar ada di `$LKS_DATA_DIR/app.db` (SQLite); `flags.json` dan
  `flag_secret.key` adalah rahasia server-side bermode 0600. Jangan mengunggah
  `data/` ke publik atau commit ke git (`.gitignore` mengecualikan `data/`).
- Attempt log tidak menyimpan plaintext flag; secret tidak pernah dikirim ke frontend.
- Tidak ada telemetri atau analytics; aplikasi sepenuhnya lokal.

## 7. Troubleshooting

| Gejala | Penyebab umum | Solusi |
| --- | --- | --- |
| `frontend/dist belum ada` | Belum build | `bash scripts/setup.sh` |
| `dependensi Python belum lengkap` | Paket kurang | `bash scripts/setup.sh` (membuat `.venv` bila perlu) |
| Bot XSS tidak menangkap cookie | Chromium tidak ditemukan | Pastikan `/usr/bin/chromium` atau set `LKS_CHROMIUM` |
| Uji UI gagal `browserType.launch` | Playwright butuh flag no-sandbox di lingkungan ini | Harness sudah memakai `executablePath: /usr/bin/chromium` + `--no-sandbox` |
| Port 8000 dipakai | Layanan lain | Set `LKS_PORT=8010 bash scripts/run.sh` |
| Flag valid ditolak setelah ganti secret | `LKS_FLAG_SECRET` berbeda / key dihapus | Pakai secret yang sama atau reset `data/` untuk memulai bersih |
| Layanan lab tidak berhenti setelah crash | Child yatim | Jalankan ulang server (cleanup orphan) atau hentikan PID terverifikasi di pidfile |

## 8. Prosedur verifikasi rilis

1. `python3 tests/validate_spec_pack.py`
2. `python3 -m pytest tests -q`
3. `npm run build`
4. `npm run test:ui`
5. `npm run screenshots` (memperbarui `docs/screenshots/`)
6. `bash scripts/verify_clean_setup.sh` (salinan bersih tanpa `node_modules`/`dist`/`data`)

Hasil terakhir dicatat di `docs/TEST_REPORT.md` dan `docs/IMPLEMENTATION_STATUS.md`.
