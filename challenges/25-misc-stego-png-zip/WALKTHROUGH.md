# Walkthrough — Steganografi PNG

1. Periksa letak IEND dan signature ZIP:

   ```python
   data = open("poster.png", "rb").read()
   iend = data.find(b"IEND")
   start = data.find(b"PK\x03\x04", iend)
   print("IEND:", iend, "ZIP:", start, "size:", len(data))
   open("extracted.zip", "wb").write(data[start:])
   ```

2. Ekstrak:

   ```bash
   unzip -l extracted.zip
   unzip -p extracted.zip secret/flag.txt
   ```

   Atau dengan Python:

   ```python
   import zipfile
   zf = zipfile.ZipFile("extracted.zip")
   print(zf.read("secret/flag.txt").decode().strip())
   ```

3. Hasilnya adalah `LKS{...}`. Submit flag.

# Mitigasi

- Normalisasi/re-encode gambar yang diterima dari pihak tidak tepercaya sebelum dipublikasikan.
- Validasi tipe file berdasarkan magic bytes dan struktur, bukan ekstensi.
- Gunakan DLP dan pemindaian upload untuk mencegah penyelundupan arsip.
