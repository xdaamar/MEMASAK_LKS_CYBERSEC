# Brand dan Microcopy UI

## Identitas

- **Nama produk**: BELAJAR MEMASAK LKS Cyber
- **Nama panggilan/brand UI**: **Dapur LKS**
- **Tagline**: *Masak skill cyber, satu hari satu challenge.*
- **Prinsip**: *Belajar sampai paham, bukan sekadar dapat flag.*
- **Logo mark**: huruf `DL` dalam ubin sudut membulat, aksen amber “bara dapur” dan
  hijau daun untuk status selesai.
- **Nada bahasa**: Indonesia, ringkas, suportif, tidak menghakimi, tidak membocorkan
  jawaban. Istilah teknis CTF tetap dalam bahasa Inggris bila lazim.

## Palet warna (design token)

| Token | Nilai | Pemakaian |
| --- | --- | --- |
| `--bg` | `#0f1512` | Latar gelap utama |
| `--surface` | `#17201b` | Kartu/panel |
| `--surface-2` | `#1f2b24` | Panel sekunder/hover |
| `--border` | `#2c3d33` | Garis pemisah |
| `--text` | `#eef4ef` | Teks utama |
| `--muted` | `#a4b5a9` | Teks sekunder |
| `--accent` | `#f2a33a` | Aksi utama/amber bara |
| `--accent-ink` | `#241604` | Teks di atas aksen |
| `--green` | `#57d18a` | Selesai/benar |
| `--red` | `#f27474` | Salah/bahaya |
| `--blue` | `#7db7ff` | Informasi/tautan |
| `--purple` | `#c5a3ff` | Walkthrough/refleksi |

Kontras teks utama terhadap latar > 7:1; status tidak hanya dibedakan warna (selalu ada
ikon/teks). Fokus keyboard memakai outline 2px `--accent`.

## Status challenge

| Status | Label UI | Microcopy |
| --- | --- | --- |
| `not_started` | Belum dimulai | “Siap dimasak” |
| `in_progress` | Sedang berjalan | “Lanjutkan misi” |
| `solved` | Selesai | “Flag terverifikasi” |
| `walkthrough_open` | Walkthrough terbuka | “Belajar lewat walkthrough” |

## Tombol & aksi

- `Mulai lab` / `Hentikan lab` / `Reset lab` (reset membuka dialog konfirmasi yang
  menjelaskan state lab akan dikembalikan ke awal; progress belajar tidak dihapus).
- `Kirim flag`, `Buka hint 1/2/3`, `Aku menyerah — buka walkthrough` (aksi terpisah,
  dialog konfirmasi: “Skor challenge ini tidak akan bertambah setelah solve, tetapi
  status belajar tetap tercatat. Skor yang sudah diperoleh tidak dihapus.”), `Batal`.
- Timer: `Mulai timer`, `Jeda`, `Reset timer` (reset timer tidak menghapus progress).
- Catatan: `Simpan catatan`; Debrief: `Simpan refleksi`, `Tandai untuk diulang`.
- Pesan loading: “Menyiapkan lab…”, “Memverifikasi flag…”, error: “Gagal memuat data.
  Coba lagi.” dengan tombol `Coba lagi`.

## Empty state

- Katalog kosong: “Tidak ada challenge yang cocok dengan filter ini.”
- Review queue kosong: “Belum ada yang perlu diulang. Kerja bagus!”
- Catatan kosong: “Belum ada catatan. Tulis hipotesismu sebelum mencoba payload.”

## Keamanan microcopy

- Banner footer: “Semua target berjalan lokal di 127.0.0.1 dengan data sintetis. Jangan
  gunakan teknik ini di sistem tanpa izin.”
- Guided boot2root: “Simulasi offline + panduan VM opsional — bukan VM Windows/Linux
  nyata yang dijalankan otomatis.”
