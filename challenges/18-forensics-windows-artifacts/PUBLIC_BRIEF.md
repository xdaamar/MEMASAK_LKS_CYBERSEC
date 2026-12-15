# Cerita

Sebuah workstation keuangan sekolah dilaporkan mencurigakan. Tim IR mengekspor sebagian
event keamanan dan riwayat PowerShell. Salah satu proses tampak menjalankan PowerShell dengan
argumen terenkode. Kamu perlu memahami apa yang sebenarnya dijalankan.

# Misi

1. Baca `security_events.json` dan `powershell_history.txt`.
2. Temukan event 4688 yang mencurigakan dan ambil argumen `-Enc`.
3. Dekode argumen tersebut untuk melihat skrip aslinya.
4. Ambil `LKS{...}` dari skrip hasil dekode dan submit.

# Berkas

- `security_events.json` — export event keamanan sintetis (4624, 4625, 4688, 4104, 1102)
- `powershell_history.txt` — riwayat interaktif (bisa menyesatkan)

# Ruang Lingkup Aman

Analisis statis. Jangan menjalankan skrip PowerShell dari log.
