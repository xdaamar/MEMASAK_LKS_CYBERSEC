# Walkthrough — Password Cracking dengan Wordlist

1. Lihat hash target:

   ```bash
   cat hashes.txt
   # admin_keuangan:sha256:<64 hex>
   ```

2. Cocokkan dengan wordlist:

   ```python
   import hashlib
   target = None
   for line in open("hashes.txt"):
       user, alg, digest = line.strip().split(":")
       if user == "admin_keuangan":
           target = digest
   for candidate in open("wordlist.txt").read().splitlines():
       if hashlib.sha256(candidate.encode()).hexdigest() == target:
           print("PASSWORD:", candidate)
           print("FLAG: LKS{" + candidate + "}")
           break
   ```

3. Submit flag `LKS{...}`.

# Catatan

Semua akun memakai SHA-256 tanpa salt. `admin_keuangan` adalah target; akun lain juga bisa
dipecahkan tetapi tidak diperlukan. Di dunia nyata, hashing cepat tanpa garam membuat
serangan wordlist/rainbow-table sangat efisien.

# Mitigasi

- Gunakan Argon2id/bcrypt/scrypt dengan parameter biaya memadai dan salt unik per user.
- Kebijakan password: passphrase panjang unik atau password manager; blokir password umum.
- MFA untuk akun penting dan monitoring upaya login gagal.
