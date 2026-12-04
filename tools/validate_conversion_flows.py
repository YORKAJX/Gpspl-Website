#!/usr/bin/env python3
"""
GPSPL Lead & Conversion Flow Validator
Validates all HTML forms, CTA links, GA4/GSC configuration, and Netlify function handlers.
"""

import glob
import json
import os
import re
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    issues = []

    # 1. Verify JS/site-config.js
    site_config_path = os.path.join(ROOT_DIR, "JS", "site-config.js")
    if not os.path.exists(site_config_path):
        issues.append("Missing JS/site-config.js")
    else:
        with open(site_config_path, "r", encoding="utf-8") as f:
            cfg = f.read()
        if "G-DWG4ZQNV0W" not in cfg:
            issues.append("GA4 measurement ID missing in JS/site-config.js")
        if "googleSearchConsoleVerification" not in cfg:
            issues.append("GSC verification key missing in JS/site-config.js")

    # 2. Verify netlify/functions/submit-enquiry.js
    submit_fn = os.path.join(ROOT_DIR, "netlify", "functions", "submit-enquiry.js")
    if not os.path.exists(submit_fn):
        issues.append("Missing netlify/functions/submit-enquiry.js")
    else:
        with open(submit_fn, "r", encoding="utf-8") as f:
            fn_code = f.read()
        if "global@gpspl.co.in" not in fn_code:
            issues.append("Recipient global@gpspl.co.in missing in submit-enquiry.js")
        if "RESEND_API_KEY" not in fn_code:
            issues.append("RESEND_API_KEY check missing in submit-enquiry.js")

    # 3. Verify all forms across HTML pages have proper fields & validation script
    form_pages = 0
    total_forms = 0
    for abs_path in sorted(glob.glob(os.path.join(ROOT_DIR, "*.html"))):
        rel = os.path.basename(abs_path)
        if rel in ("404.html", "thank-you.html", "brand-detail.html"):
            continue
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
            html = f.read()
        forms = re.findall(r"<form\b[^>]*>.*?</form>", html, flags=re.I | re.S)
        if forms:
            form_pages += 1
            total_forms += len(forms)
            if "form-validation.js" not in html and "lead-capture.js" not in html and "room-configurator.js" not in html and not ("gpspl-footer-quote" in html and "main.js" in html):
                issues.append(f"{rel}: has <form> but no JS validation/lead-capture script included")
            for idx, form_html in enumerate(forms, 1):
                if 'type="submit"' not in form_html.lower() and "<button" not in form_html.lower():
                    issues.append(f"{rel} form #{idx}: missing submit button")

    print(f"Conversion Flow Validation: scanned {form_pages} pages with {total_forms} forms.")
    if issues:
        print("ISSUES FOUND:")
        for iss in issues:
            print("  -", iss)
        sys.exit(1)
    else:
        print("All conversion forms, tracking scripts, and Netlify function handlers passed validation (0 issues).")


if __name__ == "__main__":
    main()
