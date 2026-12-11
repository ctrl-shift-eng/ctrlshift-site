import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const SVG_PATH = path.join(ROOT, "brand/svg/cse-lockup-horizontal-light.svg");
const OUT_PATH = path.join(ROOT, "assets/og-card.png");

const WIDTH = 1200;
const HEIGHT = 630;

async function main() {
  const lockupSvg = fs.readFileSync(SVG_PATH, "utf8");
  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  *, *::before, *::after { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: ${WIDTH}px;
    height: ${HEIGHT}px;
    background: #FAF9F6;
    overflow: hidden;
  }
  body {
    display: flex;
    flex-direction: column;
  }
  .livery-bar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    width: 100%;
    height: 16px;
    flex-shrink: 0;
  }
  .livery-bar span:nth-child(1) { background: #2563EB; }
  .livery-bar span:nth-child(2) { background: #1F1F1F; }
  .livery-bar span:nth-child(3) { background: #FF3F00; }
  .livery-bar span:nth-child(4) { background: #F4C430; }
  .stage {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 48px;
  }
  .stage svg {
    display: block;
    width: 840px;
    height: auto;
  }
</style>
</head>
<body>
  <div class="livery-bar"><span></span><span></span><span></span><span></span></div>
  <div class="stage">${lockupSvg}</div>
</body>
</html>`;

  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const context = await browser.newContext({
      viewport: { width: WIDTH, height: HEIGHT },
      deviceScaleFactor: 1,
    });
    try {
      const page = await context.newPage();
      await page.setContent(html, { waitUntil: "load" });
      await page.screenshot({ path: OUT_PATH, type: "png" });
    } finally {
      await context.close();
    }
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
  }
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
