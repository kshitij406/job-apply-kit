// Example: node pw.cjs example-screenshot.js https://example.com /tmp/shot.png
module.exports = async (ctx, [url, out = 'shot.png']) => {
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.screenshot({ path: out, fullPage: false });
  const title = await page.title();
  await page.close();
  return { title, saved: out };
};
