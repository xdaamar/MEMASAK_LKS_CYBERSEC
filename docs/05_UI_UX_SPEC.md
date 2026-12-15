# 05 — Spesifikasi UI/UX

## 1. Identitas visual

- **Brand UI**: **Dapur LKS** — tagline *“Masak skill cyber, satu hari satu challenge.”*
- **Prinsip**: *“Belajar sampai paham, bukan sekadar dapat flag.”*
- Tema gelap hangat (dapur bara): latar `#0f1512`, permukaan `#17201b`/`#1f2b24`,
  aksen amber `#f2a33a`, hijau `#57d18a` untuk selesai, merah `#f27474` untuk salah,
  biru `#7db7ff` untuk informasi, ungu `#c5a3ff` untuk walkthrough/refleksi.
- Tipografi: font sistem untuk teks, serif display untuk judul, monospace untuk kode.
  Fokus keyboard memakai outline aksen 2px + offset; kontras teks utama > 7:1.
- Status selalu disertai ikon dan teks (tidak mengandalkan warna):
  `Belum dimulai`, `Sedang berjalan`, `Selesai`, `Walkthrough terbuka`.

## 2. Kerangka navigasi

- **Desktop (≥ 981px)**: sidebar kiri 276px dengan logo `DL` “Dapur LKS”, tautan:
  Dashboard (`/`), Katalog (`/katalog`), Rencana 30 Hari (`/rencana`), Peta Skill
  (`/skill`), Antrean Review (`/review`) dengan badge jumlah, Referensi (`/referensi`).
  Footer sidebar menampilkan versi aplikasi.
- **Mobile (≤ 980px)**: top bar dengan tombol menu (aria-label `Buka menu navigasi`),
  drawer dari kiri dengan overlay gelap; tautan navigasi menutup drawer; body terkunci
  scroll saat drawer terbuka; tidak ada overflow horizontal pada lebar 390px.
- Banner keamanan di footer/area konten: “Semua target berjalan lokal di 127.0.0.1
  dengan data sintetis. Jangan gunakan teknik ini di sistem tanpa izin.”

## 3. Halaman

### 3.1 Dashboard (`/`)

- Hero bernomor hari + judul brand, ringkasan progres (selesai x/30, skor total,
  dalam pengerjaan, walkthrough terbuka), CTA ke challenge aktif/berikutnya dan katalog.
- Grid 30 hari (`.daily-grid` dengan 30 `.day-tile`) menampilkan hari, judul singkat,
  status, dan skor; tautan ke `/challenge/:cid`.
- Panel antrean review dan aktivitas terakhir.

### 3.2 Katalog (`/katalog`)

- 30 kartu challenge (`.challenge-card`) dengan hari, domain, tingkat kesulitan,
  runtime, status, skor, dan skill.
- Filter domain, tingkat kesulitan, status; pencarian teks `q` (judul, subjudul,
  skill). Tombol bersihkan filter.
- Empty state: “Tidak ada challenge yang cocok dengan filter ini.”

### 3.3 Challenge (`/challenge/:cid`)

Header: hari, domain, judul, subjudul, badge status, skor (`score-display`), timer
(`timer-display` + kontrol Mulai/Jeda/Reset), tombol navigasi kembali.

Empat tab (`role="tab"`):

1. **Misi & Lab** — brief markdown (dirender `marked` + `DOMPurify`), banner runtime
   (artifact: “Artefak offline”; service: target URL tombol `Mulai lab`; guided: banner
   “Simulasi offline + panduan VM opsional — bukan VM Windows/Linux nyata yang
   dijalankan otomatis”).
   - Tombol `Mulai lab`/`Hentikan lab`/`Reset lab` (dialog konfirmasi reset).
   - `target-url` tampil sebagai tautan ke `http://127.0.0.1:<port>` saat layanan hidup
     (service) atau info host:port (binary).
   - Daftar berkas lab yang bisa diunduh.
   - Form submit flag (`flag-input`, tombol `Kirim flag`), umpan balik `submit-result`.
   - Tombol `Aku menyerah — buka walkthrough` (`surrender-button`) membuka modal
     konfirmasi (`surrender-cancel`, `surrender-confirm`).
2. **Hint & Walkthrough** — progres hint (n/total) dan biaya berikutnya; daftar hint
   yang sudah terbuka; tombol `Buka hint N` untuk hint berikutnya; kotak walkthrough
   terkunci bertuliskan “Walkthrough terkunci di server.” sampai menyerah, lalu
   menampilkan markdown walkthrough (`.walkthrough-panel`, `.walkthrough-md`).
3. **Debrief & Refleksi** — terkunci sampai solve/surrender. Setelah terbuka:
   markdown debrief, daftar mitigasi, form refleksi (`.reflection-form`) dengan
   pertanyaan esai dan checkbox “Tandai perlu diulang”, tombol `Simpan refleksi`,
   status penyimpanan.
4. **Catatan** — textarea bebas, tombol `Simpan catatan`; placeholder “Belum ada
   catatan. Tulis hipotesismu sebelum mencoba payload.”; catatan bertahan setelah reload.

Modal surrender: judul “Buka walkthrough — aku menyerah?”, menjelaskan bahwa skor
challenge tidak akan bertambah setelah solve tetapi status belajar tetap tercatat dan
skor yang sudah diperoleh tidak dihapus. Backdrop menutup viewport penuh; modal
`position: fixed` tidak terpengaruh transform ancestor (animasi `.page` tidak memakai
`fill-mode: both`).

### 3.4 Rencana 30 Hari (`/rencana`)

- Lima blok minggu (`ceil(day/7)`) berisi kartu/baris 30 hari dengan status dan fokus.

### 3.5 Peta Skill (`/skill`)

- Ringkasan per domain (jumlah, selesai, skor) dan daftar skill yang tercakup.

### 3.6 Antrean Review (`/review`)

- Item (`.review-card`) untuk challenge yang perlu diulang/ditinjau dengan alasan
  (`reflection_pending`, `flagged_for_review`, `retry_recommended`), tautan ke
  challenge, dan tombol `Tandai sudah ditinjau`.
- Empty state: “Belum ada yang perlu diulang. Kerja bagus!”

### 3.7 Referensi (`/referensi`)

- 14 resource eksternal opsional dikelompokkan per kategori, masing-masing dengan
  deskripsi dan tautan eksternal (`rel="noreferrer"`), plus catatan bahwa internet
  tidak diperlukan untuk menyelesaikan lab.

### 3.8 Halaman 404

- Pesan ramah dan tautan kembali ke Dashboard/Katalog.

## 4. Interaksi & state

- Semua aksi mengubah state server lalu memuat ulang detail challenge; tidak ada
  perhitungan skor di klien.
- Loading state: “Menyiapkan lab…”, “Memverifikasi flag…”, spinner pada tombol.
- Error memuat data: “Gagal memuat data. Coba lagi.” dengan tombol `Coba lagi`.
- Toast untuk sukses/gagal aksi (submit, hint, surrender, simpan catatan/refleksi, lab).
- Tombol lab di-poll tiap beberapa detik saat status belum final; status `target_url`
  hilang setelah `Hentikan lab`.
- Checkbox “perlu diulang” merefleksikan state tersimpan (`needs_review`) dan dapat
  diubah setelah refleksi pertama tersimpan.
- Semua tombol memiliki label teks/aria; form submit mencegah enter ganda.

## 5. Aksesibilitas

- Role tablist/tab/tabpanel dengan `aria-selected`; panel tab aktif dirender.
- `aria-live` pada hasil submit dan timer.
- Modal memakai `role="dialog"`, `aria-modal="true"`, judul terhubung `aria-labelledby`.
- Fokus terlihat jelas; kontras warna melewati ambang WCAG AA untuk teks.
- Preferensi `prefers-reduced-motion` mematikan animasi.

## 6. Bukti visual

Screenshot aktual 1440×1000 dan mobile 390×844 tersedia di `docs/screenshots/`
(16 gambar, dihasilkan oleh `npm run screenshots` terhadap server sementara berisi data
seed sintetis). Daftar lengkap ada di `docs/screenshots/README.md`.
