# Walkthrough — Baseline Layanan & Registry Windows

1. `baseline.md` menetapkan:
   C01 RemoteRegistry Stopped/Disabled, C02 WinDefend Running, C03 SMB1=0,
   C04 EnableLUA=1, C05 Guest nonaktif, C06 firewall aktif semua profil,
   C07 Administrator nonaktif, C08 RDP NLA=1.

2. Evaluasi bukti:

   - `services_export.json`: `RemoteRegistry` state **Running**, start_type Automatic → **C01 non-compliant**.
     `WinDefend` Running → C02 compliant.
   - `registry_export.reg`: `"SMB1"=dword:00000001` → **C03 non-compliant**;
     `"EnableLUA"=dword:00000000` → **C04 non-compliant**;
     `"UserAuthentication"=dword:00000001` → C08 compliant.
   - `accounts_export.txt`: `Administrator,false` → C07 compliant; `Guest,true` → **C05 non-compliant**.
   - `firewall_export.json`: ketiga profil `enabled: true` → C06 compliant.

3. Gabungkan:

   ```bash
   cat token_C01.txt token_C03.txt token_C04.txt token_C05.txt
   ```

   Bungkus dengan `LKS{...}` lalu submit.

# Mitigasi

- `Set-Service RemoteRegistry -StartupType Disabled` (jika tidak diperlukan).
- Nonaktifkan SMBv1 melalui `Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol`.
- Aktifkan UAC (`EnableLUA=1`), nonaktifkan akun Guest (`net user Guest /active:no`).
- Wajibkan NLA pada RDP dan firewall untuk semua profil.
