# Walkthrough — DNS Exfiltration

1. Inspeksi cepat dengan tshark (opsional):

   ```bash
   tshark -r capture.pcap -Y "dns.flags.response == 0" -T fields -e dns.qry.name | sort | uniq -c
   ```

2. Ekstrak dan rekonstruksi dengan scapy:

   ```python
   import base64, re
   from scapy.all import DNSQR, rdpcap
   parts = {}
   for pkt in rdpcap("capture.pcap"):
       if DNSQR in pkt:
           qname = pkt[DNSQR].qname.decode().rstrip(".")
           m = re.match(r"p(\d+)\.([a-z2-7]+)\.exfil\.lab\.invalid$", qname)
           if m:
               parts[int(m.group(1))] = m.group(2).upper()
   chunks = [parts[k] for k in sorted(parts)]
   b32 = "".join(chunks)
   b32 += "=" * (-len(b32) % 8)
   print(base64.b32decode(b32).decode())
   ```

   Hasilnya adalah `LKS{...}`. Submit flag.

# Cara membaca PCAP tanpa scapy

`tshark -r capture.pcap -Y "dns.qry.name contains exfil.lab.invalid" -T fields -e frame.time_epoch -e dns.qry.name`
lalu ekstrak label kedua dan urutkan berdasarkan label `pNN`.

# Mitigasi

- Log dan analisis query DNS di resolver internal; blokir DNS keluar langsung dari endpoint.
- Deteksi label panjang/entropi tinggi dan volume query besar ke domain tunggal.
- Gunakan allowlist domain atau kategori untuk egress.
