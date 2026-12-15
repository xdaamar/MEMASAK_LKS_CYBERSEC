# Security Notes — Dapur LKS

Dokumen ini merangkum model ancaman, kontrol keamanan yang diterapkan, dan batasan yang
diakui secara terbuka untuk `BELAJAR_MEMASAK_LKS_CYBER`.

## 1. Model ancaman dan asumsi

- **Single-user lokal**: aplikasi dijalankan peserta di mesin sendiri dan hanya bind
  `127.0.0.1`. Tidak ada autentikasi multi-pengguna, otorisasi per pengguna, atau
  proteksi CSRF lintas-origin karena tidak ada origin lain yang dipercaya. Jangan
  mengekspos port aplikasi ke LAN/internet.
- **Tanpa Docker/VM**: layanan rentan dan binary challenge berjalan sebagai child
  process user yang sama. Isolasi kernel-level tidak diklaim. Risiko diterima karena
  seluruh target loopback, data sintetis, dan dijalankan atas permintaan peserta.
- **Tanpa internet**: lab tidak membutuhkan egress; resource eksternal hanya tautan
  bacaan opsional.

## 2. Aset yang dilindungi

| Aset | Lokasi | Perlindungan |
| --- | --- | --- |
| Secret flag | env `LKS_FLAG_SECRET` atau `data/flag_secret.key` (mode 0600) | Tidak pernah dikirim ke frontend/API; acak 256-bit (`secrets.token_hex(32)`) bila dibuat |
| Vault digest flag | `data/flags.json` (0600) | Hanya digest `HMAC_SHA256(secret, "verify:<id>:<flag>")`, bukan plaintext flag |
| State belajar | `data/app.db` (SQLite) | Tidak menyimpan plaintext flag; attempt log hanya `correct`, waktu |
| Walkthrough, hint, debrief terkunci | `challenges/<id>/` di server | Allow-list API; hanya field terbuka yang dikirim |
| Berkas privat layanan | `data/workspaces/<id>/private`, `data/build/<id>/private` | Tidak pernah dilayani endpoint unduhan publik |
| Artifact & workspace | `data/build`, `data/workspaces` | `.gitignore`; unduhan divalidasi allow-list |

## 3. Flag dan verifikasi

- `derive_flag(cid, secret) = "LKS{" + HMAC_SHA256(secret, "flag:<cid>")[:24] + "}"`.
- `digest_flag(cid, flag, secret) = HMAC_SHA256(secret, "verify:<cid>:<flag>")`.
- Verifikasi: server menghitung digest dari input peserta lalu membandingkan dengan
  vault memakai `hmac.compare_digest` (constant-time). Input di-trim dan dibatasi
  1–256 karakter.
- Flag tidak ada di `manifest.yaml`, `HINTS.yaml`, `PUBLIC_BRIEF.md`, `DEBRIEF.md`,
  `WALKTHROUGH.md`, respons API sebelum solve, bundle frontend, maupun `attempt_log`.
- Build artefak deterministik dari seed tetap + secret; menghapus/mengganti secret
  membuat flag berubah dan vault dibangun ulang (state lama tidak valid — reset `data/`).

## 4. Kontrol kebocoran API

- `GET /api/challenges/{cid}` hanya mengembalikan:
  - hint yang levelnya ada di tabel `hint_unlocks`;
  - `next_hint: {level, cost}` (bukan isi);
  - `debrief_md`, `mitigations`, `reflection_questions` hanya bila `status == solved`
    atau `surrendered_at` terisi;
  - walkthrough **tidak pernah** ada di detail; hanya via `GET .../walkthrough` yang
    mengembalikan `403` sampai `walkthrough_unlocked_at` terisi.
- `POST /surrender` dan `POST /lab/reset` mewajibkan body `{confirm: true}` (boolean);
  tanpa itu `400`/`422`.
- Hint hanya terbuka berurutan; lompatan level `409`; level tak ada `404`; buka ulang
  idempoten tanpa biaya tambahan.
- Refleksi ditolak `403` sebelum debrief terbuka.
- Route `/api/*` tak dikenal mengembalikan `404` JSON (tidak jatuh ke fallback SPA).
- Test keamanan memindai respons publik terhadap flag nyata 30 challenge, digest vault,
  secret, dan potongan walkthrough; memindai bundle `frontend/dist/assets/*.js` terhadap
  token flag dan secret.

## 5. Isolasi proses lab

- Port dipilih dengan bind `("127.0.0.1", 0)`; child dijalankan
  `subprocess.Popen(..., start_new_session=True)` dan hanya bind loopback.
- Pidfile (`workspaces/<id>/private/lab.pid`) mencatat `pid`, `pgid`,
  `start_ticks`, `service`, `port`.
- Sebelum mengirim sinyal, manager memeriksa `/proc/<pid>/cmdline` cocok dengan modul
  lab yang diharapkan dan start-time proses cocok dengan catatan. Baru kemudian
  `SIGTERM` (lalu `SIGKILL` bila perlu) ke PGID child.
- Tidak ada `fuser -k`, `pkill`, `killall`, atau kill berdasarkan port.
- Setelah dihentikan, child direap (`os.waitpid(pid, os.WNOHANG)`) — tidak ada zombie.
- PID asing pada pidfile stale tidak dibunuh (diuji eksplisit dengan proses `sleep`
  asing).
- `cleanup_orphans()` saat startup dan `stop_all()` saat shutdown.
- Reset menghapus hanya workspace challenge (`{confirm:true}`), tidak menyentuh SQLite.

## 6. Keamanan web

- **CSP**: `default-src 'self'`; script hanya `'self'`; `connect-src 'self'`; gambar
  `'self' data:`; `frame-ancestors 'none'`; `base-uri 'self'`; `form-action 'self'`.
  (Style inline diizinkan untuk React; script tidak.)
- **Header**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: no-referrer`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`.
- **Markdown**: `marked` + `DOMPurify` (frontend) sebelum `dangerouslySetInnerHTML`.
- **React escaping** untuk seluruh teks dinamis.
- **Unduhan file**: nama file wajib cocok `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`
  (menolak slash, `..`, NUL), target di-resolve dan harus berada langsung di direktori
  publik challenge, symlink ditolak, file privat tidak dapat dijangkau.
- **Validasi input**: Pydantic membatasi panjang flag (≤256), catatan (≤20.000),
  jawaban refleksi (≤10), aksi timer/flag terbatas; ID challenge tak dikenal `404`.
- **Layanan rentan sengaja** (SQLi, SSTI, IDOR, LFI, XSS, JWT lemah, SSRF, AES-CBC
  bit-flip, BOF, format string) hanya untuk latihan lokal dan tidak boleh dianggap
  contoh kode produksi.

## 7. Batasan yang diakui

1. Tidak ada autentikasi/otorisasi pengguna; keamanan bergantung pada bind loopback.
2. Tidak ada isolasi OS-level untuk layanan/binary latihan; peserta diingatkan hanya
   menjalankan di mesin latihan.
3. `GET /api/challenges/{cid}/files` hanya melayani direktori publik workspace; tetapi
   peserta dapat menjalankan `boot2root_sim.py` atau binary yang disediakan sebagai user
   sendiri (sesuai desain latihan).
4. Windows/AD dan Boot2Root tidak memakai VM nyata; lihat `docs/IMPLEMENTATION_STATUS.md`.
5. XSS admin bot memakai Chromium headless dengan `--no-sandbox` di lingkungan ini dan
   hanya mengunjungi URL lab loopback.
6. Screenshot documentation memakai server/data dir sementara dan secret sekali pakai.

## 8. Verifikasi keamanan

- `tests/test_api_security.py` — 14 test (kebocoran API/bundle, hint/walkthrough gating,
  vault & secret, header, traversal/symlink, input malformed, reset confirm).
- `tests/test_labs_lifecycle.py` — loopback-only bind, pidfile, health, stop, reset,
  foreign PID tidak dibunuh.
- `tests/test_registry_spec.py` + `tests/validate_spec_pack.py` — tidak ada token flag di
  berkas publik, guided honesty, schema tanpa field solusi.
- `npm run test:ui` — UI Playwright termasuk surrunder modal dan gating.
- Hasil aktual: lihat `docs/TEST_REPORT.md`.
