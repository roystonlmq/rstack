const { chromium } = require("playwright-core");
const fs = require("node:fs");
const path = require("node:path");

const [page, outDir] = process.argv.slice(2);

const SECRET_PATTERNS = [
  ["anthropic key", /sk-an[t]-[A-Za-z0-9_-]{20,}/],
  ["openai key", /\bsk-(?:proj-)?[A-Za-z0-9]{32,}/],
  ["chat app token", /\bxo[x][abprs]-[A-Za-z0-9-]{10,}/],
  ["github token", /\bgh[pousr]_[A-Za-z0-9]{30,}/],
  ["aws key", /\bAKIA[0-9A-Z]{16}\b/],
  ["private key", /-----BEGIN [A-Z ]*PRIVATE KEY-----/],
  ["bearer token", /Bearer\s+[A-Za-z0-9._~+/-]{24,}/],
  ["assigned secret", /\b(?:api[_-]?key|secret|token|password|passwd)\b["']?\s*[:=]\s*["'][^"'\s]{12,}["']/i],
];
const HEX32 = /(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])/gi;

function scanSecrets(html) {
  const text = html.replace(/data:[^"')\s]+/g, "");
  const secrets = SECRET_PATTERNS.filter(([, re]) => re.test(text)).map(([name]) => name);
  const hex32 = [...new Set(text.match(HEX32) || [])].map((h) => `${h.slice(0, 6)}…`);
  return { secrets, hex32 };
}

async function inspect(browser, width, colorScheme) {
  const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme });
  const tab = await context.newPage();
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  await tab.goto(`file://${path.resolve(page)}`, { waitUntil: "load" });
  await tab.evaluate(() =>
    Promise.all(
      [...document.images].map((img) => {
        img.loading = "eager";
        return img.complete ? null : new Promise((done) => { img.onload = img.onerror = done; setTimeout(done, 5000); });
      }),
    ),
  );
  await tab.waitForTimeout(600);
  const stats = await tab.evaluate(() => {
    const vw = window.innerWidth;
    const scrollsInside = (el) => {
      for (let p = el.parentElement; p; p = p.parentElement) {
        const o = getComputedStyle(p).overflowX;
        if (o === "auto" || o === "scroll" || o === "hidden") return true;
      }
      return false;
    };
    const wide = [...document.body.querySelectorAll("*")]
      .filter((el) => el.getBoundingClientRect().right > vw + 1 && !scrollsInside(el))
      .slice(0, 5)
      .map((el) => `${el.tagName.toLowerCase()}${el.className && typeof el.className === "string" ? "." + el.className.split(" ")[0] : ""}`);
    const bg = (el) => getComputedStyle(el).backgroundColor;
    const transparent = (c) => c === "rgba(0, 0, 0, 0)" || c === "transparent";
    return {
      broken: [...document.images].filter((i) => !i.complete || !i.naturalWidth).map((i) => i.alt || i.src.slice(0, 60)),
      images: document.images.length,
      height: document.body.scrollHeight,
      overflowX: document.documentElement.scrollWidth > vw,
      wide,
      background: transparent(bg(document.body)) ? bg(document.documentElement) : bg(document.body),
    };
  });
  return { tab, context, stats: { ...stats, errors } };
}

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const desktop = await inspect(browser, 1280, "light");
  await desktop.tab.screenshot({ path: path.join(outDir, "check-top.png") });
  await desktop.tab.screenshot({ path: path.join(outDir, "check-full.png"), fullPage: true });
  const phone = await inspect(browser, 390, "light");
  await phone.tab.screenshot({ path: path.join(outDir, "check-390.png"), fullPage: true });
  const darkOs = await inspect(browser, 1280, "dark");
  await darkOs.tab.screenshot({ path: path.join(outDir, "check-dark-os-top.png") });
  await browser.close();

  const { secrets, hex32 } = scanSecrets(fs.readFileSync(page, "utf8"));
  const noBackground = desktop.stats.background === "rgba(0, 0, 0, 0)" || desktop.stats.background === "transparent";
  const result = {
    images: desktop.stats.images,
    broken: [...new Set([...desktop.stats.broken, ...phone.stats.broken])],
    errors: [...new Set([...desktop.stats.errors, ...phone.stats.errors])],
    overflowX: desktop.stats.overflowX || phone.stats.overflowX,
    overflow390: phone.stats.overflowX,
    overflow1280: desktop.stats.overflowX,
    wide390: phone.stats.wide,
    height1280: desktop.stats.height,
    height390: phone.stats.height,
    background: desktop.stats.background,
    backgroundOnDarkOs: darkOs.stats.background,
    secrets,
    hex32ToReview: hex32,
  };
  console.log(JSON.stringify(result));
  const failed = result.broken.length || result.errors.length || result.overflowX || noBackground || secrets.length;
  process.exit(failed ? 1 : 0);
})().catch((e) => {
  console.error(e.message);
  process.exit(2);
});
