import fs from 'node:fs';
import assert from 'node:assert/strict';

// Existing article bodies remain hand-maintained. New editorial source lives in
// data/editorial/new-guides.json; the catalog and category pages are generated.
const base = 'https://gpspl.co.in';
const date = '2026-12-04';
const esc = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const decode = s => String(s).replaceAll('&amp;', '&').replaceAll('&quot;', '"').replaceAll('&#39;', "'").replaceAll('&lt;', '<').replaceAll('&gt;', '>');
const clean = s => decode(s).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
const slugify = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const source = JSON.parse(fs.readFileSync('data/editorial/new-guides.json', 'utf8'));
const updates = JSON.parse(fs.readFileSync('data/editorial/existing-guide-updates.json', 'utf8'));
const mapping = JSON.parse(fs.readFileSync('data/editorial/keyword-map.json', 'utf8'));
for (const [slug, [heading, text, related]] of Object.entries(updates)) {
  const file = 'blog/' + slug + '.html';
  let html = fs.readFileSync(file, 'utf8');
  const service = mapping.find(p => p.informationalUrl === '/blog/' + slug)?.commercialUrl;
  assert(service && html.includes('</main>'), 'Update must have main content and a mapped service');
  const block = `<section id="editorial-procurement-review"><h2>${esc(heading)}</h2><p>${text}</p><p><a href="/blog/${related}">Read the related planning guide</a> · <a data-blog-service href="${service}">Discuss the relevant supply or integration service</a> · <a href="/av-guides">Browse all AV guides</a></p><p><small>Procurement guidance updated <time datetime="${date}">${date}</time> · GPSPL Editorial Team</small></p></section>`;
  if (html.includes('id="editorial-procurement-review"')) html = html.replace(/<section id="editorial-procurement-review">[\s\S]*?<\/section>/, block);
  else if (html.includes('</article>')) html = html.replace('</article>', block + '\n</article>');
  else html = html.replace('</main>', '<div class="container post-content">'+block+'</div>\n</main>');
  if (!/src=["'][^"']*\/analytics\.js/.test(html) && !/googletagmanager\.com\/gtag/.test(html)) {
    html = html.replace('</body>', '<script src="/JS/analytics.js" defer></script>\n</body>');
  }
  html = html.replace(/(<script\b[^>]*type="application\/ld\+json"[^>]*>)([\s\S]*?)(<\/script>)/g, (_,a,b,c) => {
    const data = JSON.parse(b);
    function update(node) { if (!node || typeof node !== 'object') return; if(node['@type']==='Article') node.dateModified=date; for(const value of Object.values(node)) if(typeof value==='object') update(value); }
    update(data); return a+JSON.stringify(data,null,2)+c;
  });
  fs.writeFileSync(file, html);
}
const old = JSON.parse(fs.readFileSync('data/blog.json', 'utf8'));
const shell = fs.readFileSync('resources.html', 'utf8');
const header = shell.slice(shell.indexOf('<div id="header-container"'), shell.indexOf('<main'));
assert(header.includes('</header>'), 'Existing header must be reusable');
const footer = fs.readFileSync('modules/footer.html', 'utf8').split('<div id="gpspl-cookie-banner"')[0];
const cookieMarkup = shell.slice(shell.indexOf('<div id="gpspl-cookie-banner"'), shell.lastIndexOf('<script src="/JS/cookie-consent.js"'));
const categories = ['Corporate AV', 'Professional Audio', 'LED and Video Walls', 'Digital Signage', 'Education', 'Hospitality', 'Healthcare', 'AV Integration', 'AV Technology', 'Procurement and Buying Guides'];
function categoryFor(slug) {
  if (/hospital-healthcare/.test(slug)) return 'Healthcare';
  if (/classroom|podium/.test(slug)) return 'Education';
  if (/signage|commercial-tv|business-tv/.test(slug)) return 'Digital Signage';
  if (/led-wall|video-wall/.test(slug)) return 'LED and Video Walls';
  if (/audio|acoustic|sound-system/.test(slug)) return 'Professional Audio';
  if (/conference|huddle|teams-rooms/.test(slug)) return 'Corporate AV';
  if (/integrators|amc/.test(slug)) return 'Procurement and Buying Guides';
  return 'AV Technology';
}
function page(title, description, path, body, schemas = []) {
  const fullTitle = `${title} | GPSPL`;
  const seoTitle = fullTitle.length > 64 ? `${title.slice(0, 55).replace(/\s+\S*$/, '')} | GPSPL` : fullTitle;
  return `<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(seoTitle)}</title><meta name="description" content="${esc(description)}"><meta name="robots" content="index, follow"><link rel="canonical" href="${base}${path}"><meta property="og:type" content="${schemas.some(x => x['@type'] === 'Article') ? 'article' : 'website'}"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(description)}"><meta property="og:url" content="${base}${path}"><meta property="og:image" content="${base}/assests/images/hero/image.jpg"><meta property="og:site_name" content="Global Peripheral Solution Pvt. Ltd."><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${esc(title)}"><meta name="twitter:description" content="${esc(description)}"><meta name="twitter:image" content="${base}/assests/images/hero/image.jpg"><link rel="alternate" type="application/rss+xml" title="GPSPL AV Guides" href="/av-guides.xml"><link rel="stylesheet" href="/css/base.css"><link rel="stylesheet" href="/css/blog.css"><link rel="stylesheet" href="/css/home-hero-fix.css"><link rel="stylesheet" href="/css/editorial.css"><link rel="stylesheet" href="/css/cookie-consent.css"><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"><script src="/JS/site-config.js" defer></script><script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org','@graph':schemas}).replaceAll('<','\\u003c')}</script></head><body class="service-detail-template">${header}<main>${body}</main><div id="footer-container">${footer}</div>${cookieMarkup}<script src="/JS/cookie-consent.js" defer></script><script src="/JS/analytics.js" defer></script><script src="/JS/main.js" defer></script><script src="/JS/editorial-filter.js" defer></script></body></html>`;
}
function crumbs(items) { return {'@type':'BreadcrumbList',itemListElement:items.map(([name,path],i)=>({'@type':'ListItem',position:i+1,name,item:base+path}))}; }
let catalog = fs.readdirSync('blog').filter(f=>f.endsWith('.html') && !source.some(p=>p.slug+'.html'===f)).map(f=>{
  const slug=f.slice(0,-5), h=fs.readFileSync('blog/'+f,'utf8'), meta=old.find(p=>p.slug===slug)||{};
  return {slug,title:clean(h.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/)?.[1]||meta.title||slug),description:decode(h.match(/name="description"\s+content="([^"]*)/)?.[1]||meta.excerpt||''),category:categoryFor(slug),date:meta.date||h.match(/"datePublished"\s*:\s*"([^"]+)"/)?.[1]||null};
});
catalog.push(...source.map(p=>({...p,date:p.date||date})));
catalog.sort((a,b)=>(b.date||'').localeCompare(a.date||'') || a.title.localeCompare(b.title));
for(const p of source) {
  const related = catalog.filter(x=>x.slug!==p.slug && x.category===p.category).slice(0,3);
  if(related.length<2) related.push(...catalog.filter(x=>x.slug!==p.slug&&!related.includes(x)).slice(0,2-related.length));
  const path='/blog/'+p.slug, cat='/blog-category/'+slugify(p.category);
  const body=`<section class="post-hero"><div class="container"><div class="post-hero-inner"><nav class="post-breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/av-guides">AV guides</a> / <a href="${cat}">${esc(p.category)}</a></nav><h1>${esc(p.title)}</h1><p class="post-hero-excerpt">${esc(p.description)}</p><p>GPSPL Editorial Team · Published <time datetime="${p.date||date}">${p.date||date}</time></p></div></div></section><section class="blog-section"><div class="container"><div class="post-layout"><article class="post-content">${p.sections.map(([heading,text],i)=>`<h2 id="section-${i+1}">${esc(heading)}</h2><p>${text}</p>`).join('\n')}<h2>Procurement checklist</h2><ul>${p.checklist.map(s=>`<li>${esc(s)}</li>`).join('')}</ul><h2>Discuss your requirement with GPSPL</h2><p>For ${esc(p.category.toLowerCase())} requirements, review our <a data-blog-service href="/${p.service}">relevant supply and integration service</a>. Share the site location, intended use, quantities and any existing equipment. GPSPL scopes single-item supply, room upgrades and complete AV projects; installation and support coverage outside Delhi NCR are confirmed for the specific project.</p><p><a href="tel:+918920830377">Call +91 89208 30377</a> · <a href="https://wa.me/918920830377?text=${encodeURIComponent('Hello GPSPL, I read '+p.title+'. I would like to discuss my requirement.')}" rel="noopener noreferrer" target="_blank">Discuss on WhatsApp</a> · <a href="mailto:global@gpspl.co.in">Email GPSPL</a></p>${p.references?.length?`<h2>Further technical reading</h2><ul>${p.references.map(([label,url])=>`<li><a href="${esc(url)}">${esc(label)}</a></li>`).join('')}</ul>`:''}<h2>Related guides</h2><ul>${related.map(r=>`<li><a href="/blog/${r.slug}">${esc(r.title)}</a></li>`).join('')}</ul></article><aside class="post-sidebar"><div class="sidebar-card"><h2>In this guide</h2><ol>${p.sections.map(([heading],i)=>`<li><a href="#section-${i+1}">${esc(heading)}</a></li>`).join('')}</ol></div><div class="sidebar-card"><h2>Plan your scope</h2><p>Equipment only, installation or full SITC? Start with the required outcome and ask for an itemised proposal.</p><a data-blog-service href="/${p.service}">Explore the service</a></div></aside></div></div></section>`;
  const schema=[{'@type':'Article',headline:p.title,description:p.description,datePublished:p.date||date,author:{'@type':'Organization',name:'GPSPL Editorial Team'},publisher:{'@type':'Organization',name:'Global Peripheral Solution Pvt. Ltd.',url:base},mainEntityOfPage:base+path,articleSection:p.category},crumbs([['Home','/'],['AV guides','/av-guides'],[p.category,cat],[p.title,path]])];
  fs.writeFileSync('blog/'+p.slug+'.html',page(p.title,p.description,path,body,schema));
}
fs.mkdirSync('blog-category',{recursive:true});
const nav=categories.map(c=>`<a href="/blog-category/${slugify(c)}">${esc(c)}</a>`).join('');
function listing(items,title,description,path) {
 const cards=items.map(p=>`<a class="blog-card" data-guide-card data-search="${esc(p.title+' '+p.category+' '+p.description)}" href="/blog/${p.slug}"><div class="blog-card-body"><span>${esc(p.category)}</span><h2>${esc(p.title)}</h2><p>${esc(p.description)}</p><span>Read guide →</span></div></a>`).join('\n');
 return page(title,description,path,`<section class="blog-hero"><div class="container"><nav aria-label="Breadcrumb"><a href="/resources">Resources</a> / <a href="/av-guides">AV guides</a></nav><h1>${esc(title)}</h1><p>${esc(description)}</p></div></section><section class="blog-section"><div class="container"><nav class="guide-categories" aria-label="Guide categories">${nav}</nav><label for="guide-search">Find a guide</label><input id="guide-search" type="search" placeholder="Search topics, equipment or applications" aria-controls="guide-results"><p id="guide-count" role="status">${items.length} guides</p><div id="guide-results" class="blog-grid">${cards}</div><p><a href="/av-guides.xml">Subscribe to the RSS feed</a></p></div></section>`,[crumbs([['Home','/'],[title,path]]),{'@type':'CollectionPage',name:title,url:base+path}]);
}
fs.writeFileSync('av-guides.html',listing(catalog,'AV Buying and Integration Guides','Browse practical AV planning, equipment comparisons and procurement guides for offices, education, hospitality, healthcare and commercial spaces.','/av-guides'));
for(const category of categories) fs.writeFileSync('blog-category/'+slugify(category)+'.html',listing(catalog.filter(p=>p.category===category),category+' AV Planning Guides','Explore '+category.toLowerCase()+' planning and buying guides. Compare requirements, scope and operational responsibilities before requesting a quotation.','/blog-category/'+slugify(category)));
fs.writeFileSync('av-guides.xml',`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>GPSPL AV Guides</title><link>${base}/av-guides</link><description>AV planning and buying guides</description>${catalog.map(p=>`<item><title>${esc(p.title)}</title><link>${base}/blog/${p.slug}</link><guid>${base}/blog/${p.slug}</guid><description>${esc(p.description)}</description>${p.date?`<pubDate>${new Date(p.date+'T00:00:00+05:30').toUTCString()}</pubDate>`:''}</item>`).join('')}</channel></rss>`);
fs.writeFileSync('data/editorial/catalog.json',JSON.stringify(catalog.map(({sections,checklist,references,...p})=>p),null,2)+'\n');
// Keep the legacy metadata feed usable without replacing its existing entries.
for (const p of source) {
  const entry={slug:p.slug,title:p.title,excerpt:p.description,category:p.category,categoryColor:'#b93822',date:p.date||date,author:'GPSPL Editorial Team',readTime:Math.max(1,Math.ceil(p.sections.map(x=>x[1]).join(' ').split(/\s+/).length/200))+' min read',tags:[p.category]};
  const index=old.findIndex(x=>x.slug===p.slug); if(index<0) old.push(entry); else old[index]=entry;
}
fs.writeFileSync('data/blog.json',JSON.stringify(old,null,2)+'\n');
const generated=['/av-guides',...categories.map(c=>'/blog-category/'+slugify(c)),...source.map(p=>'/blog/'+p.slug)];
let sitemap=fs.readFileSync('sitemap.xml','utf8');
for(const path of generated) if(!sitemap.includes('<loc>'+base+path+'</loc>')) sitemap=sitemap.replace('</urlset>',`  <url><loc>${base}${path}</loc></url>\n</urlset>`);
fs.writeFileSync('sitemap.xml',sitemap);
let redirects=fs.readFileSync('_redirects','utf8');
for(const path of generated) if(!redirects.includes(path+' '+path+'.html 200')) redirects=redirects.replace('/* /404.html 404',`${path}.html ${path} 301!\n${path} ${path}.html 200\n/* /404.html 404`);
fs.writeFileSync('_redirects',redirects);
console.log(`Built ${source.length} original articles, ${catalog.length}-article catalog, ${categories.length} categories and RSS.`);
