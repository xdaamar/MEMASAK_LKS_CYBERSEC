# 10 — Backlog Implementasi

Status: **SELESAI** — seluruh milestone di bawah dieksekusi, diuji, dan di-commit
bertahap ke `origin/main` (lihat `docs/IMPLEMENTATION_STATUS.md` dan
`docs/TEST_REPORT.md`).

## M0 — Discovery dan dokumen handoff

- [x] Baca `README.md`, `START_HERE_FOR_OPENCODE.md`, `OPEN_CODE_EXECUTION_BRIEF.md`
- [x] Tidak menyentuh/ membaca repo tetangga `KILAS_LAB`
- [x] Import dokumen handoff ke repo `BELAJAR_MEMASAK_LKS_CYBER` dan commit awal
- [x] Catat bahwa `docs/`–`tests/validate_spec_pack.py` belum ada (`SPEC_PACKAGE_STATUS.md`)

## M1 — Rekonstruksi paket spesifikasi dan perencanaan

- [x] Rekonstruksi `docs/00`–`docs/10`, `docs/IMPLEMENTATION_PLAN.md`, `assets/BRAND_AND_MICROCOPY.md`
- [x] `docs/adr/0001` stack, `0002` isolasi runtime, `0003` data model & flag, `0004` alur belajar
- [x] `schemas/challenge_manifest.schema.json`
- [x] `challenges/CHALLENGE_CATALOG.md` dan 30 folder challenge lengkap
- [x] `tests/validate_spec_pack.py`

## M2 — Backend foundation

- [x] `config.py`, `db.py` + migrasi, helper waktu UTC
- [x] `flags.py`: derivasi HMAC-SHA256, digest vault, verifikasi constant-time
- [x] `registry.py`: validasi schema, load 30 challenge, merge hint/walkthrough/debrief
- [x] `store.py`: progress, scoring, hint, surrender, walkthrough, timer, notes, reflection,
      dashboard, plan, skills, review
- [x] `api.py`: seluruh endpoint `/api/*` + validasi Pydantic
- [x] `main.py`: lifespan, security headers, SPA fallback, health
- [x] `labs.py`: prepare/start/stop/reset/status/files, pidfile terverifikasi `/proc`,
      reap zombie, orphan cleanup, health HTTP/TCP

## M3 — Lab builder, layanan, binary, simulator

- [x] Builder deterministik 30 challenge (`BUILD_VERSION = 4`): `labs/builders/`
- [x] Layanan Flask loopback: 05 IDOR, 06 SQLi, 07 SSTI, 08 LFI, 09 XSS + admin bot, 10 JWT,
      14 AES-CBC bit-flip, 26 SSRF
- [x] Binary x86_64: 19 stack BOF (`bof.c`), 20 format string (`fmt.c`), 21 license binary
      (build dari template `license.c.tmpl`)
- [x] TCP wrapper `services/tcp_binary/server.py`
- [x] Simulator Boot2Root `boot2root_sim.py` (27–29) + `VM_GUIDE.md` opsional

## M4 — Konten 30 challenge

- [x] `manifest.yaml` valid schema untuk 30 challenge, biaya hint sesuai kesulitan
- [x] `PUBLIC_BRIEF.md`, `HINTS.yaml` (≥3 non-spoiler), `WALKTHROUGH.md` terikat endpoint/
      file/command nyata, `DEBRIEF.md`
- [x] Tidak ada token flag di berkas publik
- [x] Guided 27–29 jujur sebagai simulasi offline + panduan VM opsional

## M5 — Frontend React/TypeScript/Vite

- [x] Layout responsif + drawer mobile, brand Dapur LKS
- [x] Halaman Dashboard, Katalog, Challenge (4 tab), Rencana, Peta Skill, Review,
      Referensi, 404
- [x] Markdown aman (`marked` + `DOMPurify`), modal surrender, toast, error/loading state
- [x] Perbaikan bug: checkbox `needs_review`, modal fixed positioning (animasi `.page`),
      zombie process handling di lab manager

## M6 — Test, UI test, screenshot

- [x] `tests/test_registry_spec.py`, `test_api_security.py`, `test_learning_flow.py`,
      `test_labs_lifecycle.py`, `test_live_challenges.py`, `test_offline_challenges.py`
- [x] Jalur solve nyata 30 challenge melalui lab start → target/artefak → submit
- [x] Playwright UI 22 skenario (`tests/ui/run_ui_tests.mjs`) + harness
- [x] Screenshot 16 gambar (`tests/ui/capture_screenshots.mjs` → `docs/screenshots/`)

## M7 — Operasional dan dokumentasi akhir

- [x] `scripts/env.sh`, `setup.sh`, `run.sh`, `build_labs.py`, `verify_clean_setup.sh`
- [x] README final dengan instruksi setup/run/test
- [x] `docs/IMPLEMENTATION_STATUS.md`, `docs/TEST_REPORT.md`, `SECURITY_NOTES.md`
- [x] Verifikasi akhir: validator, pytest penuh, build frontend, UI test, screenshot,
      clean setup
- [x] Commit bertahap dan push ke `origin/main`

## Backlog lanjutan (opsional, di luar mandat)

- [ ] Mode multi-pengguna dengan autentikasi terpisah (saat ini single-user lokal)
- [ ] Ekspor progress ke JSON untuk portofolio peserta
- [ ] Variasi challenge tambahan per domain di luar 30 hari inti
- [ ] Integrasi VM lokal nyata untuk Boot2Root bila lingkungan peserta mendukung
