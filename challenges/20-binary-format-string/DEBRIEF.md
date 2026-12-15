# Debrief — Format String Vulnerability

## Dampak

Format string bukan hanya membaca memori (`%s`, `%p`), tetapi juga bisa menulis (`%n`) dan
mengubah alur eksekusi. Di sini kita memanfaatkan argumen variadic yang diambil dari stack:
dengan menaruh alamat target di buffer, specifier `%7$s` membaca string pada alamat itu.

## Mitigasi

- Format literal selalu.
- Compiler warning + FORTIFY_SOURCE + PIE/ASLR.
- Least privilege: flag tidak boleh berada di memori proses yang terekspos.
- Code review dan SAST untuk pola `printf(user_input)`.
