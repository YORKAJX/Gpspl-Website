# GPSPL Website — Baseline Technical SEO, GEO & Lead Conversion Audit

**Audit Date:** 2026-12-05  
**Website:** https://gpspl.co.in  
**Repository:** `c:\shared folder\Gpspl-Website` (`YORKAJX/Gpspl-Website`, branch `master`)  
**Hosting & Deployment:** Netlify (`netlify.toml` -> `publish = "."`, `command = "npm run build"`, `functions = "netlify/functions"`, `pretty_urls = false`)

---

## 1. Architecture & Inventory
- **Technology Stack:** Static HTML5 + CSS3 + Vanilla JavaScript (zero heavy frontend frameworks, fast static delivery via Netlify CDN + Netlify Serverless Functions).
- **Page Inventory:**
  - **70 root HTML pages** (including homepage, 20+ commercial service pages, regional landing pages for Delhi NCR / Gurgaon / Noida / Mumbai / Bangalore / Hyderabad, OEM product pages, industry hubs, `faq.html`, `contact.html`, `404.html`, `thank-you.html`, `brand-detail.html`).
  - **27 editorial guides** under `blog/*.html` indexed via `data/blog.json`.
  - **98 URLs** registered in `sitemap.xml`.
- **Netlify Serverless Functions (`netlify/functions/`):**
  - `submit-enquiry.js` (Resend email delivery to `global@gpspl.co.in`, rate-limiting, disposable domain & spam filtering, CORS protection).
  - `boq-lead-email.js`, `career-lead-email.js`, `google-reviews.js`.

## 2. Technical SEO Baseline
Ran `tools/screaming_frog_audit.py` and `tools/validate_all_schemas.py` across 100 public HTML pages:
- **Broken Internal Links (4xx):** 0
- **Broken Internal Images:** 0
- **Legacy `.html` Internal Link Hops:** 0
- **Canonical Tag Issues:** 0
- **Robots Directive Issues:** 0 (`robots.txt` allows `/`, disallows `/tmp/`, declares `https://gpspl.co.in/sitemap.xml`)
- **Title & Meta Description Issues / Duplicates:** 0
- **H1 Hierarchy & Duplicate H1 Issues:** 0
- **Images Missing ALT / Dimensions / Hero Lazy-Load:** 0
- **Open Graph / Twitter Card Issues:** 0
- **JS Build Validation (`npm run build`, `npm run check:js`):** Passing (0 syntax errors).

## 3. Identified Gaps & High-Value Opportunities
1. **No Daily Autonomous Scheduler:** `.github/workflows/` was empty. There was no daily 2:00 PM IST (`30 8 * * *`) workflow to audit, improve, validate, deploy, and report.
2. **GEO (Generative Engine Optimization) Coverage Gap:**
   - **47 root HTML pages** lack `FAQPage` JSON-LD schema and concise, AI-citable Q&A sections answering real buyer questions (e.g., room scheduling systems, digital signage vs LED video walls, religious institution acoustic PA, boardroom automation, hospital AV, AMC SLAs).
   - Even `faq.html` lacked `FAQPage` JSON-LD structured data!
3. **Conversion & Lead Attribution Audit:**
   - All 67 public root pages include WhatsApp (`wa.me/918920830377`) links.
   - 8 hub/utility pages (including `industries.html`, `case-studies.html`, `featured-projects.html`, `resources.html`, `technology-partners.html`, `downloads.html`) lack an inline `<form>` and rely on navigation CTAs; commercial hubs should ensure visible Request Quote / Consultation CTAs.
   - GA4 (`G-DWG4ZQNV0W` in `JS/site-config.js`) and Google Search Console meta tag (`9jzmy1pvNrd9mbPeeJ_pVPu6Ov-NiYixFnBzbPM8yMU`) are deployed, but automated API reporting requires GitHub/Netlify credentials (documented in `seo-engine/ANALYTICS-GSC-SETUP.md`).
4. **Local SEO & NAP Consistency:**
   - Need continuous automated verification that all service and regional pages consistently display GPSPL's verified Nehru Place address, `+91 89208 30377`, and `global@gpspl.co.in` without inventing fake branch addresses.
