import fs from 'node:fs';

// Publish the existing CMS brand content in the initial HTML, not an empty
// JavaScript shell with the same canonical for every brand.
const brands = JSON.parse(fs.readFileSync('data/cms/brands.json', 'utf8')).items;
const template = fs.readFileSync('brand-detail.html', 'utf8');
const journeys = JSON.parse(fs.readFileSync('data/editorial/brand-solution-paths.json', 'utf8'));
const base = 'https://gpspl.co.in';
const esc = value => String(value || '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
fs.mkdirSync('brands', { recursive: true });
let rules = '# BEGIN GENERATED BRAND ROUTES\n';
for (const b of brands) {
  if (!/^[a-z0-9-]+$/.test(b.slug)) throw new Error('Invalid brand slug');
  const path = `/brands/${b.slug}`, url = base + path;
  const rawTitle = b.seo?.title || `${b.name} Products & Integration | GPSPL`;
  const title = rawTitle.length > 64 ? `${rawTitle.replace(/\s*\|\s*GPSPL.*$/i, '').slice(0, 54).replace(/\s+\S*$/, '')} | GPSPL` : rawTitle;
  const description = b.seo?.description || b.summary;
  let html = template.replace('<body>', `<body data-brand-slug="${b.slug}">`)
    .replace(/(href|src)="(css|JS)\//g, '$1="/$2/')
    .replace(/<title>[\s\S]*?<\/title>/, `<title>${esc(title)}</title>`)
    .replaceAll('https://gpspl.co.in/brand-detail', url);
  const set = (id, value) => {
    const re = new RegExp(`(<([a-z0-9]+)\\b[^>]*\\bid="${id}"[^>]*>)[\\s\\S]*?(<\\/\\2>)`);
    if (!re.test(html)) throw new Error(`Missing template field ${id}`);
    html = html.replace(re, (_, open, tag, close) => open + value + close);
  };
  for (const name of ['description', 'og:description', 'twitter:description']) {
    html = html.replace(new RegExp(`(<meta (?:name|property)="${name}" content=")[^"]*`), (_, open) => open + esc(description));
  }
  for (const name of ['og:title', 'twitter:title']) {
    html = html.replace(new RegExp(`(<meta (?:name|property)="${name}" content=")[^"]*`), (_, open) => open + esc(title));
  }
  set('brandTitle', esc(`${b.name} Products, Pricing, Integration & Support`));
  set('brandBreadcrumb', esc(b.name));
  set('brandSummary', esc(b.summary));
  set('brandStatus', esc(b.authorizedStatus || 'Technology portfolio'));
  set('brandTrustNote', esc(`Product selection, supply, installation planning and support for ${b.name} requirements.`));
  set('brandCategories', b.categories.map(c => `<span>${esc(c)}</span>`).join(''));
  set('brandHeroCategories', b.categories.slice(0, 4).map(c => `<span>${esc(c)}</span>`).join(''));
  set('brandCategoryCopy', esc(`Discuss ${b.name} requirements across ${b.categories.join(', ')}. Share the application, preferred model, quantity, installation location and compatibility requirements so GPSPL can prepare a scope-based quotation.`));
  set('brandUseTitle', esc(`Plan your ${b.name} requirement`));
  set('brandUseCases', b.categories.map((c, i) => `<article><strong>${String(i + 1).padStart(2, '0')}</strong><span>${esc(c)}</span></article>`).join(''));
  set('brandRfqTitle', esc(`Request ${b.name} product guidance and pricing`));
  const links = journeys[b.slug] || [];
  const related = links.map(([slug, label]) => {
    if (!fs.existsSync(`${slug}.html`)) throw new Error(`Missing solution: ${slug}`);
    return `<li><a href="/${slug}">${esc(label)}</a></li>`;
  }).join('');
  html = html.replace('</main>', `<section class="section-padding bg-light" aria-labelledby="brand-solution-heading"><div class="container"><h2 id="brand-solution-heading">Plan ${esc(b.name)} equipment as part of your solution</h2><p>Start with the room, application and required outcome. These pages explain the installation scope and information needed for a quotation.</p><ul>${related}</ul><p>For equipment supply, share the model and quantity. For installation or a turnkey project, include the city, room dimensions, existing equipment and target completion date.</p><a class="btn-primary" href="/contact?solution=${encodeURIComponent(b.name)}">Request ${esc(b.name)} pricing and project scope</a></div></section></main>`);
  html = html.replace(/(<img id="brandLogo" src=")[^"]*" alt="[^"]*"/, `$1${esc(b.logo)}" alt="${esc(b.name)} logo"`);
  html = html.replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/, `<script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org','@type':'WebPage',name:title,description,url,about:{'@type':'Brand',name:b.name}}).replaceAll('<', '\\u003c')}</script>`);
  fs.writeFileSync(`brands/${b.slug}.html`, html);
  // Exact known query variants redirect; unknown/additional parameters retain
  // the legacy renderer rather than routing an invalid slug to a fake page.
  rules += `/brand-detail brand=${b.slug} ${path} 301!\n/brand-detail.html brand=${b.slug} ${path} 301!\n${path}.html ${path} 301!\n${path} ${path}.html 200\n`;
}
rules += '# END GENERATED BRAND ROUTES\n';
let redirects = fs.readFileSync('_redirects', 'utf8').replace(/# BEGIN GENERATED BRAND ROUTES[\s\S]*?# END GENERATED BRAND ROUTES\r?\n\r?\n?/, '');
redirects = redirects.replace('# 4. Root Pages Clean URLs', rules + '\n# 4. Root Pages Clean URLs');
fs.writeFileSync('_redirects', redirects);
let sitemap = fs.readFileSync('sitemap.xml', 'utf8').replace(/\s*<url>\s*<loc>https:\/\/gpspl\.co\.in\/brand-detail<\/loc>[\s\S]*?<\/url>/g, '');
for (const b of brands) {
  const loc = `${base}/brands/${b.slug}`;
  if (!sitemap.includes(`<loc>${loc}</loc>`)) sitemap = sitemap.replace('</urlset>', `  <url><loc>${loc}</loc></url>\n</urlset>`);
}
fs.writeFileSync('sitemap.xml', sitemap);
console.log(`Rendered ${brands.length} brand pages with distinct static canonicals and legacy redirects.`);
