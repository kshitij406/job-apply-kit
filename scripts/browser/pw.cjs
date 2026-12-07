// Run a small Playwright script against the automation Chrome (connected over CDP).
// usage: node pw.cjs <script.js> [args...]
// The script exports:  module.exports = async (ctx, args) => { ... }   (ctx = BrowserContext)
// Rules for scripts: open your OWN page with ctx.newPage(); find it later by URL;
// never touch, navigate or close a page you did not open (other agents share this browser).
// Port: env JOBKIT_CDP_PORT, default 9222.
const path = require('path');
let chromium;
try { ({ chromium } = require('playwright-core')); }
catch { console.error('playwright-core missing: run  npm install  in ' + __dirname); process.exit(1); }
(async () => {
  const port = process.env.JOBKIT_CDP_PORT || '9222';
  let browser;
  try { browser = await chromium.connectOverCDP(`http://localhost:${port}`); }
  catch { console.error(`No Chrome on port ${port}. Start it with start-chrome.sh`); process.exit(1); }
  const ctx = browser.contexts()[0];
  const fn = require(path.resolve(process.argv[2]));
  try {
    const r = await fn(ctx, process.argv.slice(3));
    if (r !== undefined) console.log(typeof r === 'string' ? r : JSON.stringify(r, null, 1));
  } catch (e) { console.error('ERR', e.message); process.exitCode = 1; }
  process.exit();
})();
