# Debrief — Baseline Layanan & Registry Windows

## Kenapa kontrol ini dipilih

SMBv1 rentan terhadap worm lintas segmen (contoh historis: EternalBlue/WannaCry).
RemoteRegistry membuka permukaan enumerasi jarak jauh. UAC yang dimatikan membuat
perubahan sistem tidak terkontrol, sedangkan Guest aktif adalah pintu masuk tanpa kredensial
yang sering terlewat. NLA mencegah sesi RDP dibuat sebelum autentikasi.

## Catatan audit offline

Export sintetis mengajarkan membaca bukti, bukan mengandalkan GUI. Di lingkungan nyata,
verifikasi juga dengan `Get-Service`, `Get-SmbServerConfiguration`, `Get-NetFirewallProfile`,
dan `Get-LocalUser`.
