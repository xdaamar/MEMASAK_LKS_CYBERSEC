# Debrief — Artefak Windows: PowerShell Terenkode

## Teknik

`-EncodedCommand` menerima string base64 dari UTF-16LE. Ini sering dipakai penyerang untuk
menyembunyikan perintah dari penglihatan kasat mata dan menghindari tanda kutip yang rumit.
Tim defender dapat mendekode dengan mudah bila command line ter-log (4688 dengan audit
process creation, Sysmon Event 1, atau PowerShell 4104).

## Mitigasi

- Audit Process Creation + command line lengkap dan PowerShell logging.
- Deteksi berbasis perilaku: induk proses tidak wajar, flag `-Enc`, `-NoP`, `-W Hidden`,
  diikuti penghapusan log (1102).
- Lindungi log dengan penerusan ke SIEM dan kontrol akses ketat.
