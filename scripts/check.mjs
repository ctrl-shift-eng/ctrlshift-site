import { execFileSync } from "node:child_process";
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
  /\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:(?:[A-Z][A-Za-z0-9'.-]*|\d+(?:st|nd|rd|th))\s+){1,4}(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Ln|Lane|Blvd|Boulevard|Ct|Court|Way|Pl|Place|Cir|Circle|Pkwy|Parkway)\b\.?/;
const ZIP_RE = /(?<![#.\w])\d{5}(?:-\d{4})?(?![.\w])/;
const US_STATE_CODES =
  "AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC";
const STATE_ZIP_RE = new RegExp(`\\b(?:${US_STATE_CODES}),?\\s+\\d{5}(?:-\\d{4})?(?![.\\w])`);
const BINARY_EXTS = new Set([
  ".png",
  ".jpg",
  ".jpeg",
  ".gif",
  ".webp",
  ".ico",
  ".otf",
  ".ttf",
  ".woff",
  ".woff2",
  ".pdf",
  ".zip",
]);

function findAddressMatch(text, { commitMode = false } = {}) {
  const streetMatch = text.match(STREET_ADDR_RE);
  const zipMatch = text.match(commitMode ? STATE_ZIP_RE : ZIP_RE);
  if (!streetMatch && !zipMatch) return null;
  return [streetMatch?.[0], zipMatch?.[0]].filter(Boolean).join(" ");
}

function runAddressMatcherSelfTest() {
  const sampleStreet = ["123", "Main", "Street"].join(" ");
  const sampleStateZip = ["Columbus, OH", "432" + "15"].join(" ");
  const sampleIssueNum = "issue " + "123" + "45";

  const cases = [
    { label: "plain English (place)", text: "fix: keep 2 icons in place", commitMode: true, expectMatch: false },
    { label: "plain English (drive)", text: "chore: 3 lines drive the layout", commitMode: true, expectMatch: false },
    { label: "plain English (way)", text: "docs: 1 more way to run it", commitMode: true, expectMatch: false },
    { label: "plain English in page (place)", text: "fix: keep 2 icons in place", commitMode: false, expectMatch: false },
    { label: "plain English in page (drive)", text: "chore: 3 lines drive the layout", commitMode: false, expectMatch: false },
    { label: "plain English in page (way)", text: "docs: 1 more way to run it", commitMode: false, expectMatch: false },
    { label: "issue number in commit", text: sampleIssueNum, commitMode: true, expectMatch: false },
    { label: "bare 5-digit number in file", text: sampleIssueNum, commitMode: false, expectMatch: true },
    { label: "street address in commit", text: sampleStreet, commitMode: true, expectMatch: true },
    { label: "street address in file", text: sampleStreet, commitMode: false, expectMatch: true },
    { label: "state+ZIP in commit", text: sampleStateZip, commitMode: true, expectMatch: true },
    { label: "state+ZIP in file", text: sampleStateZip, commitMode: false, expectMatch: true },
  ];

  const failures = [];
  for (const tc of cases) {
    const matched = findAddressMatch(tc.text, { commitMode: tc.commitMode }) !== null;
    if (matched !== tc.expectMatch) {
      failures.push(`${tc.label}: expected match=${tc.expectMatch}, got ${matched}`);
    }
  }
  return { ok: failures.length === 0, total: cases.length, failures };
}

function hasOriginMain() {
  try {
    execFileSync("git", ["rev-parse", "--verify", "--quiet", "origin/main"], {
      cwd: ROOT,
      stdio: "ignore",
    });
    return true;
  } catch {
    return false;
  }
}

const EXPECTED_MAILTO = "mailto:bryan@ctrlshift.engineering";
const EXPECTED_CNAME = "ctrlshift.engineering";
const SITE_ORIGIN = `https://${EXPECTED_CNAME}`;
const SITE_ALLOWLIST = new Set([
  "index.html",
  "privacy.html",
  "styles",
  "assets",
  "CNAME",
  "robots.txt",
]);
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function readPngDimensions(buf) {
  if (!buf || buf.length < 24) return null;
  if (!buf.subarray(0, 8).equals(PNG_SIGNATURE)) return null;
  if (buf.subarray(12, 16).toString("ascii") !== "IHDR") return null;
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
  };
}

function parseConfigExcludes(yamlText) {
  const lines = yamlText.split(/\r?\n/);
  const excludes = [];
  for (let i = 0; i < lines.length; i++) {
    const clean = lines[i].replace(/#.*$/, "");
    const match = clean.match(/^\s*exclude\s*:\s*(.*)$/);
    if (!match) continue;
    const rest = match[1].trim();
    if (rest.startsWith("[") && rest.endsWith("]")) {
      for (const item of rest.slice(1, -1).split(",")) {
        const val = item.trim().replace(/^["']|["']$/g, "");
        if (val) excludes.push(val);
      }
      break;
    }
    for (let j = i + 1; j < lines.length; j++) {
      const sub = lines[j].replace(/#.*$/, "");
      if (!sub.trim()) continue;
      const itemMatch = sub.match(/^\s+-\s+(.+?)\s*$/);
      if (!itemMatch) break;
      const val = itemMatch[1].trim().replace(/^["']|["']$/g, "");
      if (val) excludes.push(val);
    }
    break;
  }
  return excludes;
}

function mapToLocalUrl(rawUrl, baseUrl) {
  if (!rawUrl) return null;
  if (rawUrl === SITE_ORIGIN || rawUrl.startsWith(`${SITE_ORIGIN}/`)) {
    const suffix = rawUrl.slice(SITE_ORIGIN.length) || "/";
    return `${baseUrl}${suffix}`;
  }
  if (rawUrl.startsWith("/") && !rawUrl.startsWith("//")) {
    return `${baseUrl}${rawUrl}`;
  }
  return null;
}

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
      const imgs = [...document.querySelectorAll("img")].map((img) => {
        const link = img.closest("a");
        const linkAriaLabel = link ? (link.getAttribute("aria-label") || "").trim() : "";
        const linkText = link ? (link.textContent || "").trim() : "";
        return {
          src: img.currentSrc || img.getAttribute("src") || "",
          alt: img.getAttribute("alt"),
          inLink: link !== null,
          linkAriaLabel,
          linkText,
          complete: img.complete,
          naturalWidth: img.naturalWidth,
        };
      });
      const anchors = [...document.querySelectorAll("a[href]")].map((a) => ({
        href: a.getAttribute("href") || "",
        text: (a.textContent || "").trim(),
      }));
      const fontsLoaded = [...document.fonts]
        .filter((f) => f.status === "loaded")
        .map((f) => f.family.replace(/^"|"$/g, ""));
      const head = {
        icons: [...document.querySelectorAll('link[rel~="icon"], link[rel="apple-touch-icon"]')].map((el) => ({
          rel: el.getAttribute("rel") || "",
          href: el.getAttribute("href") || "",
        })),
        ogImages: [...document.querySelectorAll('meta[property^="og:image"]')]
          .filter((el) => {
            const prop = el.getAttribute("property") || "";
            return prop === "og:image" || prop === "og:image:url" || prop === "og:image:secure_url";
          })
          .map((el) => ({
            attr: el.getAttribute("property") || "",
            content: el.getAttribute("content") || "",
          })),
        ogImageWidths: [...document.querySelectorAll('meta[property="og:image:width"]')].map(
          (el) => el.getAttribute("content") || ""
        ),
        ogImageHeights: [...document.querySelectorAll('meta[property="og:image:height"]')].map(
          (el) => el.getAttribute("content") || ""
        ),
        twitterImages: [...document.querySelectorAll('meta[name^="twitter:image"]')]
          .filter((el) => {
            const name = el.getAttribute("name") || "";
            return name === "twitter:image" || name === "twitter:image:src";
          })
          .map((el) => ({
            attr: el.getAttribute("name") || "",
            content: el.getAttribute("content") || "",
          })),
        canonicals: [...document.querySelectorAll('link[rel="canonical"]')].map((el) => el.getAttribute("href") || ""),
        ogUrls: [...document.querySelectorAll('meta[property="og:url"]')].map((el) => el.getAttribute("content") || ""),
      };

      return {
        scriptCount: document.querySelectorAll("script").length,
        h1Count: document.querySelectorAll("h1").length,
        hasHeader: document.querySelector("header") !== null,
        hasMain: document.querySelector("main") !== null,
        hasFooter: document.querySelector("footer") !== null,
        imgs,
        anchors,
        head,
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

    // 2. robots.txt and _config.yml checks
    const robotsExists = fs.existsSync(path.join(ROOT, "robots.txt"));
    const robotsText = robotsExists ? fs.readFileSync(path.join(ROOT, "robots.txt"), "utf8") : "";
    record(
      "robots.txt",
      robotsExists && /User-agent:\s*\*/i.test(robotsText) && /Allow:\s*\//i.test(robotsText) && !/Disallow:\s*\//i.test(robotsText),
      robotsExists ? "allows all crawlers" : "missing"
    );

    const configPath = path.join(ROOT, "_config.yml");
    const nojekyllAbsent = !fs.existsSync(path.join(ROOT, ".nojekyll"));
    const configText = fs.existsSync(configPath) ? fs.readFileSync(configPath, "utf8") : "";
    const configExcludes = parseConfigExcludes(configText);
    const excludeSet = new Set(configExcludes.map((entry) => entry.replace(/^\.\//, "").replace(/\/+$/, "")));
    const trackedTopLevel = new Set(
      execFileSync("git", ["ls-files", "-z"], { cwd: ROOT, encoding: "utf8" })
        .split("\0")
        .filter(Boolean)
        .map((rel) => rel.split("/")[0])
    );
    const requiredExcludes = [...trackedTopLevel]
      .filter((entry) => !SITE_ALLOWLIST.has(entry) && !entry.startsWith(".") && !entry.startsWith("_"))
      .sort();
    const missingExcludes = requiredExcludes.filter((entry) => !excludeSet.has(entry));
    const configOk = nojekyllAbsent && missingExcludes.length === 0;
    record(
      "_config.yml excludes all non-site paths",
      configOk,
      !nojekyllAbsent
        ? ".nojekyll still present"
        : configOk
          ? `covers all ${requiredExcludes.length} non-site paths (${requiredExcludes.join(", ")})`
          : `missing from exclude: ${missingExcludes.join(", ")}`
    );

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
        label: "privacy desktop dark",
        route: "/privacy.html",
        viewport: { width: 1440, height: 900 },
        colorScheme: "dark",
        screenshotPath: path.join(VERIFY_DIR, "privacy-desktop-dark.png"),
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

      const expectedSuffix = runCfg.colorScheme === "dark" ? "-dark.svg" : "-light.svg";
      const allMatchTheme = data.dom.imgs.length > 0 && data.dom.imgs.every((i) => i.src.endsWith(expectedSuffix));
      record(
        `${runCfg.label}: theme SVG switch`,
        allMatchTheme,
        data.dom.imgs.map((i) => path.basename(new URL(i.src).pathname)).join(", ")
      );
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

      const hasLiquid = /\{\{|\{%/.test(data.rawHtml);
      record(`${route}: no Liquid markers`, !hasLiquid, hasLiquid ? "found {{ or {%" : "clean");

      const landmarksOk = data.dom.h1Count === 1 && data.dom.hasHeader && data.dom.hasMain && data.dom.hasFooter;
      record(
        `${route}: landmarks & single h1`,
        landmarksOk,
        `h1=${data.dom.h1Count}, header=${data.dom.hasHeader}, main=${data.dom.hasMain}, footer=${data.dom.hasFooter}`
      );

      const missingAlt = data.dom.imgs.filter((i) => i.alt === null);
      const unnamedLinkedImgs = data.dom.imgs.filter(
        (i) => i.inLink && (i.alt || "").trim() === "" && i.linkAriaLabel === "" && i.linkText === ""
      );
      record(
        `${route}: img alt & linked-img accessible name`,
        missingAlt.length === 0 && unnamedLinkedImgs.length === 0,
        missingAlt.length || unnamedLinkedImgs.length
          ? [
              missingAlt.length ? `${missingAlt.length} missing alt` : "",
              unnamedLinkedImgs.length ? `${unnamedLinkedImgs.length} linked img without alt or link aria-label` : "",
            ]
              .filter(Boolean)
              .join("; ")
          : `${data.dom.imgs.length} images valid`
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

      const addrMatch = findAddressMatch(data.rawHtml);
      record(
        `${route}: no street address or ZIP`,
        !addrMatch,
        addrMatch ? `matched: ${addrMatch}` : "clean (Columbus, OH only)"
      );

      const openCherryLoaded = data.dom.fontsLoaded.includes("Open Cherry");
      record(
        `${route}: Open Cherry font loaded`,
        openCherryLoaded,
        openCherryLoaded ? "loaded" : `loaded fonts: ${data.dom.fontsLoaded.join(", ") || "none"}`
      );

      // Head metadata & asset checks (canonical, og:url, icons, og:image, twitter:image)
      const expectedRouteUrl = `${SITE_ORIGIN}${route}`;
      const { icons, ogImages, ogImageWidths, ogImageHeights, twitterImages, canonicals, ogUrls } = data.dom.head;
      const canonicalOk = canonicals.length === 1 && canonicals[0] === expectedRouteUrl;
      const ogUrlOk = ogUrls.length === 1 && ogUrls[0] === expectedRouteUrl;
      record(
        `${route}: canonical & og:url`,
        canonicalOk && ogUrlOk,
        canonicalOk && ogUrlOk
          ? expectedRouteUrl
          : `canonical=${JSON.stringify(canonicals)} og:url=${JSON.stringify(ogUrls)} expected=${expectedRouteUrl}`
      );

      const socialImages = [...ogImages, ...twitterImages];
      const socialUrlsOk =
        ogImages.length > 0 &&
        twitterImages.length > 0 &&
        socialImages.every((item) => item.content.startsWith(`${SITE_ORIGIN}/`));
      record(
        `${route}: OG/Twitter image URLs absolute`,
        socialUrlsOk,
        socialUrlsOk
          ? [...new Set(socialImages.map((i) => i.content))].join(", ")
          : `og=${JSON.stringify(ogImages)} twitter=${JSON.stringify(twitterImages)}`
      );

      let ogDimsOk = false;
      let ogDimsDetail = "";
      if (
        ogImages.length === 0 ||
        ogImageWidths.length !== 1 ||
        ogImageHeights.length !== 1 ||
        !/^\d+$/.test(ogImageWidths[0]) ||
        !/^\d+$/.test(ogImageHeights[0])
      ) {
        ogDimsDetail = `width=${JSON.stringify(ogImageWidths)} height=${JSON.stringify(ogImageHeights)}`;
      } else {
        const declaredW = Number(ogImageWidths[0]);
        const declaredH = Number(ogImageHeights[0]);
        const localOgUrl = mapToLocalUrl(ogImages[0].content, baseUrl);
        if (!localOgUrl) {
          ogDimsDetail = `unmapped og:image ${ogImages[0].content}`;
        } else {
          const ogRes = await fetch(localOgUrl);
          if (ogRes.status !== 200) {
            ogDimsDetail = `HTTP ${ogRes.status} for ${ogImages[0].content}`;
          } else {
            const dims = readPngDimensions(Buffer.from(await ogRes.arrayBuffer()));
            if (!dims) {
              ogDimsDetail = `${ogImages[0].content} is not a valid PNG with IHDR`;
            } else if (dims.width !== declaredW || dims.height !== declaredH) {
              ogDimsDetail = `declared ${declaredW}x${declaredH}, PNG IHDR is ${dims.width}x${dims.height}`;
            } else {
              ogDimsOk = true;
              ogDimsDetail = `${dims.width}x${dims.height} (PNG IHDR matches meta)`;
            }
          }
        }
      }
      record(`${route}: og:image dimensions match PNG`, ogDimsOk, ogDimsDetail);

      const headTargets = [
        ...icons.map((i) => ({ label: `link[rel=${i.rel}]`, url: i.href })),
        ...ogImages.map((i) => ({ label: i.attr, url: i.content })),
        ...twitterImages.map((i) => ({ label: i.attr, url: i.content })),
        ...canonicals.map((u) => ({ label: "link[rel=canonical]", url: u })),
        ...ogUrls.map((u) => ({ label: "meta[property=og:url]", url: u })),
      ];
      const headErrors = [];
      if (icons.length === 0) headErrors.push("no icon links found");
      for (const target of headTargets) {
        const localUrl = mapToLocalUrl(target.url, baseUrl);
        if (!localUrl) {
          headErrors.push(`${target.label}=${target.url} (not on ${SITE_ORIGIN} or relative)`);
          continue;
        }
        const res = await fetch(localUrl);
        if (res.status !== 200) {
          headErrors.push(`${target.label}=${target.url} -> HTTP ${res.status}`);
        }
      }
      record(
        `${route}: head assets resolve`,
        headErrors.length === 0,
        headErrors.length ? headErrors.join("; ") : `${headTargets.length} head URLs -> HTTP 200`
      );
    }

    // Scan tracked and untracked text files outside brand/ for street addresses or 5-digit ZIPs
    const repoFiles = [
      ...new Set(
        execFileSync("git", ["ls-files", "-z", "--cached", "--others", "--exclude-standard"], {
          cwd: ROOT,
          encoding: "utf8",
        })
          .split("\0")
          .filter(Boolean)
      ),
    ];
    let scannedCount = 0;
    const fileHits = [];
    for (const rel of repoFiles) {
      if (rel.startsWith("brand/") || rel === "package-lock.json") continue;
      const ext = path.extname(rel).toLowerCase();
      if (BINARY_EXTS.has(ext)) continue;
      const fullPath = path.join(ROOT, rel);
      if (!fs.existsSync(fullPath)) continue;
      const buf = fs.readFileSync(fullPath);
      if (buf.includes(0)) continue;
      let text = buf.toString("utf8");
      if (ext === ".svg") {
        text = text.replace(/\bd=(?:"[^"]*"|'[^']*')/g, "");
      }
      scannedCount += 1;
      const hit = findAddressMatch(text);
      if (hit) {
        fileHits.push(`${rel} (${hit})`);
      }
    }
    record(
      "tracked & untracked files (outside brand/): no street address or ZIP",
      fileHits.length === 0,
      fileHits.length ? fileHits.join("; ") : `${scannedCount} files clean`
    );

    // Self-test the address matcher
    const selfTest = runAddressMatcherSelfTest();
    record(
      "address matcher self-test",
      selfTest.ok,
      selfTest.ok ? `${selfTest.total} cases passed` : selfTest.failures.join("; ")
    );

    // Scan unpushed commit messages for street addresses or state+ZIP
    const commitRange = hasOriginMain() ? "origin/main..HEAD" : "HEAD";
    const commitMessages = execFileSync("git", ["log", "--format=%B", commitRange], {
      cwd: ROOT,
      encoding: "utf8",
    });
    const commitHit = findAddressMatch(commitMessages, { commitMode: true });
    record(
      "unpushed git commit messages: no street address or state+ZIP",
      !commitHit,
      commitHit ? `matched in ${commitRange}: ${commitHit}` : `clean (${commitRange})`
    );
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

if (process.argv.includes("--self-test")) {
  const selfTest = runAddressMatcherSelfTest();
  record(
    "address matcher self-test",
    selfTest.ok,
    selfTest.ok ? `${selfTest.total} cases passed` : selfTest.failures.join("; ")
  );
  if (!selfTest.ok) {
    process.exitCode = 1;
  }
} else {
  run().catch((err) => {
    console.error("FAIL unexpected error:", err);
    process.exitCode = 1;
  });
}
