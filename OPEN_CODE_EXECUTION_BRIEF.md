# OPEN_CODE EXECUTION BRIEF
## Bangun platform `BELAJAR_MEMASAK_LKS_CYBER` sampai tuntas

Kamu adalah software architect, security engineer, CTF author, instructional designer, dan QA engineer yang bekerja pada repo baru `BELAJAR_MEMASAK_LKS_CYBER`.

### 0. Mandat dan batas mutlak

- Bangun aplikasi yang benar-benar berjalan; dokumen spesifikasi ini bukan hasil akhir.
- **Jangan mengubah KILAS_LAB.** Jangan membaca/menulis path KILAS_LAB kecuali untuk memahami nama/konsep yang sudah didokumentasikan dalam paket ini. Semua keluaran harus berada dalam repo baru.
- Jangan mengarang klaim bahwa fitur sudah selesai. Jalankan kode dan test; laporkan apa yang benar-benar lulus.
- Jangan menghapus data pengguna secara diam-diam. Semua reset harus eksplisit dan mempunyai konfirmasi.
- Semua target rentan harus bind `127.0.0.1` atau jaringan Docker internal. Dilarang bind ke `0.0.0.0` secara default.
- Jangan membuat challenge yang membutuhkan akses ke layanan internet atau menyerang target nyata. Semua data, domain, user, kredensial, dan artefak harus sintetis.
- Jangan menyalin flag atau walkthrough ke UI publik sebelum kondisi unlock dipenuhi.
- Jangan menyimpan secret/flag produksi di metadata yang dikirim ke frontend.

### 1. Wajib baca sebelum coding

Baca keseluruhan:
- `README.md`
- `docs/00_AUDIT_AND_TARGET.md`
- `docs/01_LKS_2026_SKILL_MATRIX.md`
- `docs/02_CURRICULUM_30_DAYS.md`
- `docs/03_PLATFORM_ARCHITECTURE.md`
- `docs/04_CLUES_WALKTHROUGHS_SCORING.md`
- `docs/05_UI_UX_SPEC.md`
- `docs/06_RESOURCE_LIBRARY.md`
- `docs/07_OPERATIONS_AND_SAFETY.md`
- `docs/08_ACCEPTANCE_TESTS.md`
- `docs/09_RESEARCH_REFERENCES.md`
- `challenges/CHALLENGE_CATALOG.md`
- Seluruh `manifest.yaml`, `PUBLIC_BRIEF.md`, `HINTS.yaml`, `WALKTHROUGH.md`, dan `DEBRIEF.md` pada 30 folder challenge.
- `schemas/challenge_manifest.schema.json`

### 2. Prinsip produk

Produk ini adalah **CTF learning environment**, bukan sekadar dashboard daftar URL.

Setiap challenge harus punya:
- skenario fiktif dan tujuan yang jelas;
- aset/target lokal yang benar-benar bisa dianalisis atau dieksploitasi;
- level kesulitan dan estimasi waktu realistis;
- daftar skill dan prasyarat;
- minimal 3 hint bertahap yang tidak spoiler;
- walkthrough terperinci yang terkunci sampai user menekan `Aku menyerah — buka walkthrough`;
- flag unik yang diverifikasi backend;
- tes integrasi untuk path solve yang sah;
- post-lab debrief dan pertanyaan refleksi;
- satu atau lebih remediation/defensive takeaways.

### 3. Urutan implementasi wajib

Kerjakan bertahap, tetapi jangan berhenti hanya pada desain.

**Phase A — discovery dan ADR**
1. Inspeksi repo baru dan environment.
2. Buat `docs/IMPLEMENTATION_PLAN.md` dan ADR untuk stack, runtime, data model, dan isolasi.
3. Catat dependensi sistem (Docker, Python, Node, VM opsional).
4. Pastikan nama folder repo benar.

**Phase B — foundation**
1. Buat backend dan frontend modular.
2. Implementasikan database schema + migrations.
3. Implementasikan challenge registry yang membaca metadata tervalidasi dari YAML.
4. Implementasikan flag verifier: salted HMAC/SHA-256 atau skema setara yang menggunakan constant-time comparison. Secret key di server-side env/config, bukan di frontend.
5. Implementasikan attempt log yang tidak menyimpan plaintext flag.
6. Implementasikan status challenge, clue unlock, walkthrough unlock, notes, timer, progress, dan resume session.
7. Sediakan CLI/dev runner dan satu perintah untuk menjalankan stack.

**Phase C — runtime dan challenge**
1. Bangun runtime isolasi yang sesuai tipe:
   - web/network service: container non-root, filesystem terbatas, network internal;
   - crypto/forensics: artefak sintetis lokal, tidak perlu daemon;
   - binary/RE: binary per-platform atau source + build recipe; jangan mengasumsikan semua OS punya arsitektur sama;
   - Windows/AD hardening dan Boot2Root: gunakan VM/Proxmox/VirtualBox guide atau simulasi offline, jangan menyamarkan simulasi sebagai Windows/AD nyata.
2. Build 30 challenge mengikuti manifest.
3. Buat seed data/artefak reproducible.
4. Pastikan setiap flag benar-benar dapat diperoleh dengan metode sesuai materi.
5. Buat test integration per challenge. Jangan menulis test yang hanya memanggil fungsi internal untuk memalsukan solve; uji jalur peserta melalui target atau artefaknya.
6. Semua container lab harus bisa start/stop/reset dengan bersih dan memiliki health check.

**Phase D — UI/UX**
Implementasikan seluruh spesifikasi `docs/05_UI_UX_SPEC.md`.
Utamakan desain responsif, keyboard accessibility, status yang jelas, loading/error state, dan visual hierarchy.
Jangan menambahkan tombol dekoratif yang tidak bekerja.

**Phase E — learning workflow**
Implementasikan hint progression, surrender flow, walkthrough lock, post-lab debrief, daily plan, skill map, dan review queue.
Sistem tidak boleh otomatis membuka walkthrough hanya karena user gagal beberapa kali.

**Phase F — QA dan hardening**
1. Jalankan semua unit, integration, schema, security, dan UI tests.
2. Jalankan static analysis, dependency audit bila tool tersedia, dan secret scan.
3. Lakukan negative tests untuk akses langsung ke walkthrough, flag leaks, binding host port, traversal escape, container privilege, serta cross-challenge data leakage.
4. Perbaiki seluruh bug blocking/high.
5. Jalankan setup dari clean state sesuai README.

### 4. Kriteria kualitas challenge

Jangan menghasilkan 30 halaman placeholder. Setiap lab harus mempunyai bahan yang cukup untuk diselesaikan:
- data, file, endpoint, PCAP, log, atau binary yang nyata;
- state awal dan state berhasil yang deterministik;
- objective yang dapat diverifikasi;
- hint dan walkthrough konsisten dengan implementasi;
- reset yang mengembalikan state awal;
- tests yang membuktikan solve path dan batas keamanan.

Jika suatu challenge tidak bisa dibangun secara aman/portable dalam satu environment, implementasikan sebagai **offline artifact lab** atau **guided VM lab** dan jelaskan persyaratan platformnya secara jujur.

### 5. Aturan clue dan surrender

Lihat `docs/04_CLUES_WALKTHROUGHS_SCORING.md`.
- Hint 1: arahkan perhatian ke bukti/konsep.
- Hint 2: bantu membentuk hipotesis atau menyebut keluarga teknik/tool.
- Hint 3: persempit ke area pemeriksaan / relasi input-output yang relevan.
- Jangan menaruh payload final, command lengkap yang mengandung solusi, flag, atau lokasi eksak secret di hint.
- Walkthrough harus benar-benar step by step, termasuk alasan tiap langkah, perintah contoh, cara membaca output, cara memvalidasi, dan mitigasi.
- Walkthrough dibuka dengan aksi eksplisit user dan dicatat sebagai `walkthrough_unlocked_at`.
- Tidak ada hidden keyboard shortcut, automatic unlock, atau endpoint tanpa otorisasi.

### 6. Pengamanan yang tidak boleh ditawar

- Dashboard default hanya localhost.
- Jangan mount `/`, home directory, Docker socket, SSH agent, atau credential store host ke container.
- Container `read_only` jika memungkinkan, `cap_drop: ALL`, `no-new-privileges`, resource limits, non-root, network egress disabled.
- Jangan jalankan `privileged: true`.
- Jangan gunakan `fuser -k`/kill process berdasarkan port yang mungkin milik aplikasi lain. Hentikan hanya PID/process group yang dibuat oleh manager dan diverifikasi sebagai child process aplikasi.
- Bind mount harus berada di direktori workspace lab tertentu.
- Jangan gunakan password reuse/credential dari host.
- Gunakan domain `.test`, `.invalid`, atau nama fiktif; tidak ada DNS/network request nyata dari lab.
- Binary payload hanya berjalan dalam sandbox lokal, tanpa koneksi keluar.
- Tantangan malware analysis harus menggunakan sampel inert/synthetic, bukan malware aktif. Sample executable harus berupa harmless simulator atau inert blob.

### 7. Output akhir yang wajib

Saat selesai, sediakan:
- aplikasi berjalan dengan instruksi setup;
- `README.md` yang sudah sesuai hasil implementasi;
- `docs/IMPLEMENTATION_STATUS.md` berisi fitur, command test, output, dan batasan;
- 30 challenge yang bisa dimainkan, atau matriks transparan yang menandai guided/offline/VM-dependent;
- test report;
- `SECURITY_NOTES.md`;
- data/sample seed reproducible;
- screenshot UI utama dan halaman challenge;
- tidak ada placeholder penting atau TODO yang belum dijelaskan.

### 8. Definisi selesai

Kamu baru boleh menyatakan selesai jika:
- fresh setup berhasil;
- dashboard terbuka;
- seluruh challenge terdaftar;
- semua lab bisa start/stop/reset;
- semua jalur solve teruji;
- hint/walkthrough gating teruji;
- tidak ada flag yang bocor pada API public;
- semua tests lulus atau setiap failure terdokumentasi dan diberi label;
- tidak ada perubahan pada KILAS_LAB.

Mulai dengan inspeksi dan implementation plan, lalu lanjutkan membangun. Jangan hanya mengembalikan rencana.
