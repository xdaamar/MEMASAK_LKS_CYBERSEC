# Implementation Plan — BELAJAR_MEMASAK_LKS_CYBER

Status: **EXECUTED** (lihat `docs/IMPLEMENTATION_STATUS.md` untuk hasil akhir)

## 1. Discovery

Saat repo diperiksa, folder kerja hanya berisi tiga dokumen handoff:

- `README.md`
- `START_HERE_FOR_OPENCODE.md`
- `OPEN_CODE_EXECUTION_BRIEF.md`

File yang dirujuk oleh ketiganya (`docs/00`–`docs/10`, `docs/IMPLEMENTATION_PLAN.md`,
`assets/BRAND_AND_MICROCOPY.md`, `challenges/CHALLENGE_CATALOG.md`, 30 folder challenge,
`schemas/challenge_manifest.schema.json`, `tests/validate_spec_pack.py`) **tidak ada** di
folder kerja dan repo remote masih kosong. Karena itu paket spesifikasi direkonstruksi
secara setia dari mandat tiga dokumen tersebut, lalu seluruh aplikasi dibangun dan diuji.
Catatan transparansi ini juga ada di `SPEC_PACKAGE_STATUS.md`.

Lingkungan:

| Komponen | Status |
| --- | --- |
| Python | 3.13.12 (FastAPI, Flask, uvicorn, PyYAML, jsonschema, cryptography, scapy, Pillow, pytest tersedia) |
| Node.js / npm | Tidak ada di PATH; dipasang lokal di `~/.local/node` (v22.14.0) |
| Browser | `/usr/bin/chromium` tersedia untuk bot XSS dan uji UI Playwright |
| Docker | Tidak tersedia; runtime lab dirancang agar tetap playable tanpa Docker |
| Git remote | `git@github.com:xdaamar/MEMASAK_LKS_CYBERSEC.git` (kosong, akses SSH OK) |

## 2. Keputusan arsitektur

- **ADR-0001** — FastAPI + SQLite + React/TypeScript/Vite, tanpa framework CSS berat.
- **ADR-0002** — Runtime lab: artefak offline, layanan loopback child-process, binary TCP
  wrapper, dan simulator offline + panduan VM untuk Boot2Root. Tidak memakai Docker sebagai
  alasan menjalankan target dengan privilese host.
- **ADR-0003** — Flag diturunkan dari secret server-side, disimpan sebagai digest HMAC-SHA256,
  verifikasi constant-time, attempt log tanpa plaintext flag.
- **ADR-0004** — Hint berjenjang, surrender eksplisit, walkthrough terkunci server-side,
  refleksi/debrief, review queue, timer, catatan.

## 3. Milestone dan commit bertahap

| Milestone | Isi | Commit |
| --- | --- | --- |
| M0 | Dokumen handoff awal | `chore: import handoff documents` |
| M1 | Rekonstruksi docs, plan, ADR, brand, schema, katalog | `docs: reconstruct spec pack, plan and ADRs` |
| M2 | Backend foundation: config, DB migrasi, registry, flags, scoring, API | `feat(backend): ...` |
| M3 | 30 challenge builder + artefak reproducible + 7 layanan web + 2 binary TCP + 3 simulator Boot2Root | `feat(labs): ...` |
| M4 | Konten 30 challenge (manifest, brief, hints, walkthrough, debrief) + validator | `feat(challenges): ...` |
| M5 | Frontend React/TS responsif + aksesibilitas + seluruh alur belajar | `feat(frontend): ...` |
| M6 | Test suite (pytest, solusi 30 challenge, keamanan, Playwright UI) + screenshot | `test: ...` |
| M7 | README final, status implementasi, laporan test, security notes, clean-state verify | `docs: ...` |

Setiap milestone di-commit dan di-push ke `origin/main` agar dapat di-rollback.

## 4. Cakupan 30 challenge

Lihat `docs/01_LKS_2026_SKILL_MATRIX.md`, `challenges/CHALLENGE_CATALOG.md`, dan
`docs/02_CURRICULUM_30_DAYS.md`. Distribusi:

- Hardening Linux/Windows/AD: 4
- Web offensive (IDOR, SQLi, SSTI, LFI, XSS, JWT, SSRF): 7
- Crypto (Vigenere, XOR, RSA, AES-CBC bit-flip): 4
- Digital forensics (carving, PCAP, web log, Windows artifacts): 4
- Binary exploitation (stack BOF, format string): 2
- Reverse engineering (license binary, Python bytecode): 2
- Defensive CTF (phishing inert script, webshell IR): 2
- Boot2Root (Linux cron, Linux sudo, Windows unquoted service; simulator offline + panduan VM): 3
- Misc (steganografi PNG+ZIP, password cracking): 2

Total: **30**.

## 5. Verifikasi

- `python3 tests/validate_spec_pack.py`
- `python3 -m pytest tests -q` (registry, API, alur belajar, keamanan, lifecycle lab,
  solve path 30 challenge melalui artefak/layanan/binary/simulator)
- `npm run build` dan `npm run test:ui` (Playwright terhadap stack berjalan)
- `bash scripts/verify_clean_setup.sh` dari salinan bersih
- Skenario negatif: walkthrough sebelum surrender, flag leak di API publik/frontend bundle,
  traversal file lab, reset tanpa konfirmasi, bind non-loopback.
