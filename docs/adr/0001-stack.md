# ADR-0001: Stack Aplikasi

- Status: Accepted
- Tanggal: 2026-12-15

## Konteks

Platform latihan CTF lokal single-user harus mudah dijalankan di workstation tanpa
infrastruktur tambahan, tetapi tetap modular dan dapat diuji otomatis.

## Keputusan

- **Backend**: Python 3.12+ (diuji pada 3.13), FastAPI, Uvicorn, Pydantic v2.
- **Database**: SQLite dengan migrasi SQL terstruktur (`backend/app/migrations/`).
- **Frontend**: React 18 + TypeScript + Vite, routing hash-free dengan React Router,
  CSS kustom terstruktur memakai design token (setara CSS modules secara modularitas,
  tanpa framework CSS berat).
- **Validasi**: PyYAML + jsonschema (Draft 2020-12) untuk manifest challenge.
- **Test**: pytest + httpx/FastAPI TestClient + requests untuk backend dan solve path;
  Playwright (Node) untuk alur UI dan screenshot.
- **Tanpa Docker**: layanan rentan berjalan sebagai child process Python yang hanya bind
  `127.0.0.1` dengan port dinamis; challenge offline berupa artefak sintetis; Boot2Root
  berupa simulator offline yang jujur + panduan VM opsional.

## Konsekuensi

- Ringan dan portable di lingkungan tanpa Docker/Node global (Node dipasang lokal atau
  tersedia via package manager).
- Isolasi container tidak tersedia; isolasi dicapai lewat loopback-only, child process
  terkelola (process group sendiri), working directory terbatas, env minimal, tanpa
  egress internet dari layanan lab, dan tidak ada mount host sensitif.
- Frontend statis hasil build (`frontend/dist`) dilayani FastAPI; tidak ada flag,
  walkthrough, atau hint terkunci di bundle frontend.
