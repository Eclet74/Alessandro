const { chromium } = require('playwright');
(async () => {
  const url = process.argv[2], out = process.argv[3];
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1000, height: 760 } });
  await page.goto(url);
  await page.evaluate(() => { const c = document.querySelector('input[type=checkbox]:checked'); });
  const cv = await page.waitForSelector('canvas');
  const shot = async (n) => { await page.screenshot({ path: `${out}_${n}.png`, clip: await cv.boundingBox() }); };
  const click = async (x, y) => { const b = await cv.boundingBox(); await page.mouse.click(b.x + x * b.width / 640, b.y + y * b.height / 480); };
  await page.waitForTimeout(75000); await shot('1splash');
  await click(320, 240); await page.waitForTimeout(25000); await shot('2intro');
  await page.keyboard.press('Space'); await page.waitForTimeout(20000); await shot('3menu');
  await click(320, 287); await page.waitForTimeout(40000); await shot('4base');
  await page.waitForTimeout(20000); await shot('5base');
  await browser.close();
})();
