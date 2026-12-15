// Ambil screenshot UI Dapur LKS untuk dokumentasi ke docs/screenshots/.
// Memakai server + data dir sementara yang di-seed lewat API (tanpa menyentuh data pengguna).
// Jalankan setelah `npm run build`.

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {
  ROOT,
  apiJson,
  assert,
  launchBrowser,
  newErrorCollector,
  sleep,
  startServer,
  waitFor,
} from './harness.mjs';

const OUT_DIR = path.join(ROOT, 'docs', 'screenshots');
const SHOTS = [];
let server;
let browser;
const uiErrors = [];

function deriveFlag(cid, secret) {
  const token = crypto.createHmac('sha256', secret).update(`flag:${cid}`).digest('hex').slice(0, 24);
  return `LKS{${token}}`;
}

async function post(pathname, body, expect = 200) {
  const res = await apiJson(server.base, 'POST', pathname, body);
  assert(res.status === expect, `POST ${pathname} -> ${res.status}: ${JSON.stringify(res.data).slice(0, 300)}`);
  return res.data;
}

async function get(pathname) {
  const res = await apiJson(server.base, 'GET', pathname);
  assert(res.status === 200, `GET ${pathname} -> ${res.status}`);
  return res.data;
}

async function seedProgress() {
  // 05: selesai tanpa hint + refleksi lengkap
  await post('/api/challenges/05-web-idor-invoice/submit', { flag: deriveFlag('05-web-idor-invoice', server.secret) });
  await post('/api/challenges/05-web-idor-invoice/reflection', {
    answers: [
      'Endpoint profil hanya memeriksa login, tidak memeriksa kepemilikan objek berdasarkan id.',
      'Terapkan otorisasi per objek di server dan gunakan ID acak/non-enumerabel.',
    ],
    needs_review: false,
  });

  // 06: selesai tanpa hint + refleksi
  await post('/api/challenges/06-web-sqli-login/submit', { flag: deriveFlag('06-web-sqli-login', server.secret) });
  await post('/api/challenges/06-web-sqli-login/reflection', {
    answers: [
      'Query disusun dengan konkatenasi string sehingga komentar SQL memotong pemeriksaan password.',
      'Gunakan prepared statement/parameter binding dan batasi hak akses akun database aplikasi.',
    ],
    needs_review: false,
  });

  // 07: hint 1 dibuka (20 poin), selesai (180), ditandai perlu diulang
  await post('/api/challenges/07-web-ssti-preview/hints/1/unlock');
  await post('/api/challenges/07-web-ssti-preview/submit', { flag: deriveFlag('07-web-ssti-preview', server.secret) });
  await post('/api/challenges/07-web-ssti-preview/reflection', {
    answers: [
      'Template dirender langsung dengan render_template_string atas input pengguna, sehingga ekspresi Jinja dieksekusi.',
      'Gunakan konteks data terpisah dari template, sandbox Jinja, dan allowlist kebutuhan bisnis.',
    ],
    needs_review: true,
  });

  // 08: menyerah sebelum solve -> walkthrough_open, skor 0, refleksi belum ditulis
  await post('/api/challenges/08-web-lfi-gateway/surrender', { confirm: true });

  // 10: hint 1 (20 poin), selesai (180), refleksi lengkap
  await post('/api/challenges/10-web-jwt-weak-secret/hints/1/unlock');
  await post('/api/challenges/10-web-jwt-weak-secret/submit', { flag: deriveFlag('10-web-jwt-weak-secret', server.secret) });
  await post('/api/challenges/10-web-jwt-weak-secret/reflection', {
    answers: [
      'Secret JWT ada di wordlist publik dan HMAC-SHA256 tidak membatasi siapa yang dapat memverifikasi tanda tangan.',
      'Gunakan secret acak panjang dari penyimpanan rahasia, rotasi berkala, dan tolak klaim role yang tidak sah.',
    ],
    needs_review: false,
    mark_reviewed: true, // challenge dengan hint dianggap selesai ditinjau agar antrean screenshot berisi 2 item
  });

  // 13: selesai tanpa hint, refleksi lengkap
  await post('/api/challenges/13-crypto-rsa-low-exponent/submit', { flag: deriveFlag('13-crypto-rsa-low-exponent', server.secret) });
  await post('/api/challenges/13-crypto-rsa-low-exponent/reflection', {
    answers: [
      'Eksponen e=3 dan pesan tanpa padding membuat ciphertext menjadi kubik sempurna dari plaintext.',
      'Gunakan padding OAEP dan modulus yang memadai; jangan memakai RSA textbook.',
    ],
    needs_review: false,
  });

  // 26: lab live berjalan untuk screenshot challenge lab (belum solved) + timer berjalan
  const lab = await post('/api/challenges/26-web-ssrf-preview/lab/start');
  assert(lab.running === true, 'Lab 26 harus berjalan untuk screenshot');
  await post('/api/challenges/26-web-ssrf-preview/timer', { action: 'start' });

  // 27: siapkan simulator offline + panduan VM untuk screenshot honest guided
  const guided = await post('/api/challenges/27-boot2root-linux-cron/lab/start');
  assert(guided.prepared === true, 'Simulator 27 harus siap untuk screenshot');

  const dash = await get('/api/dashboard');
  assert(dash.totals.solved === 5, `Seed solved harus 5, dapat ${dash.totals.solved}`);
  assert(dash.totals.walkthrough_open === 1, `Seed walkthrough_open harus 1, dapat ${dash.totals.walkthrough_open}`);
  assert(dash.totals.score === 760, `Seed skor harus 760, dapat ${dash.totals.score}`);
  const review = await get('/api/review');
  assert(review.count === 2, `Seed review harus 2 item, dapat ${review.count}`);
  console.log(`Seed selesai: solved=${dash.totals.solved}, walkthrough=${dash.totals.walkthrough_open}, skor=${dash.totals.score}, review=${review.count}`);
}

async function shot(page, name, opts = {}) {
  const file = path.join(OUT_DIR, name);
  await page.waitForTimeout(350);
  await page.screenshot({ path: file, fullPage: opts.fullPage ?? false });
  SHOTS.push(name);
  console.log(`  [shot] ${name}`);
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  server = await startServer({ secret: 'screenshot-secret-dapur-lks-2026' });
  console.log(`Server screenshot siap di ${server.base}`);
  await seedProgress();

  browser = await launchBrowser();
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  newErrorCollector(page, uiErrors);

  // 1-2. Dashboard
  await page.goto(`${server.base}/`, { waitUntil: 'networkidle' });
  await page.locator('.daily-grid .day-tile').first().waitFor();
  await shot(page, '01-dashboard.png');
  await shot(page, '02-dashboard-perjalanan.png', { fullPage: true });

  // 3. Katalog
  await page.goto(`${server.base}/katalog`, { waitUntil: 'networkidle' });
  await page.locator('.challenge-card').first().waitFor();
  await shot(page, '03-katalog.png');

  // 4. Challenge live lab (26) dengan target_url, lab running, timer berjalan
  await page.goto(`${server.base}/challenge/26-web-ssrf-preview`, { waitUntil: 'networkidle' });
  await page.locator('[data-testid="target-url"]').waitFor({ state: 'visible', timeout: 15000 });
  await page.locator('.timer-card').scrollIntoViewIfNeeded();
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot(page, '04-challenge-lab.png');
  const labPanel = page.locator('section[aria-labelledby="lab-heading"]');
  await labPanel.scrollIntoViewIfNeeded();
  await shot(page, '05-challenge-lab-target.png');

  // 6. Hint & walkthrough (08) — walkthrough terbuka setelah surrender
  await page.goto(`${server.base}/challenge/08-web-lfi-gateway`, { waitUntil: 'networkidle' });
  await page.getByRole('tab', { name: /Hint & Walkthrough/ }).click();
  await page.locator('.walkthrough-md').waitFor({ state: 'visible', timeout: 15000 });
  await page.locator('.walkthrough-panel').evaluate((el) => el.scrollIntoView({ block: 'start' }));
  await shot(page, '06-challenge-hint-walkthrough.png');

  // 7. Hint bertahap (09 fresh) + modal surrender
  await page.goto(`${server.base}/challenge/09-web-xss-guestbook`, { waitUntil: 'networkidle' });
  await page.getByRole('tab', { name: /Hint & Walkthrough/ }).click();
  await page.getByRole('button', { name: /Buka hint 1/ }).click();
  await waitFor(async () => (await page.locator('.hint-item.unlocked').count()) === 1, { label: 'hint 09 terbuka' });
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot(page, '07-challenge-hints.png');
  await page.locator('[data-testid="surrender-button"]').scrollIntoViewIfNeeded();
  await page.locator('[data-testid="surrender-button"]').click();
  await page.locator('[data-testid="surrender-confirm"]').waitFor({ state: 'visible' });
  await shot(page, '08-modal-surrender.png');
  await page.locator('[data-testid="surrender-cancel"]').click();

  // 8. Debrief + refleksi (07, sudah selesai dan refleksi tersimpan)
  await page.goto(`${server.base}/challenge/07-web-ssti-preview`, { waitUntil: 'networkidle' });
  await page.getByRole('tab', { name: /Debrief & Refleksi/ }).click();
  await page.locator('.reflection-form').waitFor();
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot(page, '09-challenge-debrief-refleksi.png');

  // 9. Review queue
  await page.goto(`${server.base}/review`, { waitUntil: 'networkidle' });
  await waitFor(async () => (await page.locator('.review-card').count()) === 2, { label: '2 kartu review' });
  await shot(page, '10-review-queue.png');

  // 10. Rencana 30 hari
  await page.goto(`${server.base}/rencana`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  await shot(page, '11-rencana-30-hari.png');

  // 11. Peta skill
  await page.goto(`${server.base}/skill`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  await shot(page, '12-peta-skill.png');

  // 12. Referensi
  await page.goto(`${server.base}/referensi`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  await shot(page, '13-referensi.png');

  // 13. Guided Boot2Root (27): banner honest + berkas simulator + panduan VM
  await page.goto(`${server.base}/challenge/27-boot2root-linux-cron`, { waitUntil: 'networkidle' });
  await page.locator('.file-list a[href$="/files/boot2root_sim.py"]').waitFor({ state: 'visible', timeout: 15000 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot(page, '14-guided-boot2root.png', { fullPage: true });

  // 14-15. Mobile
  const mobileCtx = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 1,
    isMobile: true,
    hasTouch: true,
  });
  const mobile = await mobileCtx.newPage();
  newErrorCollector(mobile, uiErrors);
  await mobile.goto(`${server.base}/`, { waitUntil: 'networkidle' });
  await mobile.locator('.daily-grid .day-tile').first().waitFor();
  await shot(mobile, '15-mobile-dashboard.png');
  await mobile.goto(`${server.base}/challenge/26-web-ssrf-preview`, { waitUntil: 'networkidle' });
  await mobile.locator('[data-testid="target-url"]').waitFor({ state: 'visible', timeout: 15000 });
  await mobile.locator('section[aria-labelledby="lab-heading"]').scrollIntoViewIfNeeded();
  await shot(mobile, '16-mobile-challenge-lab.png');
  await mobileCtx.close();

  // Bersihkan state lab live supaya server berhenti bersih
  await post('/api/challenges/26-web-ssrf-preview/lab/stop');
  await context.close();
}

let failure = null;
try {
  await main();
  if (uiErrors.length > 0) failure = new Error(`Kesalahan browser saat screenshot:\n- ${uiErrors.join('\n- ')}`);
} catch (err) {
  failure = err;
} finally {
  try {
    await browser?.close();
  } catch {}
  if (failure && server?.logs?.length) {
    console.error('\n--- 30 baris terakhir log server ---');
    console.error(server.logs.join('').split('\n').slice(-30).join('\n'));
  }
  try {
    await server?.stop();
  } catch {}
}

if (failure) {
  console.error(`\nSCREENSHOT GAGAL: ${failure.message}`);
  process.exit(1);
}
console.log(`\nSCREENSHOT SELESAI: ${SHOTS.length} gambar di docs/screenshots/ (0 error browser).`);
process.exit(0);
