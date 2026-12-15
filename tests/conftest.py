"""Fixture bersama test BELAJAR_MEMASAK_LKS_CYBER.

Setiap sesi pytest memakai data dir sementara dengan secret flag tetap, membangun
30 lab sekali, lalu memberi TestClient dengan database bersih per test.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TEST_SECRET = "pytest-secret-belajar-memasak-lks-cyber-2026"


@pytest.fixture(scope="session")
def data_dir(tmp_path_factory):
    data = tmp_path_factory.mktemp("lks_data")
    os.environ["LKS_DATA_DIR"] = str(data)
    os.environ["LKS_FLAG_SECRET"] = TEST_SECRET

    from fastapi.testclient import TestClient

    from backend.app.main import create_app

    with TestClient(create_app()) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200, resp.text
    db_path = data / "app.db"
    for suffix in ("", "-wal", "-shm"):
        Path(str(db_path) + suffix).unlink(missing_ok=True)
    yield data

    from backend.app import labs

    labs.manager.stop_all()
    os.environ.pop("LKS_DATA_DIR", None)
    os.environ.pop("LKS_FLAG_SECRET", None)


@pytest.fixture()
def client(data_dir):
    from fastapi.testclient import TestClient

    from backend.app import labs
    from backend.app.main import create_app

    db_path = data_dir / "app.db"
    for suffix in ("", "-wal", "-shm"):
        Path(str(db_path) + suffix).unlink(missing_ok=True)
    # Isolasi penuh antar test: workspace lab dari test sebelumnya ikut dibersihkan
    # (pidfile child sudah dihentikan oleh stop_all saat TestClient sebelumnya keluar).
    workspaces = data_dir / "workspaces"
    if workspaces.exists():
        shutil.rmtree(workspaces)
    with TestClient(create_app()) as test_client:
        yield test_client
    labs.manager.stop_all()


@pytest.fixture(scope="session")
def flag_secret():
    return TEST_SECRET


@pytest.fixture()
def expected_flag(flag_secret):
    from backend.app import flags

    def _flag(cid: str) -> str:
        return flags.derive_flag(cid, flag_secret)

    return _flag


@pytest.fixture()
def workspace_dir(data_dir):
    def _ws(cid: str) -> Path:
        return data_dir / "workspaces" / cid / "public"

    return _ws
