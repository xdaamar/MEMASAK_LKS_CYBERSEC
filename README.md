# BELAJAR_MEMASAK_LKS_CYBER — Dapur LKS

**Dapur LKS** adalah platform latihan CTF lokal (single-user) berisi **30 challenge
keamanan siber** untuk 30 hari belajar, dengan backend FastAPI + SQLite dan frontend
React + TypeScript + Vite. Semua target berjalan di **`127.0.0.1`** dengan data
sintetis; tidak membutuhkan Docker, VM, atau internet.

> *Masak skill cyber, satu hari satu challenge.*
> *Belajar sampai paham, bukan sekadar dapat flag.*

Repo ini semula berupa paket handoff (`README.md`, `START_HERE_FOR_OPENCODE.md`,
`OPEN_CODE_EXECUTION_BRIEF.md`). Dokumen dan 30 paket challenge yang dirujuk handoff
belum ada saat mulai, sehingga direkonstruksi dari mandat handoff — lihat
`SPEC_PACKAGE_STATUS.md`. Seluruh aplikasi, lab, test, screenshot, dan dokumentasi
telah dibangun dan diverifikasi di repo ini. Status akhir: lihat
`docs/IMPLEMENTATION_STATUS.md` dan `docs/TEST_REPORT.md`.

## Mulai cepat

```bash
# 1. Setup (cek/instal dependensi Python & Node, build frontend,
#    build artefak 30 challenge deterministik, validasi spec pack)
bash scripts/setup.sh

# 2. Jalankan di http://127.0.0.1:8000 (loopback saja; Ctrl+C untuk berhenti)
bash scripts/run.sh

# Opsional: port lain
LKS_PORT=8010 bash scripts/run.sh
```

Persyaratan: Linux x86_64, Python 3.11+ (diuji 3.13.12), Node.js ≥ 18 (diuji v22.14.0),
Chromium di `/usr/bin/chromium` untuk admin bot XSS challenge 09 serta uji UI/screenshot.
Bila Node tidak ada di `PATH`, `scripts/env.sh` menambahkan `~/.local/node/bin`.

Variabel lingkungan: `LKS_DATA_DIR` (default `data/`), `LKS_FLAG_SECRET` (default
file `data/flag_secret.key` mode 0600), `LKS_PORT` (default `8000`), `LKS_CHROMIUM`.

## Menjalankan test

```bash
python3 tests/validate_spec_pack.py     # validasi dokumen, schema, 30 challenge, hint, guided, README
python3 -m pytest tests -q              # test backend, keamanan, lifecycle lab, solve 30 challenge
npm run build                           # tsc --noEmit && vite build (wajib sebelum uji UI)
npm run test:ui                         # Playwright UI 22 skenario (Chromium /usr/bin/chromium)
npm run screenshots                     # regenerasi docs/screenshots/ (16 gambar)
bash scripts/verify_clean_setup.sh      # setup + run + cek runtime dari salinan bersih
```

Harness Playwright memakai `executablePath: '/usr/bin/chromium'` dengan argumen
`--no-sandbox --disable-dev-shm-usage --disable-gpu` (atau `LKS_CHROMIUM`).

## Fitur

- **30 challenge playable** (1 per hari) di 10 domain: Hardening Linux & Windows,
  Active Directory, Offensive Web, Kriptografi, Digital Forensics, Binary Exploitation,
  Reverse Engineering, Defensive Operations, Boot2Root, Misc & Steganography.
- **Empat runtime** yang diungkap jujur di UI dan katalog:
  - `artifact` (17) — berkas sintetis offline di workspace (hardening, crypto, forensics, RE, defensive, misc).
  - `service` (8) — layanan rentan Flask loopback di port acak: 05 IDOR, 06 SQLi,
    07 SSTI, 08 LFI, 09 stored XSS + admin bot, 10 JWT lemah, 14 AES-CBC bit-flip, 26 SSRF.
  - `binary` (2) — binary ELF x86_64 (19 stack BOF, 20 format string) di balik TCP wrapper loopback.
  - `guided` (3) — Boot2Root 27–29 memakai **simulator offline** (`boot2root_sim.py`) +
    panduan VM opsional (`VM_GUIDE.md`); banner UI menyatakan ini bukan VM nyata.
- **Hint berbayar bertahap** (min. 3 per challenge; biaya easy 10/15/20, medium 20/30/40,
  hard 30/45/60) — isi hint terkunci tidak pernah dikirim API.
- **Walkthrough terkunci server-side** — hanya terbuka lewat aksi menyerah eksplisit
  (`POST .../surrender` dengan `{confirm:true}` + modal konfirmasi), tercatat, dan tidak
  menghapus status belajar/skor yang sudah diperoleh.
- **Flag aman** — diturunkan dari secret 256-bit via HMAC-SHA256, vault hanya menyimpan
  digest, verifikasi constant-time, attempt log tanpa plaintext flag.
- **Alur belajar lengkap** — timer server-side, catatan, debrief & mitigasi, refleksi,
  tandai perlu diulang, antrean review, dashboard, katalog terfilter, rencana 30 hari,
  peta skill, referensi eksternal opsional.
- **UI Dapur LKS** — tema gelap hangat, responsif (desktop + drawer mobile 390px),
  aksesibel, markdown aman (`marked` + `DOMPurify`), CSP ketat.
- **Lab manager aman** — child process `start_new_session=True`, verifikasi `/proc`
  (cmdline + start-time) sebelum `SIGTERM`/`SIGKILL` ke PGID, reap zombie, pidfile
  stale/asing tidak dibunuh, orphan cleanup, reset workspace tanpa menghapus progress.

## Peta 30 challenge

| Hari | ID | Domain | Runtime |
| --- | --- | --- | --- |
| 01 | `01-linux-ssh-sudo-audit` | Hardening Linux & Windows | artifact |
| 02 | `02-linux-suid-triage` | Hardening Linux & Windows | artifact |
| 03 | `03-windows-service-baseline` | Hardening Linux & Windows | artifact |
| 04 | `04-ad-acl-posture` | Active Directory | artifact |
| 05 | `05-web-idor-invoice` | Offensive Web | service |
| 06 | `06-web-sqli-login` | Offensive Web | service |
| 07 | `07-web-ssti-preview` | Offensive Web | service |
| 08 | `08-web-lfi-gateway` | Offensive Web | service |
| 09 | `09-web-xss-guestbook` | Offensive Web | service |
| 10 | `10-web-jwt-weak-secret` | Offensive Web | service |
| 11 | `11-crypto-vigenere-crib` | Kriptografi | artifact |
| 12 | `12-crypto-xor-repeating` | Kriptografi | artifact |
| 13 | `13-crypto-rsa-low-exponent` | Kriptografi | artifact |
| 14 | `14-crypto-aes-cbc-bitflip` | Kriptografi | service |
| 15 | `15-forensics-disk-carving` | Digital Forensics | artifact |
| 16 | `16-forensics-pcap-dns-exfil` | Digital Forensics | artifact |
| 17 | `17-forensics-web-log-timeline` | Digital Forensics | artifact |
| 18 | `18-forensics-windows-artifacts` | Digital Forensics | artifact |
| 19 | `19-binary-stack-bof` | Binary Exploitation | binary |
| 20 | `20-binary-format-string` | Binary Exploitation | binary |
| 21 | `21-re-license-binary` | Reverse Engineering | artifact |
| 22 | `22-re-python-bytecode` | Reverse Engineering | artifact |
| 23 | `23-defensive-phishing-script` | Defensive Operations | artifact |
| 24 | `24-defensive-webshell-ir` | Defensive Operations | artifact |
| 25 | `25-misc-stego-png-zip` | Misc & Steganography | artifact |
| 26 | `26-web-ssrf-preview` | Offensive Web | service |
| 27 | `27-boot2root-linux-cron` | Boot2Root | guided |
| 28 | `28-boot2root-linux-sudo` | Boot2Root | guided |
| 29 | `29-boot2root-windows-unquoted` | Boot2Root | guided |
| 30 | `30-misc-password-cracking` | Misc & Steganography | artifact |

Katalog lengkap (judul, tingkat, poin, biaya hint, berkas lab): `challenges/CHALLENGE_CATALOG.md`.
Setiap challenge memiliki `manifest.yaml`, `PUBLIC_BRIEF.md`, `HINTS.yaml` (≥3),
`WALKTHROUGH.md`, `DEBRIEF.md` di `challenges/<id>/`.

## Struktur repo

```
backend/app/       FastAPI: api, store, flags, registry, labs manager, migrations
labs/              builder deterministik, builders artefak, sumber binary, simulator
services/          layanan Flask rentan loopback, TCP wrapper, admin bot XSS
frontend/          React 18 + TS + Vite (src/pages, src/components, styles.css)
challenges/        katalog + 30 paket challenge
schemas/           JSON Schema manifest challenge
scripts/           setup.sh, run.sh, verify_clean_setup.sh, build_labs.py, env.sh
tests/             pytest suite, validator spec pack, tests/ui (Playwright)
docs/              00–10, ADR, status, laporan test, screenshot
assets/            brand & microcopy
```

## Dokumentasi

- `docs/00_AUDIT_AND_TARGET.md` — discovery, lingkungan, kebutuhan → keputusan, risiko.
- `docs/01_LKS_2026_SKILL_MATRIX.md` — matriks 30 challenge × domain/skill.
- `docs/02_CURRICULUM_30_DAYS.md` — rencana belajar 30 hari.
- `docs/03_PLATFORM_ARCHITECTURE.md` — arsitektur, API, DB, lifecycle lab.
- `docs/04_CLUES_WALKTHROUGHS_SCORING.md` — hint, surrender, walkthrough, scoring, review.
- `docs/05_UI_UX_SPEC.md` — brand, halaman, interaksi, aksesibilitas.
- `docs/06_RESOURCE_LIBRARY.md` — 14 resource eksternal opsional.
- `docs/07_OPERATIONS_AND_SAFETY.md` — setup, env, isolasi, batas aman, troubleshooting.
- `docs/08_ACCEPTANCE_TESTS.md` — kriteria selesai → test otomatis.
- `docs/09_RESEARCH_REFERENCES.md` — standar & referensi.
- `docs/10_IMPLEMENTATION_BACKLOG.md` — milestone dan status.
- `docs/IMPLEMENTATION_STATUS.md`, `docs/TEST_REPORT.md`, `SECURITY_NOTES.md`,
  `SPEC_PACKAGE_STATUS.md`, `docs/screenshots/README.md`, `docs/adr/*`.

## Keamanan dan batasan yang diungkap

- Aplikasi ditujukan untuk **single-user lokal** tanpa login; jangan diekspos ke jaringan.
  `scripts/run.sh` meng-hard-code host `127.0.0.1`.
- Layanan rentan (05–10, 14, 26) dan binary (19, 20) sengaja memiliki kerentanan dan
  berjalan sebagai child process user yang sama tanpa isolasi container/VM; ini diterima
  dalam model ancaman lokal. Detail di `SECURITY_NOTES.md`.
- Challenge Windows/AD (03, 04, 29) tidak menjalankan Windows/AD nyata — memakai export
  sintetis dan simulator offline.
- Boot2Root 27–29 adalah **simulasi offline + panduan VM opsional**, bukan VM yang
  dijalankan platform.
- Semua data sintetis; tidak ada internet yang dibutuhkan untuk menyelesaikan lab.

## Riwayat handoff

Dokumen asli `START_HERE_FOR_OPENCODE.md` dan `OPEN_CODE_EXECUTION_BRIEF.md` tetap
dipertahankan sebagai catatan mandat. `SPEC_PACKAGE_STATUS.md` mencatat bahwa paket
spesifikasi direkonstruksi dari mandat tersebut sebelum implementasi.
