// Admin bot lokal untuk lab XSS: hanya membuka URL loopback yang diberikan server lab.
import { chromium } from 'playwright';

const [, , url, chromiumPath] = process.argv;
if (!url || !/^http:\/\/127\.0\.0\.1:\d+\/admin$/.test(url)) {
  console.error('URL bot tidak valid');
  process.exit(2);
}

const launchOptions = {
  headless: true,
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
};
if (chromiumPath) {
  launchOptions.executablePath = chromiumPath;
}

const browser = await chromium.launch(launchOptions);
try {
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto(url, { waitUntil: 'load', timeout: 10000 });
  await page.waitForTimeout(1500);
} finally {
  await browser.close();
}
