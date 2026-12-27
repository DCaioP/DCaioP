// Contact sheet of the animated SVGs: one row per file, one column per instant, on both GitHub themes.
//
//   node scripts/preview.mjs out.png 0,0.5,1,2 assets/icons/*.svg
//   WIDTH=440 REDUCED=1 node scripts/preview.mjs ...
//
// Playwright is borrowed from the studio, set STUDIO if it lives elsewhere.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const STUDIO = process.env.STUDIO ?? path.join(os.homedir(), 'programing/kromos-group/studio');
const { chromium } = createRequire(path.join(STUDIO, 'package.json'))('playwright');
const [out, instants, ...files] = process.argv.slice(2);
const times = instants.split(',').map(Number);
const width = Number(process.env.WIDTH ?? 128);

const browser = await chromium.launch();
const page = await browser.newPage({ reducedMotion: process.env.REDUCED ? 'reduce' : 'no-preference' });
// an iframe per cell, so ids of different files never meet
const cell = (svg) => {
  const [, w, h] = svg.match(/width="([\d.]+)" height="([\d.]+)"/).map(Number);
  const doc = `<style>body{margin:0}svg{width:${width}px;height:auto;display:block}</style>${svg}`;
  return `<iframe width="${width}" height="${Math.ceil(width * h / w)}" srcdoc="${doc.replaceAll('&', '&amp;').replaceAll('"', '&quot;')}"></iframe>`;
};
const row = (f) => `<div>${times.map(() => cell(fs.readFileSync(f, 'utf8'))).join('')}</div>`;
const theme = (bg) => `<section style="background:${bg}">${files.map(row).join('')}</section>`;
await page.setContent(`<style>body{margin:0;display:inline-block}section{padding:12px}div{display:flex;gap:12px;margin:6px 0}iframe{border:0}</style>
  ${process.env.THEME === 'dark' ? '' : theme('#ffffff')}${theme('#0d1117')}`, { waitUntil: 'load' });
const frames = page.frames().slice(1);
await Promise.all(frames.map((f, i) => f.evaluate((t) => {
  const svg = document.querySelector('svg');
  svg.pauseAnimations();
  svg.setCurrentTime(t);
}, times[i % times.length])));
await page.locator('body').screenshot({ path: out });
await browser.close();
console.log(out);
