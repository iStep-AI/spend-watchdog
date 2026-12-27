// Dev tool: render a report made from SYNTHETIC logs into assets/demo.png.
// Usage: node tools/make_demo.js <report.html> <out.png>
// Needs a local Playwright install (npm i playwright), or set PLAYWRIGHT_PATH to its location.
// Playwright is only needed for this screenshot, not for the skill itself.
const pw = require(process.env.PLAYWRIGHT_PATH || 'playwright');
(async () => {
  const [html, out] = process.argv.slice(2);
  const browser = await pw.chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1060, height: 900 }, deviceScaleFactor: 2 });
  await page.goto('file://' + require('path').resolve(html));
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
})();
