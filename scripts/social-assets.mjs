import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SVG_PATH = path.join(ROOT, "brand/svg/cse-lockup-horizontal-light.svg");
const ICON_PATH = path.join(ROOT, "brand/png/cse-appicon-light-1024.png");
const OUT_DIR = path.join(ROOT, "social-assets");
const ICON = { name: "icon-light-1024.png", width: 1024, height: 1024 };
const BANNERS = [
  // Keep the first 414px clear for the profile photo.
  { name: "banner-x-bluesky-1500x500.png", width: 1500, height: 500, bar: 14, lockup: 672 },
  // The 710.814 × 204 SVG renders at 1080 × 310, centred in the 1546 × 423 safe area.
  { name: "banner-youtube-2560x1440.png", width: 2560, height: 1440, bar: 24, lockup: 1080 },
];

async function renderBanner(browser, svg, { name, width, height, bar, lockup }) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  try {
    await page.setContent(`<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  body {
    margin: 0;
    height: 100vh;
    display: grid;
    place-items: center;
    background: #FAF9F6;
  }
  .livery-bar {
    position: absolute;
    inset: 0 0 auto;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    height: ${bar}px;
  }
  .livery-bar span:nth-child(1) { background: #2563EB; }
  .livery-bar span:nth-child(2) { background: #1F1F1F; }
  .livery-bar span:nth-child(3) { background: #FF3F00; }
  .livery-bar span:nth-child(4) { background: #F4C430; }
  svg { width: ${lockup}px; height: auto; }
</style>
</head>
<body>
  <div class="livery-bar"><span></span><span></span><span></span><span></span></div>
  ${svg}
</body>
</html>`);
    await page.screenshot({ path: path.join(OUT_DIR, name), type: "png" });
  } finally {
    await page.close();
  }
}

function sha256(data) {
  return createHash("sha256").update(data).digest("hex");
}

function checkAssets() {
  const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  for (const { name, width, height } of [...BANNERS, ICON]) {
    const png = fs.readFileSync(path.join(OUT_DIR, name));
    if (png.length < 33 || !png.subarray(0, 8).equals(signature) ||
        png.readUInt32BE(8) !== 13 || png.toString("latin1", 12, 16) !== "IHDR") {
      throw new Error(`${name}: invalid PNG header`);
    }
    const w = png.readUInt32BE(16);
    const h = png.readUInt32BE(20);
    if (w !== width || h !== height) {
      throw new Error(`${name}: expected ${width}x${height}, found ${w}x${h}`);
    }
    const digest = sha256(png);
    if (name === ICON.name && digest !== sha256(fs.readFileSync(ICON_PATH))) {
      throw new Error(`${name}: SHA-256 does not match the brand icon`);
    }
    console.log(`${name} ${width}x${height} SHA-256 ${digest}`);
  }
}

async function main() {
  if (process.argv.includes("--check")) {
    checkAssets();
    return;
  }

  const svg = fs.readFileSync(SVG_PATH, "utf8");
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  try {
    for (const banner of BANNERS) {
      await renderBanner(browser, svg, banner);
    }
  } finally {
    await browser.close();
  }
  fs.copyFileSync(ICON_PATH, path.join(OUT_DIR, ICON.name));
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
