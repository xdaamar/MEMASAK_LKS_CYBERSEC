# Debrief — Boot2Root Linux 2: Sudo Pager

## Catatan kejujuran lab

Simulator memodelkan aturan sudo dan pembacaan file root tanpa benar-benar menjalankan sudo
atau mengubah izin host. Fokus latihan adalah enumerasi dan memahami bahaya sudo pada
program serbaguna.

## Mitigasi

- Least privilege untuk sudo: izin spesifik per berkas/argumen dan bukan pager/editor.
- Untuk kebutuhan membaca log, gunakan grup pembaca log atau pengiriman ke SIEM.
- Log penggunaan sudo dan tinjau aturan secara berkala.
