# Debrief — DNS Exfiltration pada PCAP

## Mekanisme

DNS adalah protokol yang hampir selalu diizinkan keluar. Penyerang dapat menyandikan data
ke dalam subdomain (base32/base64/hex) dan mengirimkannya bertahap lewat query. Di sini
setiap chunk berada di label kedua, dengan label pertama berisi nomor urut.

## Cara analisis

- Identifikasi domain tujuan yang tidak lazim dan pola label.
- Ekstrak, urutkan, decode, dan verifikasi format flag.
- Bedakan dengan noise/decoy (domain normal atau status gagal).

## Mitigasi

- Resolver internal wajib; blokir UDP/53 langsung ke internet.
- Logging DNS lengkap + analitik entropi/volume.
- Segmentasi jaringan dan egress allowlist.
