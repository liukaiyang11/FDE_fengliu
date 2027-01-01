#!/usr/bin/env node
/**
 * Runtime Playwright Smoke Test for FDE_fengliu static build (dist/).
 * Verifies all pages on Desktop (1440x900) & Mobile (390x844):
 * - HTTP 200, non-empty <title>, Umami coverage
 * - 0 console.error, 0 pageerror, 0 failed local requests, 0 broken images
 * - 0 desktop & mobile horizontal overflow
 * - Core interactions: theme toggle, ⌘K search, AI companion drawer, glossary filter, FDE-07 tools
 *
 * Usage:
 *   NODE_PATH=/tmp/pw-smoke/node_modules node scripts/smoke_test.mjs [distDir]
 */

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright-core');

const DIST_DIR = path.resolve(process.argv[2] || 'dist');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.json': 'application/json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.woff2': 'font/woff2',
};

function findChromeExecutable() {
  const candidates = [
    process.env.CHROME_PATH,
    process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
  ].filter(Boolean);
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

function collectHtmlRoutes(dir, base = '') {
  const routes = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    const rel = path.posix.join(base, entry.name);
    if (entry.isDirectory()) {
      routes.push(...collectHtmlRoutes(full, rel));
    } else if (entry.name.endsWith('.html')) {
      routes.push(entry.name === 'index.html' ? (base ? `/${base}/` : '/') : `/${rel}`);
    }
  }
  return routes.sort();
}

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
      let filePath = path.join(DIST_DIR, urlPath);
      if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
        filePath = path.join(filePath, 'index.html');
      }
      if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

async function checkOverflow(page) {
  return page.evaluate(() => ({
    clientWidth: document.documentElement.clientWidth,
    scrollWidth: document.documentElement.scrollWidth,
    overflowPx: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  }));
}

async function main() {
  if (!fs.existsSync(DIST_DIR)) {
    console.error(`ERROR: dist directory not found: ${DIST_DIR}`);
    process.exit(1);
  }

  const routes = collectHtmlRoutes(DIST_DIR);
  const { server, baseUrl } = await startServer();
  const executablePath = findChromeExecutable();
  const browser = await chromium.launch({
    ...(executablePath ? { executablePath } : {}),
    headless: true,
    args: ['--no-sandbox', '--disable-gpu'],
  });

  const failures = [];
  const blockExternal = (route) => {
    const url = route.request().url();
    if (url.startsWith(baseUrl) || url.startsWith('data:') || url.startsWith('blob:')) {
      route.continue();
    } else {
      route.abort();
    }
  };

  const ctxDesktop = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const ctxMobile = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await ctxDesktop.route('**/*', blockExternal);
  await ctxMobile.route('**/*', blockExternal);

  const dPage = await ctxDesktop.newPage();
  const mPage = await ctxMobile.newPage();

  for (const r of routes) {
    const consoleErrors = [];
    const pageErrors = [];
    const failedLocalReqs = [];

    const onConsole = (msg) => {
      if (msg.type() === 'error') {
        const txt = msg.text();
        if (!txt.includes('ERR_FAILED') && !txt.includes('cloud.umami.is')) {
          consoleErrors.push(txt);
        }
      }
    };
    const onPageError = (err) => pageErrors.push(err.message);
    const onReqFailed = (req) => {
      if (req.url().startsWith(baseUrl)) {
        failedLocalReqs.push(`${req.url().replace(baseUrl, '')} (${req.failure()?.errorText})`);
      }
    };
    const onResponse = (res) => {
      if (res.url().startsWith(baseUrl) && res.status() >= 400) {
        failedLocalReqs.push(`${res.url().replace(baseUrl, '')} (HTTP ${res.status()})`);
      }
    };

    dPage.on('console', onConsole);
    dPage.on('pageerror', onPageError);
    dPage.on('requestfailed', onReqFailed);
    dPage.on('response', onResponse);

    const resp = await dPage.goto(`${baseUrl}${r}`, { waitUntil: 'load', timeout: 30000 });
    await dPage.waitForTimeout(80);
    const dOv = await checkOverflow(dPage);
    const meta = await dPage.evaluate(() => ({
      title: (document.title || '').trim(),
      hasUmami: !!document.querySelector('script[src*="umami"]'),
      brokenImgs: Array.from(document.querySelectorAll('img'))
        .filter((img) => !img.complete || img.naturalWidth === 0)
        .map((img) => img.getAttribute('src')),
    }));

    dPage.off('console', onConsole);
    dPage.off('pageerror', onPageError);
    dPage.off('requestfailed', onReqFailed);
    dPage.off('response', onResponse);

    const mPageErrors = [];
    const onMErr = (err) => mPageErrors.push(err.message);
    mPage.on('pageerror', onMErr);
    await mPage.goto(`${baseUrl}${r}`, { waitUntil: 'load', timeout: 30000 });
    await mPage.waitForTimeout(80);
    const mOv = await checkOverflow(mPage);
    mPage.off('pageerror', onMErr);

    if ((resp?.status() || 0) !== 200) failures.push(`${r}: HTTP ${resp?.status()}`);
    if (!meta.title) failures.push(`${r}: missing <title>`);
    if (!meta.hasUmami) failures.push(`${r}: missing Umami script`);
    if (meta.brokenImgs.length) failures.push(`${r}: broken images ${meta.brokenImgs.join(', ')}`);
    if (consoleErrors.length) failures.push(`${r}: console.error -> ${consoleErrors.join(' | ')}`);
    if (pageErrors.length || mPageErrors.length) failures.push(`${r}: pageerror -> ${[...pageErrors, ...mPageErrors].join(' | ')}`);
    if (failedLocalReqs.length) failures.push(`${r}: failed local reqs -> ${failedLocalReqs.join(', ')}`);
    if (dOv.overflowPx > 2) failures.push(`${r}: desktop horizontal overflow +${dOv.overflowPx}px`);
    if (mOv.overflowPx > 2) failures.push(`${r}: mobile horizontal overflow +${mOv.overflowPx}px`);
  }

  // Core interactive smoke checks
  const interErrs = [];
  dPage.on('pageerror', (e) => interErrs.push(e.message));

  // 1. Homepage: theme toggle + ⌘K search + Umami event hook
  await dPage.goto(`${baseUrl}/`, { waitUntil: 'load' });
  await dPage.evaluate(() => {
    window.__trackedEvents = [];
    window.umami = { track: (name, data) => window.__trackedEvents.push({ name, data }) };
  });
  const themeBefore = await dPage.evaluate(() => document.documentElement.getAttribute('data-theme') || 'light');
  await dPage.locator('#fl-theme-btn').click();
  const themeAfter = await dPage.evaluate(() => document.documentElement.getAttribute('data-theme') || 'light');
  if (themeBefore === themeAfter) failures.push('interaction: theme toggle did not change data-theme');
  await dPage.locator('#fl-theme-btn').click();

  await dPage.locator('#fl-open-search').click();
  await dPage.locator('#fl-s-input').fill('Ontology');
  await dPage.waitForTimeout(100);
  const searchHits = await dPage.locator('#fl-s-list .fl-s-item').count();
  if (searchHits === 0) failures.push('interaction: ⌘K search returned 0 hits for "Ontology"');
  const homeEvents = await dPage.evaluate(() => window.__trackedEvents.map((e) => e.name));
  if (!homeEvents.includes('search_open')) failures.push('telemetry: search_open event not fired');

  // 2. Article: AI companion drawer + telemetry
  await dPage.goto(`${baseUrl}/01-why-fde/`, { waitUntil: 'load' });
  await dPage.evaluate(() => {
    window.__trackedEvents = [];
    window.umami = { track: (name, data) => window.__trackedEvents.push({ name, data }) };
  });
  await dPage.locator('#fl-ai-btn').click();
  const aiOpen = await dPage.locator('#fl-ai-dd.open').count();
  if (!aiOpen) failures.push('interaction: AI companion drawer did not open on /01-why-fde/');
  const aiEvents = await dPage.evaluate(() => window.__trackedEvents.map((e) => e.name));
  if (!aiEvents.includes('ai_companion_open')) failures.push('telemetry: ai_companion_open event not fired');

  // 3. Glossary filter
  await dPage.goto(`${baseUrl}/glossary/`, { waitUntil: 'load' });
  const gBefore = await dPage.locator('.g-item:visible').count();
  await dPage.locator('.g-filter').first().fill('Ontology');
  await dPage.waitForTimeout(100);
  const gAfter = await dPage.locator('.g-item:visible').count();
  if (!(gAfter > 0 && gAfter < gBefore)) failures.push(`interaction: glossary filter failed (${gBefore} -> ${gAfter})`);

  // 4. FDE-07 Tools tabs
  await dPage.goto(`${baseUrl}/07-delivery-governance-scale/tools.html`, { waitUntil: 'load' });
  const tabCount = await dPage.locator('button[data-tab], .tab-btn, nav button').count();
  if (tabCount === 0) failures.push('interaction: no interactive tabs found on FDE-07 tools');

  if (interErrs.length) failures.push(`interaction pageerrors: ${interErrs.join(' | ')}`);

  await browser.close();
  server.close();

  if (failures.length) {
    console.error(`Playwright smoke test FAILED (${failures.length} issues across ${routes.length} pages):`);
    for (const f of failures) console.error('  - ' + f);
    process.exit(1);
  }
  console.log(
    `Playwright smoke test PASSED: ${routes.length} pages | 0 errors | 0 desktop/mobile overflows | Umami 100% | telemetry & core interactions OK`
  );
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
