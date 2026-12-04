#!/usr/bin/env python3
"""
GPSPL Autonomous SEO, GEO, Local SEO & Lead Conversion Auditor
Scans all public HTML pages, sitemap.xml, JSON-LD schemas, NAP consistency,
GEO readiness (FAQPage & structured Q&A), and conversion elements.
"""

import glob
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = timezone(timedelta(hours=5, minutes=30))

UTILITY_PAGES = {"404.html", "thank-you.html", "brand-detail.html", "privacy-policy.html", "terms-disclaimer.html"}


def load_sitemap_urls():
    sitemap_path = os.path.join(ROOT_DIR, "sitemap.xml")
    if not os.path.exists(sitemap_path):
        return set()
    tree = ET.parse(sitemap_path)
    root = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = set()
    for loc in root.findall("sm:url/sm:loc", ns):
        if loc.text:
            urls.add(loc.text.strip())
    return urls


def canonical_url_for(rel_path):
    norm = rel_path.replace("\\", "/")
    if norm == "index.html":
        return "https://gpspl.co.in/"
    if norm.endswith(".html"):
        norm = norm[:-5]
    return f"https://gpspl.co.in/{norm}"


def audit_page(rel_path, sitemap_urls):
    full_path = os.path.join(ROOT_DIR, rel_path)
    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()

    lower = html.lower()
    is_utility = os.path.basename(rel_path) in UTILITY_PAGES
    in_sitemap = canonical_url_for(rel_path) in sitemap_urls

    has_faq_schema = '"FAQPage"' in html or "'FAQPage'" in html
    has_service_or_local_schema = any(t in html for t in ('"Service"', '"LocalBusiness"', '"Organization"', '"Article"', '"BlogPosting"', '"Product"'))
    has_h1 = bool(re.search(r"<h1\b", html, re.I))
    h2_count = len(re.findall(r"<h2\b", html, re.I))

    has_whatsapp = "wa.me/918920830377" in lower or "whatsapp" in lower
    has_tel = "tel:" in lower
    has_mailto = "mailto:global@gpspl.co.in" in lower or "mailto:" in lower
    has_form = "<form" in lower
    has_quote_cta = any(k in lower for k in ("request a quote", "request quote", "get quote", "get a quote", "contact", "book a", "consultation"))
    has_analytics = "js/analytics.js" in lower

    # NAP consistency checks
    has_nap_phone = "89208" in html or "26431044" in html
    has_nap_email = "global@gpspl.co.in" in lower
    has_nap_city = any(c in lower for c in ("nehru place", "new delhi", "delhi ncr", "gurugram", "noida", "india"))

    geo_score = 0
    if has_h1: geo_score += 20
    if h2_count >= 2: geo_score += 20
    if has_service_or_local_schema: geo_score += 25
    if has_faq_schema: geo_score += 25
    if has_nap_city: geo_score += 10

    conv_score = 0
    if has_whatsapp: conv_score += 25
    if has_tel: conv_score += 20
    if has_mailto: conv_score += 15
    if has_form or has_quote_cta: conv_score += 25
    if has_analytics: conv_score += 15

    return {
        "file": rel_path.replace("\\", "/"),
        "is_utility": is_utility,
        "in_sitemap": in_sitemap,
        "has_faq_schema": has_faq_schema,
        "has_schema": has_service_or_local_schema,
        "has_h1": has_h1,
        "h2_count": h2_count,
        "has_whatsapp": has_whatsapp,
        "has_tel": has_tel,
        "has_mailto": has_mailto,
        "has_form": has_form,
        "has_analytics": has_analytics,
        "has_nap_phone": has_nap_phone,
        "has_nap_email": has_nap_email,
        "geo_score": geo_score,
        "conversion_score": conv_score,
    }


def run_audit():
    sitemap_urls = load_sitemap_urls()
    root_pages = sorted(glob.glob(os.path.join(ROOT_DIR, "*.html")))
    blog_pages = sorted(glob.glob(os.path.join(ROOT_DIR, "blog", "*.html")))

    results = []
    for abs_path in root_pages + blog_pages:
        rel_path = os.path.relpath(abs_path, ROOT_DIR)
        results.append(audit_page(rel_path, sitemap_urls))

    public_pages = [r for r in results if not r["is_utility"]]
    missing_sitemap = [r["file"] for r in public_pages if not r["in_sitemap"]]
    missing_faq_root = [r["file"] for r in public_pages if "/" not in r["file"] and not r["has_faq_schema"]]
    missing_analytics = [r["file"] for r in public_pages if not r["has_analytics"]]
    low_conversion = [r["file"] for r in public_pages if r["conversion_score"] < 75]

    avg_geo = round(sum(r["geo_score"] for r in public_pages) / max(1, len(public_pages)), 1)
    avg_conv = round(sum(r["conversion_score"] for r in public_pages) / max(1, len(public_pages)), 1)

    snapshot = {
        "generated_at_ist": datetime.now(IST).isoformat(),
        "total_html_scanned": len(results),
        "public_pages_count": len(public_pages),
        "sitemap_urls_count": len(sitemap_urls),
        "avg_geo_score": avg_geo,
        "avg_conversion_score": avg_conv,
        "missing_from_sitemap": missing_sitemap,
        "root_pages_missing_faq_schema": missing_faq_root,
        "pages_missing_analytics_js": missing_analytics,
        "low_conversion_pages": low_conversion,
        "pages": results,
    }

    reports_dir = os.path.join(ROOT_DIR, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    out_path = os.path.join(reports_dir, "audit_snapshot.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)

    print(f"Audited {len(results)} HTML pages ({len(public_pages)} public).")
    print(f"Average GEO Score       : {avg_geo}/100")
    print(f"Average Conversion Score: {avg_conv}/100")
    print(f"Missing from sitemap.xml: {len(missing_sitemap)} -> {missing_sitemap}")
    print(f"Root missing FAQPage    : {len(missing_faq_root)}")
    print(f"Missing analytics.js    : {len(missing_analytics)}")
    print(f"Snapshot saved to       : {out_path}")
    return snapshot


if __name__ == "__main__":
    run_audit()
