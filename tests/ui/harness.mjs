// Harness bersama untuk uji UI dan capture screenshot Dapur LKS.
// Menjalankan backend FastAPI + frontend hasil build pada data dir sementara,
// sehingga tidak menyentuh data/ milik pengguna.

import { spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(__dirname, '..', '..');
export const CHROMIUM = process.env.LKS_CHROMIUM || '/usr/bin/chromium';

export function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export function freePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.unref();
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      server.close(() => resolve(port));
    });
  });
}

export function assert(condition, message) {
  if (!condition) throw new Error(`ASSERTION GAGAL: ${message}`);
}

export async function waitFor(predicate, { timeout = 15000, interval = 100, label = 'kondisi' } = {}) {
  const deadline = Date.now() + timeout;
  let lastError;
  while (Date.now() < deadline) {
    try {
      const value = await predicate();
      if (value) return value;
    } catch (err) {
      lastError = err;
    }
    await sleep(interval);
  }
  const detail = lastError ? ` (error terakhir: ${lastError.message})` : '';
  throw new Error(`Timeout menunggu ${label} setelah ${timeout}ms${detail}`);
}

export async function startServer({ dataDir, secret = 'ui-harness-secret-belajar-memasak-2026' } = {}) {
  const distIndex = path.join(ROOT, 'frontend', 'dist', 'index.html');
  if (!fs.existsSync(distIndex)) {
    throw new Error('frontend/dist belum ada. Jalankan `npm run build` terlebih dahulu.');
  }
  const dir = dataDir ?? fs.mkdtempSync(path.join(os.tmpdir(), 'lks-ui-'));
  const port = await freePort();
  const logs = [];
  const child = spawn(
    'python3',
    ['-m', 'uvicorn', 'backend.app.main:app', '--host', '127.0.0.1', '--port', String(port)],
    {
      cwd: ROOT,
      env: { ...process.env, LKS_DATA_DIR: dir, LKS_FLAG_SECRET: secret, PYTHONUNBUFFERED: '1' },
      stdio: ['ignore', 'pipe', 'pipe'],
    },
  );
  child.stdout.on('data', (chunk) => logs.push(String(chunk)));
  child.stderr.on('data', (chunk) => logs.push(String(chunk)));
  const base = `http://127.0.0.1:${port}`;
  const started = Date.now();
  try {
    await waitFor(
      async () => {
        if (child.exitCode !== null) {
          throw new Error(`Server keluar dengan kode ${child.exitCode}: ${logs.join('').slice(-1500)}`);
        }
        const res = await fetch(`${base}/api/health`).catch(() => null);
        return res && res.ok;
      },
      { timeout: 120000, interval: 250, label: 'server siap' },
    );
  } catch (err) {
    child.kill('SIGTERM');
    throw err;
  }
  return {
    base,
    port,
    dataDir: dir,
    secret,
    child,
    logs,
    startupMs: Date.now() - started,
    async stop() {
      if (child.exitCode === null) {
        child.kill('SIGTERM');
        await waitFor(() => child.exitCode !== null, { timeout: 10000, label: 'server berhenti' }).catch(() => {
          if (child.exitCode === null) child.kill('SIGKILL');
        });
      }
    },
  };
}

export async function launchBrowser() {
  return chromium.launch({
    executablePath: CHROMIUM,
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  });
}

export function newErrorCollector(page, bag) {
  page.on('console', (msg) => {
    if (msg.type() === 'error') bag.push(`console.error: ${msg.text()}`);
  });
  page.on('pageerror', (err) => bag.push(`pageerror: ${err.message}`));
  page.on('requestfailed', (req) => {
    bag.push(`requestfailed: ${req.method()} ${req.url()} ${req.failure()?.errorText ?? ''}`);
  });
}

export async function apiJson(base, method, pathname, body) {
  const res = await fetch(`${base}${pathname}`, {
    method,
    headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await res.text();
  let data = null;
  try {
    data = JSON.parse(text);
  } catch {
    data = text;
  }
  return { status: res.status, data };
}

export function rmDir(dir) {
  try {
    fs.rmSync(dir, { recursive: true, force: true });
  } catch {
    // abaikan kegagalan pembersihan temp dir
  }
}
