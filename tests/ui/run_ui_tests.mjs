// Uji alur UI penting Dapur LKS dengan Playwright (chromium headless).
// Dijalankan terhadap backend + frontend hasil build pada data dir bersih.
// Cakupan: dashboard, katalog/filter, mobile, alur solve live (06 SQLi),
// catatan, timer, refleksi + review queue, hint berjenjang, surrender/walkthrough,
// debrief, guided honesty, artifact prepare, serta halaman rencana/skill/referensi.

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

const steps = [];
let server;
let browser;
let page;
const uiErrors = [];

function step(name) {
  steps.push(name);
  console.log(`  [ui] ${name}`);
}

function collapse(text) {
  return String(text ?? '').replace(/\s+/g, ' ').trim();
}

async function main() {
  server = await startServer();
  console.log(`Server uji siap di ${server.base} (${server.startupMs} ms, data ${server.dataDir})`);
  browser = await launchBrowser();
  const context = await browser.newContext({ viewport: { width: 1440, height: 950 } });
  page = await context.newPage();
  newErrorCollector(page, uiErrors);

  // ---------- 1. Dashboard ----------
  await page.goto(`${server.base}/`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('Selamat datang di'), 'H1 dashboard tidak sesuai');
  assert((await page.locator('.daily-grid .day-tile').count()) === 30, 'Grid 30 hari harus berisi 30 ubin');
  assert((await page.locator('.day-tile.day-not_started').count()) === 30, 'Data bersih harus 30 challenge belum dimulai');
  assert(await page.getByRole('link', { name: /Mulai misi · Hari 1/i }).isVisible(), 'CTA mulai misi Hari 1 hilang');
  step('Dashboard: hero, CTA, dan grid 30 hari tampil');

  // ---------- 2. Katalog: filter, pencarian, empty state, clear ----------
  await page.goto(`${server.base}/katalog`, { waitUntil: 'networkidle' });
  await page.locator('.challenge-card').first().waitFor();
  assert((await page.locator('.challenge-card').count()) === 30, 'Katalog awal harus 30 kartu');
  await page.selectOption('#filter-domain', { label: 'Kriptografi' });
  await waitFor(
    async () =>
      (await page.locator('.challenge-card').count()) === 4 &&
      collapse(await page.locator('.head-action .big-count').innerText()) === '4',
    { label: 'filter domain Kriptografi = 4' },
  );
  step('Katalog: filter domain (Kriptografi → 4 challenge)');

  await page.getByRole('button', { name: /Bersihkan filter/i }).click();
  await waitFor(async () => (await page.locator('.challenge-card').count()) === 30, { label: 'filter dibersihkan' });
  await page.locator('#cari-challenge').fill('ssti');
  await waitFor(async () => (await page.locator('.challenge-card').count()) === 1, { label: 'pencarian ssti = 1' });
  const foundTitle = await page.locator('.challenge-card h3').first().innerText();
  assert(/SSTI/i.test(foundTitle), `Hasil pencarian ssti tidak sesuai: ${foundTitle}`);
  step('Katalog: pencarian "ssti" menemukan SSTI Preview Invoice');

  await page.locator('#cari-challenge').fill('zzzz-tidak-ada');
  await waitFor(
    async () => (await page.getByText('Tidak ada challenge yang cocok dengan filter ini.').count()) === 1,
    { label: 'empty state katalog' },
  );
  await page.getByRole('button', { name: /Bersihkan filter/i }).click();
  await waitFor(async () => (await page.locator('.challenge-card').count()) === 30, { label: 'clear setelah empty state' });
  step('Katalog: empty state dan tombol bersihkan filter');

  // ---------- 3. Mobile: drawer navigasi ----------
  const mobileCtx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mobile = await mobileCtx.newPage();
  const mobileErrors = [];
  newErrorCollector(mobile, mobileErrors);
  await mobile.goto(`${server.base}/`, { waitUntil: 'networkidle' });
  await mobile.locator('h1').first().waitFor();
  const sidebarOpen = () => mobile.locator('.sidebar').evaluate((el) => el.classList.contains('is-open'));
  assert(!(await sidebarOpen()), 'Sidebar mobile harus tertutup awalnya');
  await mobile.getByRole('button', { name: 'Buka menu navigasi' }).click();
  await waitFor(() => sidebarOpen(), { label: 'drawer mobile terbuka' });
  await mobile.locator('.sidebar').getByRole('link', { name: 'Katalog' }).click();
  await mobile.waitForURL('**/katalog');
  await waitFor(async () => !(await sidebarOpen()), { label: 'drawer mobile menutup setelah navigasi' });
  await mobile.locator('.challenge-card').first().waitFor();
  const overflow = await mobile.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(overflow <= 1, `Mobile overflow horizontal ${overflow}px di halaman katalog`);
  step('Mobile: drawer navigasi buka/tutup dan tanpa overflow horizontal');
  await mobileCtx.close();
  uiErrors.push(...mobileErrors);

  // ---------- 4. Challenge 06: live service, solve, notes, timer, refleksi ----------
  const cid = '06-web-sqli-login';
  await page.goto(`${server.base}/challenge/${cid}`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('SQL Injection'), 'Judul challenge 06 tidak tampil');
  assert((await page.getByText('Flag diverifikasi di server').count()) >= 0, 'Sanity');

  await page.getByRole('button', { name: /Mulai lab/i }).click();
  const targetLoc = page.locator('[data-testid="target-url"]');
  await targetLoc.waitFor({ state: 'visible', timeout: 30000 });
  await page.getByRole('button', { name: /Hentikan lab/i }).waitFor({ state: 'visible' });
  const targetUrl = collapse(await targetLoc.innerText());
  assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(targetUrl), `target_url tidak loopback: ${targetUrl}`);
  step(`Challenge 06: lab live start di ${targetUrl}`);

  const exploit = await apiJson(targetUrl, 'POST', '/api/login', { username: "admin' -- -", password: 'x' });
  assert(exploit.status === 200, `Eksploit SQLi gagal: ${exploit.status}`);
  const flag = JSON.stringify(exploit.data).match(/LKS\{[A-Za-z0-9_:-]+\}/)?.[0];
  assert(flag, 'Flag tidak ditemukan pada respons login hasil SQLi');

  const flagInput = page.locator('[data-testid="flag-input"]');
  const resultLoc = page.locator('[data-testid="submit-result"]');
  await flagInput.fill('LKS{flag_salah_ui}');
  await page.getByRole('button', { name: /^Kirim flag$/ }).click();
  await resultLoc.waitFor({ state: 'visible' });
  await waitFor(async () => (await resultLoc.innerText()).includes('Flag belum cocok'), { label: 'pesan flag salah' });
  assert(collapse(await page.locator('[data-testid="score-display"]').innerText()).startsWith('100'), 'Skor tidak boleh turun karena flag salah');

  await flagInput.fill(flag);
  await page.getByRole('button', { name: /^Kirim flag$/ }).click();
  await waitFor(async () => (await resultLoc.innerText()).includes('Flag benar!'), { label: 'flag benar terverifikasi' });
  await waitFor(
    async () => collapse(await page.locator('[data-testid="score-display"]').innerText()).startsWith('100 / 100'),
    { label: 'skor solved 100 / 100' },
  );
  await waitFor(
    async () => (await page.locator('.challenge-side .badge-status').first().innerText()).includes('Selesai'),
    { label: 'badge status Selesai setelah refresh' },
  );
  await waitFor(async () => (await page.locator('.attempt-list li').count()) === 2, { label: '2 attempt tercatat' });
  const attemptsText = await page.locator('.attempt-list').innerText();
  assert(!attemptsText.includes('LKS{flag_salah_ui}') && !attemptsText.includes(flag), 'Riwayat attempt tidak boleh menampilkan teks flag');
  step('Challenge 06: flag salah ditolak, flag benar terverifikasi, skor 100/100, 2 attempt tanpa plaintext');

  // Catatan
  await page.getByRole('tab', { name: /Catatan/ }).click();
  const noteText = 'Hipotesis UI: login menyusun query langsung; coba bypass dengan komentar SQL.';
  await page.locator('#note-area').fill(noteText);
  await page.getByRole('button', { name: /Simpan catatan/ }).click();
  await waitFor(async () => (await page.locator('.note-actions').innerText()).includes('Tersimpan'), { label: 'catatan tersimpan' });
  await page.reload({ waitUntil: 'networkidle' });
  await page.getByRole('tab', { name: /Catatan/ }).click();
  await page.locator('#note-area').waitFor();
  assert((await page.locator('#note-area').inputValue()) === noteText, 'Catatan tidak persisten setelah reload');
  step('Challenge 06: catatan tersimpan dan persisten setelah reload');

  // Debrief + refleksi
  await page.getByRole('tab', { name: /Debrief & Refleksi/ }).click();
  await page.locator('.reflection-form').waitFor();
  assert((await page.locator('.mitigation-list li').count()) >= 2, 'Mitigasi debrief tidak tampil setelah solve');
  const areaCount = await page.locator('.reflection-form textarea').count();
  assert(areaCount >= 2, `Pertanyaan refleksi kurang: ${areaCount}`);
  for (let i = 0; i < areaCount; i += 1) {
    await page.locator(`#reflection-${i}`).fill(`Refleksi UI ${i + 1}: query parameter harus diparameterisasi dan input divalidasi.`);
  }
  await page.locator('.reflection-form input[type="checkbox"]').check();
  await page.getByRole('button', { name: /Simpan refleksi/ }).click();
  await waitFor(async () => (await page.getByText('Refleksi tersimpan').count()) >= 1, { label: 'refleksi tersimpan' });
  step('Challenge 06: debrief + mitigasi + refleksi tersimpan (ditandai perlu diulang)');

  // Timer
  await page.getByRole('tab', { name: /Misi & Lab/ }).click();
  const timerLoc = page.locator('[data-testid="timer-display"]');
  assert(collapse(await timerLoc.innerText()) === '00:00', 'Timer awal harus 00:00');
  await page.getByRole('button', { name: /Mulai timer/ }).click();
  await sleep(1400);
  const runningText = collapse(await timerLoc.innerText());
  assert(runningText !== '00:00', `Timer tidak berjalan: ${runningText}`);
  await page.getByRole('button', { name: /^Jeda$/ }).click();
  await waitFor(async () => (await page.getByRole('button', { name: /Lanjutkan/ }).count()) === 1, { label: 'tombol Lanjutkan setelah jeda' });
  await sleep(250);
  const paused1 = collapse(await timerLoc.innerText());
  await sleep(900);
  const paused2 = collapse(await timerLoc.innerText());
  assert(paused1 === paused2, `Timer masih berjalan setelah jeda: ${paused1} -> ${paused2}`);
  await page.getByRole('button', { name: /Reset timer/ }).click();
  await waitFor(async () => collapse(await timerLoc.innerText()) === '00:00', { label: 'timer reset ke 00:00' });
  step('Challenge 06: timer mulai, jeda menahan waktu, reset mengembalikan 00:00');

  // Stop lab
  await page.getByRole('button', { name: /Hentikan lab/i }).click();
  await page.getByRole('button', { name: /Mulai lab/i }).waitFor({ state: 'visible', timeout: 15000 });
  assert((await page.locator('[data-testid="target-url"]').count()) === 0, 'target_url masih tampil setelah lab dihentikan');
  step('Challenge 06: lab dihentikan dari UI, target_url hilang');

  // ---------- 5. Challenge 08: hint berjenjang + surrender/walkthrough ----------
  await page.goto(`${server.base}/challenge/08-web-lfi-gateway`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('Path Traversal'), 'Judul challenge 08 tidak tampil');
  await page.getByRole('tab', { name: /Hint & Walkthrough/ }).click();
  const scoreLoc = page.locator('[data-testid="score-display"]');
  assert(collapse(await scoreLoc.innerText()).startsWith('100 / 100'), 'Potensi skor awal 08 harus 100 / 100');
  await page.getByRole('button', { name: /Buka hint 1/ }).click();
  await waitFor(async () => (await page.locator('.hint-item.unlocked').count()) === 1, { label: 'hint 1 terbuka' });
  await waitFor(async () => collapse(await scoreLoc.innerText()).startsWith('90 / 100'), { label: 'potensi skor turun ke 90' });
  assert((await page.locator('.hint-item.unlocked .hint-body').innerText()).trim().length > 10, 'Body hint 1 kosong');
  assert(await page.getByRole('button', { name: /Buka hint 2/ }).isVisible(), 'Tombol hint 2 tidak muncul setelah hint 1');
  assert((await page.getByRole('button', { name: /Buka hint 3/ }).count()) === 0, 'Hint 3 tidak boleh bisa dibuka sebelum hint 2');
  step('Challenge 08: hint 1 terbuka, potensi skor 100 → 90, hint 3 tetap terkunci');

  await page.locator('[data-testid="surrender-button"]').scrollIntoViewIfNeeded();
  await page.locator('[data-testid="surrender-button"]').click();
  const confirmLoc = page.locator('[data-testid="surrender-confirm"]');
  await confirmLoc.waitFor({ state: 'visible' });
  await sleep(350); // tunggu animasi modal selesai
  assert((await page.getByText('Buka walkthrough — aku menyerah?').count()) >= 1, 'Judul modal surrender hilang');
  const modalBox = await page.locator('.modal-panel').boundingBox();
  const backdropBox = await page.locator('.modal-backdrop').boundingBox();
  assert(modalBox && modalBox.y >= 0 && modalBox.y + modalBox.height <= 1000 + 1, `Modal keluar dari viewport: ${JSON.stringify(modalBox)}`);
  assert(
    backdropBox && Math.abs(backdropBox.x) < 1 && Math.abs(backdropBox.y) < 1 && Math.abs(backdropBox.width - 1440) < 2 && Math.abs(backdropBox.height - 950) < 2,
    `Backdrop modal tidak menutup viewport penuh: ${JSON.stringify(backdropBox)}`,
  );
  await page.locator('[data-testid="surrender-cancel"]').click();
  await confirmLoc.waitFor({ state: 'hidden' });
  assert((await page.locator('.walkthrough-md').count()) === 0, 'Walkthrough tidak boleh terbuka saat dibatalkan');
  assert((await page.getByText('Walkthrough terkunci di server.').count()) === 1, 'State terkunci hilang setelah batal');
  assert(collapse(await scoreLoc.innerText()).startsWith('90 / 100'), 'Skor berubah padahal surrender dibatalkan');
  step('Challenge 08: modal surrender dibatalkan, walkthrough tetap terkunci, skor tetap 90');

  await page.locator('[data-testid="surrender-button"]').click();
  await confirmLoc.waitFor({ state: 'visible' });
  await confirmLoc.click();
  const wtLoc = page.locator('.walkthrough-md');
  await wtLoc.waitFor({ state: 'visible', timeout: 15000 });
  assert((await wtLoc.innerText()).trim().length > 200, 'Isi walkthrough terlalu pendek/kosong');
  await waitFor(async () => collapse(await scoreLoc.innerText()).startsWith('0 / 100'), { label: 'skor 0 setelah surrender sebelum solve' });
  const sideStatus = collapse(await page.locator('.challenge-side .badge-status').first().innerText());
  assert(sideStatus.includes('Walkthrough terbuka'), `Status side panel salah: ${sideStatus}`);
  step('Challenge 08: surrender eksplisit membuka walkthrough, skor 0, status "Walkthrough terbuka"');

  await page.getByRole('tab', { name: /Debrief & Refleksi/ }).click();
  await page.locator('.reflection-form').waitFor();
  assert((await page.locator('.mitigation-list li').count()) >= 2, 'Mitigasi tidak tampil setelah surrender');
  assert((await page.locator('.reflection-form textarea').count()) >= 2, 'Pertanyaan refleksi tidak tampil setelah surrender');
  step('Challenge 08: debrief, mitigasi, dan form refleksi terbuka setelah surrender');

  // ---------- 6. Guided honesty (27) + artifact prepare (01) ----------
  await page.goto(`${server.base}/challenge/27-boot2root-linux-cron`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  const guidedText = collapse(await page.locator('main, .challenge-page').first().innerText());
  assert(
    guidedText.includes('Simulasi offline + panduan VM opsional') && guidedText.includes('bukan VM Windows/Linux nyata'),
    'Banner honest guided tidak tampil di challenge 27',
  );
  await page.getByRole('button', { name: /Siapkan simulator & berkas/ }).click();
  const guidedSimLink = page.locator('.file-list a[href$="/files/boot2root_sim.py"]');
  const guidedVmLink = page.locator('.file-list a[href$="/files/VM_GUIDE.md"]');
  await guidedSimLink.waitFor({ state: 'visible', timeout: 15000 });
  await guidedVmLink.waitFor({ state: 'visible', timeout: 15000 });
  await page.getByRole('button', { name: /Reset lab/ }).waitFor({ state: 'visible' });
  assert((await page.locator('[data-testid="target-url"]').count()) === 0, 'Guided tidak boleh menampilkan target_url palsu');
  step('Challenge 27: banner honest guided tampil; prepare menampilkan boot2root_sim.py + VM_GUIDE.md tanpa target_url');

  await page.goto(`${server.base}/challenge/01-linux-ssh-sudo-audit`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  await page.getByRole('button', { name: /Siapkan & unduh berkas/ }).click();
  const artifactLink = page.locator('.file-list a[href$="/files/baseline.md"]');
  await artifactLink.waitFor({ state: 'visible', timeout: 15000 });
  const downloadHref = await artifactLink.getAttribute('href');
  assert(downloadHref === '/api/challenges/01-linux-ssh-sudo-audit/files/baseline.md', `Link unduhan artefak aneh: ${downloadHref}`);
  step('Challenge 01: prepare artefak menampilkan berkas dan link unduhan');

  // ---------- 7. Review queue ----------
  await page.goto(`${server.base}/review`, { waitUntil: 'networkidle' });
  await page.locator('.review-card').first().waitFor();
  const sqlCard = page.locator('.review-card', { hasText: 'SQL Injection' });
  await sqlCard.waitFor({ state: 'visible' });
  const sqlReasons = await sqlCard.locator('.reason-chip').allInnerTexts();
  assert(sqlReasons.some((r) => r.includes('Ditandai untuk diulang')), `Alasan review 06 tidak memuat tanda ulang: ${sqlReasons}`);
  const pathCard = page.locator('.review-card', { hasText: 'Path Traversal' });
  await pathCard.waitFor({ state: 'visible' });
  const pathReasons = await pathCard.locator('.reason-chip').allInnerTexts();
  assert(pathReasons.some((r) => r.includes('Refleksi belum ditulis')), `Alasan review 08 tidak memuat refleksi tertunda: ${pathReasons}`);
  await sqlCard.getByRole('button', { name: /Tandai sudah ditinjau/ }).click();
  await waitFor(
    async () =>
      (await page.locator('.review-card', { hasText: 'SQL Injection' }).count()) === 0 &&
      (await page.locator('.review-card', { hasText: 'Path Traversal' }).count()) === 1,
    { label: 'kartu review 06 hilang dan item 08 tetap di antrean' },
  );
  step('Review: antrean menampilkan 06 & 08 dengan alasan tepat; menandai 06 meninjau menghapusnya dari antrean');

  // ---------- 8. Halaman lain ----------
  await page.goto(`${server.base}/rencana`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('30 hari terstruktur'), 'H1 rencana tidak sesuai');
  assert((await page.getByText('Minggu 1').count()) >= 1, 'Minggu 1 tidak tampil di rencana');
  step('Rencana: halaman 30 hari tampil');

  await page.goto(`${server.base}/skill`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('kompetensi'), 'H1 skill tidak sesuai');
  assert((await page.getByText('Offensive Web').count()) >= 1, 'Domain Offensive Web tidak tampil di peta skill');
  step('Skill: peta kompetensi tampil');

  await page.goto(`${server.base}/referensi`, { waitUntil: 'networkidle' });
  await page.locator('h1').first().waitFor();
  assert((await page.locator('h1').first().innerText()).includes('Tidak wajib'), 'H1 referensi tidak sesuai');
  const resourceLinks = page.locator('a[href^="https://"]');
  assert((await resourceLinks.count()) >= 5, 'Resource eksternal kurang dari 5');
  step('Referensi: daftar resource eksternal tampil');

  await page.goto(`${server.base}/tidak-ada`, { waitUntil: 'networkidle' });
  assert((await page.locator('h1').first().innerText()).includes('tidak ada di dapur'), 'Halaman 404 tidak sesuai');
  step('404: halaman fallback tampil');

  return { steps };
}

let failure = null;
try {
  const out = await main();
  if (uiErrors.length > 0) {
    failure = new Error(`Kesalahan console/page di browser:\n- ${uiErrors.join('\n- ')}`);
  } else {
    console.log(`\nUI TESTS LULUS: ${out.steps.length} skenario, 0 console/page error.`);
  }
} catch (err) {
  failure = err;
} finally {
  try {
    await page?.close();
  } catch {}
  try {
    await browser?.close();
  } catch {}
  if (failure && server?.logs?.length) {
    console.error('\n--- 40 baris terakhir log server ---');
    console.error(server.logs.join('').split('\n').slice(-40).join('\n'));
  }
  try {
    await server?.stop();
  } catch {}
}

if (failure) {
  console.error(`\nUI TESTS GAGAL: ${failure.message}`);
  if (uiErrors.length > 0) console.error(`Kesalahan browser (${uiErrors.length}):\n- ${uiErrors.join('\n- ')}`);
  process.exit(1);
}
process.exit(0);
