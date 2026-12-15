"""Builder lab kriptografi offline (11–13). Lab 14 adalah layanan AES-CBC."""

from __future__ import annotations

import json

from .common import BuildContext

# Dua prima 512-bit tetap (deterministik) untuk RSA latihan 1024-bit.
RSA_P = 6703903964971298549787012499102923063739682910296196688861780721860882015036773488400937149083451713845015929093243025426876941405973297318895725737611063
RSA_Q = 6703903964971298549787012499102923063739682910296196688861780721860882015036773488400937149083451713845015929093243025426876941405973383738648934379585671


def _vigenere_encrypt(text: str, key: str) -> str:
    out = []
    idx = 0
    for ch in text:
        if "A" <= ch <= "Z":
            shift = ord(key[idx % len(key)]) - ord("A")
            out.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


def build_11(ctx: BuildContext) -> None:
    plaintext = (
        "LAPORAN RAHASIA HARIAN\n"
        "TIM KEAMANAN MENEMUKAN ANOMALI PADA LOG AKSES.\n"
        f"TOKEN LATIHAN: {ctx.flag}\n"
        "SEGERA LAKUKAN ROTASI KREDENSIAL.\n"
    )
    key = "DAPUR"
    ciphertext = _vigenere_encrypt(plaintext, key)
    ctx.write_text("ciphertext.txt", ciphertext)
    ctx.write_text(
        "sample_header.txt",
        "Baris pertama setiap laporan selalu memakai judul standar (tanpa tanda baca):\n"
        "LAPORAN RAHASIA HARIAN\n",
    )


def build_12(ctx: BuildContext) -> None:
    prefix = b"LAPORAN-INTERNAL-2026: "
    key = b"dapur26!"
    plaintext = prefix + b"Rahasia sekolah: " + ctx.flag.encode("utf-8") + b"\n"
    ciphertext = bytes(b ^ key[i % len(key)] for i, b in enumerate(plaintext))
    ctx.write_bytes("ciphertext.bin", ciphertext)
    ctx.write_bytes("known_prefix.txt", prefix)


def build_13(ctx: BuildContext) -> None:
    n = RSA_P * RSA_Q
    e = 3
    message = int.from_bytes(ctx.flag.encode("utf-8"), "big")
    assert message ** 3 < n
    ciphertext = pow(message, e, n)
    ctx.write_text(
        "public_key.json",
        json.dumps(
            {
                "scheme": "RSA textbook (tanpa padding)",
                "e": e,
                "n": str(n),
                "note": "Pesan lebih pendek dari modulus sehingga m^e < n.",
            },
            indent=2,
        ),
    )
    ctx.write_text("ciphertext.txt", str(ciphertext))
