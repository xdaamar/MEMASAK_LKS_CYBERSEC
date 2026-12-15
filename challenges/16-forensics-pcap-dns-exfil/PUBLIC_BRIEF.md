# Cerita

Seorang analis SOC menerima capture lalu lintas dari satu workstation di laboratorium.
Ada kecurigaan data keluar lewat DNS ke domain yang tidak dikenal. Capture berisi beberapa
query normal dan satu rangkaian query mencurigakan.

# Misi

1. Unduh `capture.pcap` dan buka dengan tshark/Wireshark/scapy.
2. Temukan pola query DNS yang mencurigakan (perhatikan nama domain dan label).
3. Urutkan potongan data sesuai urutannya.
4. Decode data tersebut untuk memperoleh `LKS{...}` dan submit.

# Berkas

- `capture.pcap` — capture sintetis (Ethernet/IP/UDP/DNS)

# Ruang Lingkup Aman

Analisis statis berkas PCAP. Jangan mengirim query ke domain di dalam capture—semua domain
memakai `.invalid` dan bersifat sintetis.
