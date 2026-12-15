"""Helper bersama untuk builder artefak challenge."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class BuildContext:
    cid: str
    flag: str
    public: Path
    private: Path
    data_dir: Path
    secret: str
    root: Path
    rng: random.Random = field(init=False)

    def __post_init__(self) -> None:
        self.public.mkdir(parents=True, exist_ok=True)
        self.private.mkdir(parents=True, exist_ok=True)
        self.rng = random.Random(f"lks-2026::{self.cid}")

    @property
    def token(self) -> str:
        """Isi di dalam LKS{...}."""
        assert self.flag.startswith("LKS{") and self.flag.endswith("}")
        return self.flag[4:-1]

    def write_bytes(self, name: str, data: bytes, private: bool = False) -> Path:
        base = self.private if private else self.public
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def write_text(self, name: str, content: str, private: bool = False) -> Path:
        if not content.endswith("\n"):
            content += "\n"
        return self.write_bytes(name, content.encode("utf-8"), private=private)

    def rng_hex(self, length: int) -> str:
        return "".join(self.rng.choice("0123456789abcdef") for _ in range(length))
