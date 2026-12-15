# Walkthrough — Carving Arsip dari Citra Disk

1. Periksa gambaran besar:

   ```bash
   file disk.img
   binwalk disk.img            # jika tersedia
   python3 -c 'd=open("disk.img","rb").read(); print(d.count(b"PK\x03\x04"), len(d))'
   ```

2. Carve semua kandidat ZIP:

   ```python
   import io, struct, zipfile
   data = open("disk.img", "rb").read()
   pos = 0
   while True:
       start = data.find(b"PK\x03\x04", pos)
       if start < 0:
           break
       pos = start + 4
       eocd = data.find(b"PK\x05\x06", start)
       if eocd < 0:
           continue
       cd_size, cd_offset = struct.unpack("<II", data[eocd + 12 : eocd + 20])
       comment_len = struct.unpack("<H", data[eocd + 20 : eocd + 22])[0]
       if eocd - cd_size - cd_offset != start:
           continue  # local header di dalam arsip lain, bukan awal arsip
       end = eocd + 22 + comment_len
       try:
           zf = zipfile.ZipFile(io.BytesIO(data[start:end]))
       except Exception:
           continue
       names = zf.namelist()
       print(hex(start), names)
       for name in names:
           if name.endswith("flag.txt"):
               print("FLAG:", zf.read(name).decode().strip())
   ```

   Kandidat yang muncul di dalam arsip asli (local header entri kedua) akan gagal dibuka
   dan cukup dilewati.

   Offset pertama adalah arsip decoy (hanya `README.txt`). Offset kedua berisi
   `arsip/flag.txt` dengan flag `LKS{...}`.

3. Submit flag.

# Mitigasi

- Data yang dihapus secara logis masih ada di media sampai ditimpa atau dienkripsi.
- Gunakan full-disk encryption dan penghancuran aman sebelum disposal.
- Jangan menyimpan arsip rahasia di direktori sementara yang dibagikan.
