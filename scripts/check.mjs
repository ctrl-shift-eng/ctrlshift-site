import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const VERIFY_DIR = path.join(ROOT, ".verify");

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".otf": "font/otf",
  ".woff2": "font/woff2",
  ".txt": "text/plain; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".ico": "image/x-icon",
};

const STREET_ADDR_RE =
  /\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Za-z0-9'.-]+\s+){1,4}(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Ln|Lane|Blvd|Boulevard|Ct|Court|Way|Pl|Place|Cir|Circle|Pkwy|Parkway)\.?\b/i;
const ZIP_RE = /\b\d{5}(?:-\d{4})?\b/;

const EXPECTED_MAILTO = "mailto:bryan@ctrlshift.engineering";
const EXPECTED_CNAME = "ctrlshift.engineering";

const results = [];
function record(name, pass, detail = "") {
  results.push({ name, pass, detail });
  const tag = pass ? "PASS" : "FAIL";
  console.log(`${tag} ${name}${detail ? ` — ${detail}` : ""}`);
}

function startStaticServer(rootDir) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const reqUrl = new URL(req.url || "/", "http://127.0.0.1");
      let pathname = decodeURIComponent(reqUrl.pathname);
      if (pathname === "/") pathname = "/index.html";

      const resolved = path.resolve(rootDir, "." + pathname);
      if (resolved !== rootDir && !resolved.startsWith(rootDir + path.sep)) {
        res.writeHead(403, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("Forbidden");
        return;
      }

      fs.stat(resolved, (err, stat) => {
        if (err || !stat.isFile()) {
          res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
          res.end("Not Found");
          return;
        }
        const ext = path.extname(resolved).toLowerCase();
        const mime = MIME_TYPES[ext] || "application/octet-stream";
        res.writeHead(200, { "Content-Type": mime });
        fs.createReadStream(resolved).pipe(res);
      });
    });

    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, port: addr.port, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

async function inspectPage(browser, baseUrl, route, opts) {
  const { viewport, colorScheme, screenshotPath, fullPage = false } = opts;
  const context = await browser.newContext({ viewport, colorScheme });
  const page = await context.newPage();

  const failedRequests = [];
  const badResponses = [];
  const externalRequests = [];
  const consoleErrors = [];
  const pageErrors = [];

  page.on("request", (req) => {
    const url = req.url();
    if (url.startsWith("data:")) return;
    try {
      const host = new URL(url).hostname;
      if (host !== "127.0.0.1" && host !== "localhost") {
        externalRequests.push(url);
      }
    } catch {
      externalRequests.push(url);
    }
  });

  page.on("requestfailed", (req) => {
    failedRequests.push(`${req.url()} (${req.failure()?.errorText || "failed"})`);
  });

  page.on("response", (res) => {
    if (res.status() >= 400) {
      badResponses.push(`${res.status()} ${res.url()}`);
    }
  });

  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  page.on("pageerror", (err) => {
    pageErrors.push(err.message);
  });

  try {
    const response = await page.goto(`${baseUrl}${route}`, { waitUntil: "networkidle" });
    const status = response ? response.status() : 0;
    const rawHtml = response ? await response.text() : "";

    await page.evaluate(async () => {
      await document.fonts.ready;
    });

    const dom = await page.evaluate(() => {
      const imgs = [...document.querySelectorAll("img")].map((img) => ({
        src: img.currentSrc || img.getAttribute("src") || "",
        alt: img.getAttribute("alt"),
        complete: img.complete,
        naturalWidth: img.naturalWidth,
      }));
      const anchors = [...document.querySelectorAll("a[href]")].map((a) => ({
        href: a.getAttribute("href") || "",
        text: (a.textContent || "").trim(),
      }));
      const fontsLoaded = [...document.fonts]
        .filter((f) => f.status === "loaded")
        .map((f) => f.family.replace(/^"|"$/g, ""));

      return {
        scriptCount: document.querySelectorAll("script").length,
        h1Count: document.querySelectorAll("h1").length,
        hasHeader: document.querySelector("header") !== null,
        hasMain: document.querySelector("main") !== null,
        hasFooter: document.querySelector("footer") !== null,
        imgs,
        anchors,
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        scrollHeight: document.documentElement.scrollHeight,
        fontsLoaded,
      };
    });

    if (screenshotPath) {
      await page.screenshot({ path: screenshotPath, fullPage });
    }

    return {
      status,
      rawHtml,
      failedRequests,
      badResponses,
      externalRequests,
      consoleErrors,
      pageErrors,
      dom,
    };
  } finally {
    await context.close();
  }
}

async function run() {
  fs.mkdirSync(VERIFY_DIR, { recursive: true });

  let server;
  let browser;
  try {
    const started = await startStaticServer(ROOT);
    server = started.server;
    const { baseUrl } = started;

    // 1. CNAME check
    const cnamePath = path.join(ROOT, "CNAME");
    const cnameContent = fs.existsSync(cnamePath) ? fs.readFileSync(cnamePath, "utf8").trim() : "";
    record(
      "CNAME",
      cnameContent === EXPECTED_CNAME,
      cnameContent === EXPECTED_CNAME ? cnameContent : `got "${cnameContent}"`
    );

    // 2. robots.txt and .nojekyll checks
    const robotsExists = fs.existsSync(path.join(ROOT, "robots.txt"));
    const robotsText = robotsExists ? fs.readFileSync(path.join(ROOT, "robots.txt"), "utf8") : "";
    record(
      "robots.txt",
      robotsExists && /User-agent:\s*\*/i.test(robotsText) && /Allow:\s*\//i.test(robotsText) && !/Disallow:\s*\//i.test(robotsText),
      robotsExists ? "allows all crawlers" : "missing"
    );

    const nojekyllPath = path.join(ROOT, ".nojekyll");
    const nojekyllOk = fs.existsSync(nojekyllPath) && fs.statSync(nojekyllPath).size === 0;
    record(".nojekyll", nojekyllOk, nojekyllOk ? "present and empty" : "missing or non-empty");

    // 3. Launch Playwright Chromium (never Chrome.app / channel: "chrome")
    browser = await chromium.launch({ headless: true });

    const runs = [
      {
        label: "index desktop light",
        route: "/",
        viewport: { width: 1440, height: 900 },
        colorScheme: "light",
        screenshotPath: path.join(VERIFY_DIR, "index-desktop-light.png"),
        fullPage: false,
      },
      {
        label: "index desktop dark",
        route: "/",
        viewport: { width: 1440, height: 900 },
        colorScheme: "dark",
        screenshotPath: path.join(VERIFY_DIR, "index-desktop-dark.png"),
        fullPage: false,
      },
      {
        label: "index mobile light",
        route: "/",
        viewport: { width: 390, height: 844 },
        colorScheme: "light",
        screenshotPath: path.join(VERIFY_DIR, "index-mobile-light.png"),
        fullPage: true,
      },
      {
        label: "index mobile dark",
        route: "/",
        viewport: { width: 390, height: 844 },
        colorScheme: "dark",
        screenshotPath: path.join(VERIFY_DIR, "index-mobile-dark.png"),
        fullPage: true,
      },
      {
        label: "privacy desktop light",
        route: "/privacy.html",
        viewport: { width: 1440, height: 900 },
        colorScheme: "light",
        screenshotPath: path.join(VERIFY_DIR, "privacy-desktop-light.png"),
        fullPage: false,
      },
      {
        label: "privacy mobile light",
        route: "/privacy.html",
        viewport: { width: 390, height: 844 },
        colorScheme: "light",
        screenshotPath: null,
        fullPage: false,
      },
    ];

    const inspectedByRoute = new Map();

    for (const runCfg of runs) {
      const data = await inspectPage(browser, baseUrl, runCfg.route, runCfg);
      if (!inspectedByRoute.has(runCfg.route)) {
        inspectedByRoute.set(runCfg.route, data);
      }

      const reqProblems = [...data.failedRequests, ...data.badResponses];
      const brokenImgs = data.dom.imgs.filter((i) => !i.complete || i.naturalWidth === 0);
      record(
        `${runCfg.label}: requests & assets`,
        data.status === 200 && reqProblems.length === 0 && brokenImgs.length === 0,
        reqProblems.length || brokenImgs.length
          ? `status=${data.status} req=${reqProblems.join("; ")} imgs=${brokenImgs.map((i) => i.src).join("; ")}`
          : `HTTP 200, ${data.dom.imgs.length} images loaded`
      );

      record(
        `${runCfg.label}: no console/page errors`,
        data.consoleErrors.length === 0 && data.pageErrors.length === 0,
        data.consoleErrors.length || data.pageErrors.length
          ? [...data.consoleErrors, ...data.pageErrors].join("; ")
          : "clean"
      );

      record(
        `${runCfg.label}: localhost only`,
        data.externalRequests.length === 0,
        data.externalRequests.length ? data.externalRequests.join("; ") : "zero third-party requests"
      );

      if (runCfg.viewport.width === 390) {
        record(
          `${runCfg.label}: no overflow at 390px`,
          data.dom.scrollWidth <= 390,
          `scrollWidth=${data.dom.scrollWidth}px`
        );
      }

      if (runCfg.route === "/" && runCfg.viewport.width === 1440) {
        const expectedSuffix = runCfg.colorScheme === "dark" ? "-dark.svg" : "-light.svg";
        const allMatchTheme = data.dom.imgs.length > 0 && data.dom.imgs.every((i) => i.src.endsWith(expectedSuffix));
        record(
          `${runCfg.label}: theme SVG switch`,
          allMatchTheme,
          data.dom.imgs.map((i) => path.basename(new URL(i.src).pathname)).join(", ")
        );
      }
    }

    // Per-page HTML / semantic / link / privacy checks
    for (const [route, data] of inspectedByRoute.entries()) {
      record(
        `${route}: zero <script> tags`,
        data.dom.scriptCount === 0,
        `count=${data.dom.scriptCount}`
      );

      const hasNoindex = /noindex/i.test(data.rawHtml);
      record(`${route}: no noindex`, !hasNoindex, hasNoindex ? "found noindex" : "absent");

      const landmarksOk = data.dom.h1Count === 1 && data.dom.hasHeader && data.dom.hasMain && data.dom.hasFooter;
      record(
        `${route}: landmarks & single h1`,
        landmarksOk,
        `h1=${data.dom.h1Count}, header=${data.dom.hasHeader}, main=${data.dom.hasMain}, footer=${data.dom.hasFooter}`
      );

      const missingAlt = data.dom.imgs.filter((i) => i.alt === null || i.alt.trim() === "");
      record(
        `${route}: every img has alt`,
        missingAlt.length === 0,
        missingAlt.length ? `${missingAlt.length} missing` : `${data.dom.imgs.length} images with alt`
      );

      const mailtoLinks = data.dom.anchors.filter((a) => a.href.startsWith("mailto:"));
      const badMailto = mailtoLinks.filter((a) => a.href !== EXPECTED_MAILTO);
      record(
        `${route}: mailto links`,
        mailtoLinks.length > 0 && badMailto.length === 0,
        badMailto.length
          ? `unexpected: ${badMailto.map((a) => a.href).join(", ")}`
          : `${mailtoLinks.length} valid (${EXPECTED_MAILTO})`
      );

      const internalLinks = data.dom.anchors.filter(
        (a) => !a.href.startsWith("mailto:") && !a.href.startsWith("http://") && !a.href.startsWith("https://") && !a.href.startsWith("#")
      );
      const brokenLinks = [];
      for (const link of internalLinks) {
        const res = await fetch(new URL(link.href, baseUrl));
        if (res.status !== 200) brokenLinks.push(`${link.href} -> ${res.status}`);
      }
      record(
        `${route}: internal links resolve`,
        brokenLinks.length === 0,
        brokenLinks.length ? brokenLinks.join("; ") : `${internalLinks.length} links -> HTTP 200`
      );

      const streetMatch = data.rawHtml.match(STREET_ADDR_RE);
      const zipMatch = data.rawHtml.match(ZIP_RE);
      record(
        `${route}: no street address or ZIP`,
        !streetMatch && !zipMatch,
        streetMatch || zipMatch
          ? `matched: ${streetMatch?.[0] || ""} ${zipMatch?.[0] || ""}`.trim()
          : "clean (Columbus, OH only)"
      );

      const openCherryLoaded = data.dom.fontsLoaded.includes("Open Cherry");
      record(
        `${route}: Open Cherry font loaded`,
        openCherryLoaded,
        openCherryLoaded ? "loaded" : `loaded fonts: ${data.dom.fontsLoaded.join(", ") || "none"}`
      );
    }

    // Verify OG image asset resolves locally (HTTP 200)
    const ogRes = await fetch(`${baseUrl}/assets/cse-lockup-horizontal-light-2000.png`);
    record("og:image asset resolves", ogRes.status === 200, `HTTP ${ogRes.status}`);
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
    if (server) {
      await new Promise((resolve) => server.close(resolve));
    }
  }

  const failed = results.filter((r) => !r.pass);
  console.log(`\n${failed.length === 0 ? "PASS" : "FAIL"} (${results.length - failed.length}/${results.length} checks passed)`);
  if (failed.length > 0) {
    process.exitCode = 1;
  }
}

run().catch((err) => {
  console.error("FAIL unexpected error:", err);
  process.exitCode = 1;
});
