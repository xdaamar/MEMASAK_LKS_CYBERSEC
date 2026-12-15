# Walkthrough — Postur Active Directory

1. Baseline:
   - C01 akun ber-SPN wajib password >= 14 dan tidak never-expires
   - C02 DCSync hanya Domain Admins/DC
   - C03 tidak boleh `dont_req_preauth=true`
   - C04 tidak boleh `password_not_required=true`
   - C05 Domain Admins <= 2 akun
   - C06 SMB signing Required
   - C07 Guest nonaktif
   - C08 umur password krbtgt < 180 hari

2. Temuan:

   - `svc_backup`: punya SPN `backup/srv01.lab.invalid`, `password_length: 8`, `password_never_expires: true` → **C01 non-compliant** (Kerberoastable).
   - `legacy_app`: `dont_req_preauth: true` → **C03 non-compliant** (AS-REP roastable).
   - `svc_print`: `password_not_required: true` → **C04 non-compliant**.
   - `acls_export.json`: `Helpdesk_Tier2` memiliki `Replicating Directory Changes` dan `All` → **C02 non-compliant** (DCSync).
   - `Domain Admins` berisi 2 akun → C05 compliant; `Guest` enabled false → C07 compliant;
     GPO: SMB signing Required → C06 compliant; krbtgt umur 45 hari → C08 compliant.

3. Flag: `cat token_C01.txt token_C02.txt token_C03.txt token_C04.txt` lalu bungkus `LKS{...}`.

# Mitigasi

- Ganti password akun layanan dengan 25+ karakter acak (gMSA lebih baik) dan rotasi.
- Hapus ACE replikasi dari `Helpdesk_Tier2`; audit `DS-Replication-Get-Changes-All`.
- Set `DONT_REQ_PREAUTH` dan `PASSWD_NOTREQD` ke false bila tidak ada kebutuhan kuat.
