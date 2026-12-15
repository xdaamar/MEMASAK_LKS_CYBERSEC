# 03 — Arsitektur Platform

## 1. Ringkasan

Dapur LKS adalah aplikasi web lokal single-user yang terdiri dari tiga lapisan:

```
Browser (React 18 + TypeScript + Vite)
        │  fetch /api/* (same-origin, JSON)
        ▼
FastAPI (backend/app) ── SQLite (data/app.db) + flag vault (data/flags.json)
        │
        ▼
Lab Manager (backend/app/labs.py)
  ├─ artifact : menyalin build/<id>/public → workspaces/<id>/public
  ├─ service  : child process Flask/Uvicorn di 127.0.0.1:<port acak>
  ├─ binary   : child process TCP wrapper + binary ELF x86_64 di loopback
  └─ guided   : simulator offline boot2root_sim.py + panduan VM opsional
```

Tidak ada dependensi Docker, tidak ada port yang bind ke antarmuka non-loopback, dan
frontend tidak pernah menerima flag, digest, walkthrough terkunci, hint terkunci,
maupun debrief sebelum terbuka.

## 2. Struktur direktori

| Path | Isi |
| --- | --- |
| `backend/app/main.py` | Factory FastAPI, lifespan (init DB, build artefak, registry, cleanup orphan), security header, static SPA fallback |
| `backend/app/api.py` | Semua route `/api/*`, validasi Pydantic body, pemetaan error |
| `backend/app/store.py` | Progress, scoring, hint, surrender, walkthrough, timer, catatan, refleksi, dashboard, plan, skills, review |
| `backend/app/flags.py` | Derivasi flag HMAC-SHA256, digest vault, verifikasi constant-time |
| `backend/app/registry.py` | Memuat & memvalidasi 30 manifest terhadap JSON Schema; merge hints/walkthrough/debrief |
| `backend/app/labs.py` | Lab manager: prepare, start, stop, reset, status, file download, pidfile, health check, orphan cleanup |
| `backend/app/config.py` | Path data, secret, frontend dist, docs; `LKS_DATA_DIR` dan `LKS_FLAG_SECRET` |
| `backend/app/db.py`, `migrations/` | Koneksi SQLite, migrasi berurutan, helper waktu UTC |
| `backend/app/resources.py` | Kurasi 14 resource eksternal opsional |
| `backend/app/flags.py` dsb. | — |
| `labs/builder.py`, `labs/builders/` | Builder deterministik untuk artefak, layanan, binary, simulator |
| `labs/binaries/` | Sumber C binary rentan (`bof.c`, `fmt.c`, `license.c.tmpl`) |
| `labs/simulators/` | Template simulator Boot2Root Linux/Windows |
| `services/` | Layanan Flask loopback + TCP wrapper + admin bot Chromium |
| `scripts/` | `setup.sh`, `run.sh`, `verify_clean_setup.sh`, `build_labs.py`, `env.sh` |
| `tests/` | Pytest suite, validator spec pack, UI Playwright (`tests/ui/`) |
| `frontend/` | React/TypeScript/Vite, `src/pages`, `src/components`, `src/styles.css` |
| `challenges/` | Katalog + 30 folder challenge (manifest, brief, hints, walkthrough, debrief) |
| `schemas/` | `challenge_manifest.schema.json` (JSON Schema Draft 2020-12) |
| `docs/` | Dokumen ini, ADR, status, laporan test, screenshot |

## 3. Kontrak challenge

Setiap folder `challenges/<id>/` berisi:

- `manifest.yaml` — id, day, slug, judul/subjudul, kategori, domain, difficulty, base
  points, estimasi menit, runtime, lab files, skills, hint_costs, mitigations,
  reflection_questions, safe_scope, flag (format & deskripsi saja). Tanpa flag/digest,
  tanpa walkthrough/hint body.
- `PUBLIC_BRIEF.md` — skenario, objektif, kriteria sukses, batas aman.
- `HINTS.yaml` — ≥3 hint berurutan dengan level, judul, body non-spoiler, biaya.
- `WALKTHROUGH.md` — langkah teknis aktual, hanya dikirim setelah surrender eksplisit.
- `DEBRIEF.md` — akar penyebab, bukti, mitigasi; hanya dikirim setelah solve/surrender.

Schema melarang properti `walkthrough_md`, `hint_bodies`, `flag_value`, `flag_digest`
di manifest. Registry menggabungkan file terpisah menjadi objek challenge internal;
API publik memilih field secara eksplisit (allow-list).

## 4. Skema database (SQLite, migrasi 001–...)

| Tabel | Kolom kunci | Guna |
| --- | --- | --- |
| `progress` | `challenge_id` PK, `status`, stempel waktu, `timer_*`, `hints_*`, `score`, `wrong_attempts`, `total_attempts`, `reflection_completed_at`, `needs_review`, `reviewed_at`, `walkthrough_unlocked_at`, `surrendered_at` | State belajar per challenge |
| `attempt_log` | `id`, `challenge_id`, `submitted_at`, `correct` | Jejak percobaan; **tanpa** plaintext flag |
| `hint_unlocks` | `challenge_id`, `level` PK gabungan, `unlocked_at` | Hint yang sudah dibuka |
| `notes` | `challenge_id` PK, `content`, `updated_at` | Catatan peserta |
| `reflections` | `challenge_id` PK, `answers_json`, `needs_review`, `completed_at`, `updated_at` | Refleksi |
| `lab_events` | `id`, `challenge_id`, `action`, `detail`, `created_at` | Audit siklus hidup lab |
| `app_state` | `key` PK, `value` | Metadata aplikasi |

Status progress: `not_started`, `in_progress`, `solved`, `walkthrough_open`.

## 5. API publik

| Method & path | Fungsi |
| --- | --- |
| `GET /api/health`, `/api/meta` | Status server dan metadata brand/versi |
| `GET /api/challenges` | Katalog + filter `domain`, `difficulty`, `category`, `status`, `q` |
| `GET /api/challenges/{cid}` | Detail (hint hanya yang terbuka, debrief hanya bila terbuka, info `next_hint`) |
| `POST /api/challenges/{cid}/submit` | Verifikasi flag `{flag}` |
| `POST /api/challenges/{cid}/hints/{level}/unlock` | Buka hint berikutnya secara berurutan |
| `POST /api/challenges/{cid}/surrender` | Buka walkthrough, wajib `{confirm: true}` |
| `GET /api/challenges/{cid}/walkthrough` | 403 sampai surrender |
| `POST /api/challenges/{cid}/timer` | `{"action": "start|pause|reset"}` |
| `GET/PUT /api/challenges/{cid}/notes` | Catatan (maks 20.000 karakter) |
| `POST /api/challenges/{cid}/reflection` | Simpan refleksi (hanya bila debrief terbuka) |
| `GET /api/challenges/{cid}/attempts` | Riwayat percobaan tanpa plaintext |
| `POST /api/challenges/{cid}/lab/start|stop|reset` | Siklus hidup lab; reset wajib `{confirm: true}` |
| `GET /api/challenges/{cid}/lab/status` | Status runtime |
| `GET /api/challenges/{cid}/files`, `/files/{filename}` | Daftar & unduh berkas publik workspace |
| `GET /api/dashboard`, `/plan`, `/skills`, `/review`, `/resources` | Agregat belajar |

Kode error: 400 reset/surrender tanpa konfirmasi, 403 walkthrough/refleksi terkunci,
404 challenge/file/hint tidak ada, 409 hint tidak berurutan / aksi tidak valid, 422
body tidak valid.

## 6. Siklus hidup lab

1. **Build** (`scripts/build_labs.py` / startup `builder.ensure_all_built()`): menghasilkan
   `data/build/<id>/{public,private}` secara deterministik untuk 30 challenge
   (`BUILD_VERSION = 4`). Artefak tidak mengandung flag plaintext; fragmen aktif
   dirakit peserta dari artefak.
2. **Start**: lab manager membuat workspace bersih (bila belum ada), menyalin build
   publik, menyalin private seed binary bila ada. Untuk `artifact`/`guided`, start hanya
   menyiapkan berkas. Untuk `service`: memilih port bebas loopback, menjalankan child
   `python3 services/<...>/server.py --host 127.0.0.1 --port <port>` dengan
   `start_new_session=True`, menunggu health check HTTP (`/healthz`) atau TCP, lalu
   menulis pidfile JSON. Untuk `binary`: binari ELF dijalankan lewat `tcp_binary` wrapper.
3. **Stop**: membaca pidfile, memverifikasi `/proc/<pid>/cmdline` dan start-time proses
   cocok dengan yang dicatat, mengirim `SIGTERM` lalu `SIGKILL` ke PGID child, dan
   mereap dengan `waitpid(WNOHANG)`. PID asing/stale tidak pernah dibunuh.
4. **Reset**: stop → hapus workspace → start ulang. State belajar di SQLite tidak
   tersentuh.
5. **Shutdown/orphan**: `manager.stop_all()` saat shutdown; `cleanup_orphans()` saat
   startup menutup child terverifikasi yang tertinggal dari sesi sebelumnya.

## 7. Keamanan aplikasi

- Bind loopback hard-coded di `scripts/run.sh` (`127.0.0.1`); layanan lab memilih port
  loopback acak.
- Header keamanan: `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`,
  `Permissions-Policy` tanpa kamera/mikrofon/geolokasi, CSP `default-src 'self'` dengan
  script hanya self-hosted.
- Frontend merender markdown dengan `marked` + `DOMPurify`.
- Unduhan file memakai allow-list regex nama berkas
  `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`, menolak slash, `..`, symlink, dan path di luar
  direktori publik challenge.
- Flag: secret 256-bit dari `LKS_FLAG_SECRET` atau `data/flag_secret.key` (mode 0600);
  flag diturunkan `LKS{HMAC_SHA256(secret, "flag:<id>")[:24]}`; vault `data/flags.json`
  (0600) hanya menyimpan digest `HMAC_SHA256(secret, "verify:<id>:<flag>")`.

## 8. Frontend

- React 18 + TypeScript 5.7 + Vite 6, React Router 6; CSS kustom tanpa framework.
- Halaman: Dashboard (`/`), Katalog (`/katalog`), Challenge (`/challenge/:cid`), Rencana
  30 hari (`/rencana`), Peta skill (`/skill`), Review (`/review`), Referensi
  (`/referensi`), 404.
- `api.ts` membungkus fetch + penanganan error; `types.ts` hanya berisi tipe.
- `ChallengePage` memiliki empat tab: **Misi & Lab**, **Hint & Walkthrough**,
  **Debrief & Refleksi**, **Catatan**. Status lab di-poll saat berjalan; timer memakai
  state server.
- Layout responsif: sidebar tetap di desktop, drawer + overlay di mobile (≤980px), tanpa
  overflow horizontal pada 390×844.

## 9. Build, test, dan operasi

- `bash scripts/setup.sh` — cek/instal dependensi Python, pasang dependensi Node,
  build frontend, build artefak deterministik, validasi spec pack.
- `bash scripts/run.sh` — menjalankan Uvicorn di `127.0.0.1:${LKS_PORT:-8000}`.
- `python3 -m pytest tests -q` — suite backend, keamanan, lifecycle, solve 30 challenge.
- `npm run build`, `npm run test:ui`, `npm run screenshots` — frontend, Playwright UI,
  screenshot dokumentasi.
- `bash scripts/verify_clean_setup.sh` — uji setup dari salinan bersih di direktori
  sementara.
