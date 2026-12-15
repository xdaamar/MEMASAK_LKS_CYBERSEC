# ADR-0002: Runtime Lab dan Isolasi

- Status: Accepted
- Tanggal: 2026-12-15

## Konteks

Tidak tersedia Docker di lingkungan target. Mandat keamanan tetap berlaku: target rentan
hanya boleh bind `127.0.0.1`, tanpa akses internet, tanpa privilese host, tanpa mount
direktori sensitif, dan stop/reset harus aman (tanpa `fuser -k`/kill berdasarkan port).

## Keputusan

Empat jenis runtime, ditentukan di manifest (`runtime.type`):

1. **`artifact`** — file sintetis yang dibangun deterministik ke `data/build/<id>/public`,
   lalu disalin ke workspace saat start. Tidak ada daemon. Contoh: crypto, forensics,
   hardening audit, RE, defensive.
2. **`service`** — layanan rentan Python (Flask) berbasis modul di `services/<name>/`.
   Lab manager memilih port bebas di `127.0.0.1`, menjalankan child process dengan
   `start_new_session=True`, env minimal, cwd workspace lab, lalu health check HTTP
   `GET /healthz`. State layanan di `workspaces/<id>/private` (tidak pernah diekspos
   oleh endpoint download file).
3. **`binary`** — binary ELF x86_64 dikompilasi dari sumber di `labs/binaries/` dan
   dijalankan di balik wrapper TCP generik `services/tcp_binary/server.py` yang bind
   `127.0.0.1`; flag hanya diberikan via env `LAB_FLAG` ke child. Peserta mengunduh
   binary untuk dianalisis lalu mengeksploitasi target TCP.
4. **`guided`** — simulator offline deterministik (`boot2root_sim.py`) yang diberi label
   jelas sebagai simulasi, ditambah `VM_GUIDE.md` sebagai pengayaan opsional. Flag
   platform diperoleh dari jalur simulator/offline; panduan VM tidak menyamar sebagai
   VM nyata dan tidak diklaim terverifikasi di lingkungan otomatis.

## Manajemen proses

- PID/PGID dan start-time `/proc/<pid>/stat` dicatat di `workspaces/<id>/private/lab.pid`.
- Stop memverifikasi cmdline proses adalah modul layanan lab kita **dan** start-time
  cocok sebelum `SIGTERM` ke process group; setelah timeout baru `SIGKILL` ke PGID yang
  sama. Tidak pernah mematikan proses berdasarkan port.
- Reset wajib `{ "confirm": true }`; stop service, hapus workspace challenge tersebut,
  salin ulang dari build, lalu start ulang sesuai jenis.
- Semua layanan memakai host `127.0.0.1` dan port dinamis; tidak ada bind `0.0.0.0`.
- Layanan lab tidak melakukan request jaringan keluar; SSRF lab membatasi skema http dan
  host loopback serta menolak host lain secara eksplisit.

## Konsekuensi

- Tidak ada isolasi kernel-level (container/VM) untuk layanan latihan; model ancaman
  diakui sebagai single-user lokal. Detail di `SECURITY_NOTES.md`.
- Tidak ada dependency Docker; seluruh lab playable/testable di lingkungan ini.
