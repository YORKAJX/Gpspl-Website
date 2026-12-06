import fs from 'node:fs';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
const brands = JSON.parse(fs.readFileSync('data/cms/brands.json', 'utf8')).items;
const routes = fs.readFileSync('_redirects', 'utf8');
const sitemap = fs.readFileSync('sitemap.xml', 'utf8');
assert(routes.includes('/index.html / 301!'), 'Homepage redirect must override the real file');
assert(!sitemap.includes('<loc>https://gpspl.co.in/brand-detail</loc>'), 'Generic rendered duplicate must not be in sitemap');
const snapshots = [];
for (const brand of brands) {
  const path = `/brands/${brand.slug}`, file = `brands/${brand.slug}.html`;
  const html = fs.readFileSync(file, 'utf8');
  snapshots.push([file, html]);
  assert.equal((html.match(/rel="canonical"/g) || []).length, 1);
  assert(html.includes(`rel="canonical" href="https://gpspl.co.in${path}"`));
  assert(html.includes(`data-brand-slug="${brand.slug}"`));
  assert(html.includes(brand.summary.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')));
  assert(!html.includes('Loading brand information'), `${file} must render without JS`);
  assert.equal((html.match(/<h1\b/g) || []).length, 1);
  assert(!/(?:src|href)="(?:JS|css)\//.test(html), 'Nested assets must be root relative');
  for (const match of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
    assert.equal(JSON.parse(match[1]).url, `https://gpspl.co.in${path}`);
  }
  const redirect = `/brand-detail brand=${brand.slug} ${path} 301!`;
  assert(routes.indexOf(redirect) >= 0 && routes.indexOf(redirect) < routes.indexOf('/brand-detail /brand-detail.html 200'));
  assert(routes.includes(`${path} ${path}.html 200`));
  assert(sitemap.includes(`<loc>https://gpspl.co.in${path}</loc>`));
  assert(fs.readFileSync('technology-partners.html','utf8').includes(`href="${path}"`), `Missing discovery link ${path}`);
}
snapshots.push(['_redirects',routes],['sitemap.xml',sitemap]);
execFileSync(process.execPath,['scripts/build-brands.mjs']);
for (const [file, before] of snapshots) assert.equal(fs.readFileSync(file,'utf8'), before, `Non-idempotent build: ${file}`);
console.log(`PASS: ${brands.length} pre-rendered brands, canonical/schema agreement, discovery links, routes and repeatable build.`);
