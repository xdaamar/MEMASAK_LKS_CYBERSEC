"""Builder binary exploitation (19–20) dan reverse engineering (21–22)."""

from __future__ import annotations

import importlib.util
import marshal
import struct
import subprocess
import sys

from .common import BuildContext


def _compile_c(source: str, output, flags: list[str], name: str) -> None:
    src_path = output.parent / f"{name}.c"
    src_path.write_text(source, encoding="utf-8")
    cmd = ["gcc", *flags, "-o", str(output), str(src_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Gagal kompilasi {name}: {result.stderr}")
    try:
        output.chmod(0o755)
    except OSError:
        pass


def build_19(ctx: BuildContext) -> None:
    source = (ctx.root / "labs" / "binaries" / "bof.c").read_text(encoding="utf-8")
    binary = ctx.private / "vuln"
    _compile_c(
        source,
        binary,
        ["-fno-stack-protector", "-no-pie", "-O0", "-Wno-unused-result"],
        "bof",
    )
    ctx.write_bytes("vuln", binary.read_bytes())
    ctx.write_text(
        "README.txt",
        "Binary latihan x86_64 (no PIE, tanpa stack canary).\n"
        "Start lab untuk membuka target TCP lokal, lalu sambungkan klien ke target tersebut.\n"
        "Binary yang sama tersedia di sini untuk dianalisis secara statis.\n",
    )


def build_20(ctx: BuildContext) -> None:
    source = (ctx.root / "labs" / "binaries" / "fmt.c").read_text(encoding="utf-8")
    binary = ctx.private / "fmt"
    _compile_c(
        source,
        binary,
        ["-fno-stack-protector", "-no-pie", "-O0", "-Wno-format-security"],
        "fmt",
    )
    ctx.write_bytes("fmt", binary.read_bytes())
    ctx.write_text(
        "README.txt",
        "Binary latihan x86_64 (no PIE). Start lab untuk membuka target TCP lokal.\n"
        "Flag berada di memori proses (environment diteruskan ke proses oleh target).\n",
    )


def build_21(ctx: BuildContext) -> None:
    template = (ctx.root / "labs" / "binaries" / "license.c.tmpl").read_text(encoding="utf-8")
    enc = ", ".join(f"0x{(ord(ch) ^ 0x5A):02x}" for ch in ctx.flag)
    source = template.replace("__ENC__", enc).replace("__LEN__", str(len(ctx.flag)))
    binary = ctx.private / "license_check"
    _compile_c(source, binary, ["-O0", "-s"], "license")
    ctx.write_bytes("license_check", binary.read_bytes())
    ctx.write_text(
        "README.txt",
        "Binary pemeriksa kode lisensi (di-strip). Jalankan dengan argumen kode lisensi,\n"
        "atau tanpa argumen lalu ketik kodenya saat diminta.\n",
    )


def build_22(ctx: BuildContext) -> None:
    target = [ord(ch) ^ 42 for ch in ctx.flag]
    source = (
        "import sys\n"
        f"_T = {tuple(target)!r}\n"
        "def check(s):\n"
        "    if len(s) != len(_T):\n"
        "        return False\n"
        "    for i, ch in enumerate(s):\n"
        "        if (ord(ch) ^ 42) != _T[i]:\n"
        "            return False\n"
        "    return True\n"
        "def main():\n"
        "    print('Kunci akses: ', end='', flush=True)\n"
        "    s = sys.stdin.readline().strip()\n"
        "    if check(s):\n"
        "        print('Akses diterima.')\n"
        "    else:\n"
        "        print('Akses ditolak.')\n"
        "if __name__ == '__main__':\n"
        "    main()\n"
    )
    code = compile(source, "verifier.py", "exec")
    payload = importlib.util.MAGIC_NUMBER + struct.pack(
        "<III", 0, 0, len(source.encode("utf-8"))
    ) + marshal.dumps(code)
    ctx.write_bytes("verifier.pyc", payload)
    ctx.write_text(
        "README.txt",
        "Bytecode Python untuk memeriksa kunci akses. Jalankan dengan:\n"
        "  python3 verifier.pyc\n"
        "Sumber .py tidak disertakan.\n",
    )
