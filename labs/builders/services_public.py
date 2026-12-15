"""Builder file publik untuk challenge berbasis layanan (05–10, 14, 26)."""

from __future__ import annotations

import importlib.util

from .common import BuildContext


def build_05(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Portal Tiket Magang (layanan lab lokal).\n"
        "Akun demo: peserta / peserta123\n"
        "Endpoint: POST /api/login, GET /api/me, GET /api/profile/<id>\n",
    )


def build_06(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Sistem login internal (layanan lab lokal).\n"
        "POST /api/login menerima JSON atau form: username, password.\n"
        "Akun demo: peserta / peserta123\n",
    )


def build_07(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Layanan preview invoice (lab lokal).\n"
        'POST /api/preview JSON: {"template": "Halo {{ nama }}"}\n'
        "Konteks template: nama, layanan, tahun.\n",
    )


def build_08(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Gateway dokumen internal.\n"
        "Ambil dokumen: GET /api/files?name=welcome.txt\n",
    )
    ctx.write_text(
        "welcome.txt",
        "Selamat datang di gateway dokumen sekolah.\n"
        "Dokumen internal hanya dapat diakses pengguna berwenang.\n",
    )
    ctx.write_text(
        "panduan.txt",
        "Daftar dokumen publik: welcome.txt, panduan.txt.\n",
    )


def build_09(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Buku tamu sekolah (layanan lab lokal).\n"
        "POST /api/guestbook JSON: {author, content}\n"
        "GET /api/guestbook\n"
        "POST /api/report -> admin bot meninjau /admin\n",
    )


def build_10(ctx: BuildContext) -> None:
    spec = importlib.util.spec_from_file_location(
        "lks_jwt_wordlist", ctx.root / "services" / "web_jwt" / "wordlist.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    ctx.write_text("wordlist.txt", "\n".join(module.WORDLIST))
    ctx.write_text(
        "README.txt",
        "Portal Siswa dengan JWT HS256.\n"
        'POST /api/login JSON: {"username": "siswa", "password": "siswa123"}\n'
        "Kirim token sebagai Authorization: Bearer <token> ke /api/me dan /api/admin.\n"
        "wordlist.txt berisi kandidat secret lemah yang pernah dipakai tim.\n",
    )


def build_14(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Layanan Token Sesi AES-128-CBC (tanpa MAC/integritas).\n"
        "GET /api/token -> {iv, ciphertext} dalam hex.\n"
        "GET /api/flag?iv=<hex>&ciphertext=<hex> mengembalikan flag bila peran admin.\n"
        "Format plaintext token: blok 1 = 'role=guest;;;;;;' (16 byte), blok 2 = 'scope=read_only!'.\n",
    )


def build_26(ctx: BuildContext) -> None:
    ctx.write_text(
        "README.txt",
        "Layanan URL Preview (lab lokal, egress internet dinonaktifkan).\n"
        'POST /api/fetch JSON: {"url": "http://127.0.0.1:<port>/..."}\n'
        "Hanya host loopback yang diizinkan.\n",
    )
