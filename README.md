# BELAJAR_MEMASAK_LKS_CYBER

**Paket spesifikasi dan instruksi implementasi** untuk membangun platform latihan CTF LKS Cyber Security SMK selama 30 hari.

> Ini adalah *handoff pack* untuk OpenCode, bukan aplikasi yang sudah berjalan. Tugas OpenCode adalah membangun produk lengkap berdasarkan spesifikasi ini, menjalankan seluruh pengujian, memperbaiki kegagalan, dan meninggalkan repo yang bisa dijalankan lokal. Walkthrough yang ada saat ini adalah alur pedagogis awal; OpenCode wajib mengikatnya ke endpoint/file/command nyata yang benar-benar dibangun dan menguji tiap langkah sebelum challenge dilabeli playable.

## Prinsip utama

1. **Repo baru, tidak menyentuh KILAS_LAB.** Implementasi harus berada di folder/repo `BELAJAR_MEMASAK_LKS_CYBER`. Jangan mengedit, memindahkan, menghapus, atau mengimpor runtime KILAS_LAB.
2. **30 challenge inti, 30 hari.** Satu hari memiliki sesi 1–3 jam, latihan inti, dan pengayaan opsional.
3. **Mengikuti kisi-kisi resmi LKS 2026.** Cakupan dibagi ke hardening Linux/Windows, offensive CTF, Boot2Root, defensive CTF, crypto, web, binary exploitation, reverse engineering, dan digital forensics.
4. **Clue untuk peserta yang sudah mengenal CTF.** Clue berjenjang dari observasi konseptual ke strategi teknis, tidak langsung menyebut payload, parameter persis, lokasi flag, atau jawaban.
5. **Walkthrough baru terbuka setelah peserta memilih menyerah.** Membuka walkthrough adalah aksi terpisah, tercatat, dan tidak menghapus status belajar atau skor yang sudah diperoleh.
6. **Belajar sampai paham, bukan sekadar mendapat flag.** Setiap challenge wajib memiliki tujuan, bukti keberhasilan, refleksi, mitigasi, dan pengujian.
7. **Aman secara default.** Target rentan hanya berjalan di localhost dan lingkungan terisolasi. Tidak ada target publik, persistence, exfiltration ke internet, atau eksploitasi sistem pihak ketiga.

Mulai dengan `START_HERE_FOR_OPENCODE.md` dan periksa `SPEC_PACKAGE_STATUS.md` untuk memahami status dan batas paket.

## Cara memakai paket ini

1. Buat folder/repo baru bernama `BELAJAR_MEMASAK_LKS_CYBER`.
2. Salin semua isi paket ini ke folder tersebut.
3. Buka folder itu dengan OpenCode.
4. Berikan instruksi pada `OPEN_CODE_EXECUTION_BRIEF.md`.
5. Minta OpenCode membaca seluruh `docs/`, semua folder `challenges/`, dan schema sebelum menulis kode.
6. Izinkan OpenCode membangun aplikasi, challenge target, aset sintetis, test suite, dokumentasi, dan installer/dev runner.
7. Jalankan checklist `docs/08_ACCEPTANCE_TESTS.md` sampai seluruh acceptance criteria lulus.

## Isi paket

- `OPEN_CODE_EXECUTION_BRIEF.md` — prompt utama dan kontrak kerja OpenCode.
- `docs/00_AUDIT_AND_TARGET.md` — audit berdasarkan ringkasan KILAS_LAB yang diberikan.
- `docs/01_LKS_2026_SKILL_MATRIX.md` — pemetaan kisi-kisi resmi ke 30 challenge.
- `docs/02_CURRICULUM_30_DAYS.md` — rencana belajar 30 hari / 1–3 jam per hari.
- `docs/03_PLATFORM_ARCHITECTURE.md` — arsitektur aplikasi dan lab runtime.
- `docs/04_CLUES_WALKTHROUGHS_SCORING.md` — desain hint, surrender, walkthrough, dan scoring.
- `docs/05_UI_UX_SPEC.md` — spesifikasi dashboard, lab page, dan interaksi.
- `docs/06_RESOURCE_LIBRARY.md` — kurasi resource eksternal.
- `docs/07_OPERATIONS_AND_SAFETY.md` — instalasi, isolasi, reset, dan threat model.
- `docs/08_ACCEPTANCE_TESTS.md` — definisi selesai yang bisa diuji.
- `docs/09_RESEARCH_REFERENCES.md` — sumber resmi dan referensi riset.
- `docs/10_IMPLEMENTATION_BACKLOG.md` — urutan milestone implementasi.
- `assets/BRAND_AND_MICROCOPY.md` — nama brand, tagline, dan microcopy UI.
- `challenges/CHALLENGE_CATALOG.md` dan 30 direktori challenge terstruktur.
- `schemas/challenge_manifest.schema.json` — kontrak metadata challenge.

## Rekomendasi stack implementasi

OpenCode boleh memilih versi yang kompatibel, tetapi harus mempertahankan pola modular berikut:

- Backend: Python 3.12+ dan FastAPI atau Flask yang masih didukung.
- Frontend: React + TypeScript + Vite; Tailwind CSS atau CSS modules.
- Database: SQLite untuk single-user lokal; migrasi terstruktur.
- Runtime: Docker Compose untuk web/service labs; artefak file offline untuk crypto/forensics; VM guide untuk Windows/Boot2Root tingkat lanjut.
- Test: pytest untuk backend/lab integration; Playwright untuk alur UI penting.
- API dan kontrak challenge berbasis schema, bukan hard-coded UI.

Pilihan stack final harus ditetapkan di ADR sebelum implementasi besar. Jangan memakai Docker sebagai alasan untuk menjalankan target rentan dengan privilese host.

## Status awal

`SPECIFICATION_READY / IMPLEMENTATION_NOT_STARTED`

Jangan menandai proyek selesai sebelum aplikasi benar-benar dibangun, seluruh challenge bisa dimainkan, test lulus, dan dokumentasi instalasi diverifikasi.
