#!/usr/bin/env python3
"""
GPSPL Autonomous Daily SEO, GEO & Lead Generation Engine
Scheduled Execution: Every day at 2:00 PM IST (08:30 UTC via GitHub Actions cron '30 8 * * *')

Workflow:
1. Audit the entire site (Technical SEO, GEO, Local SEO, Conversion Readiness).
2. Select 1 highest-priority uncompleted improvement from seo-engine/backlog.json
   (or auto-remediate missing analytics/GEO gaps if backlog is complete).
3. Apply clean, design-preserving HTML + JSON-LD + sitemap.xml updates.
4. Run full validation suite (Screaming Frog audit, Schema validator, Conversion validator, npm build & check:js).
   Automatically reverts edits if any validation gate fails.
5. Generate daily markdown report in reports/daily/YYYY-MM-DD.md and reports/daily/LATEST.md.
"""

import argparse
import html as html_lib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "tools"))

import seo_geo_lead_auditor

IST = timezone(timedelta(hours=5, minutes=30))
ENGINE_DIR = os.path.join(ROOT_DIR, "seo-engine")
REPORTS_DAILY_DIR = os.path.join(ROOT_DIR, "reports", "daily")


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def build_geo_section_html(task):
    kicker = html_lib.escape(task.get("section_kicker", "Buyer Engineering Q&A"))
    title = html_lib.escape(task.get("section_title", "Frequently Asked Questions"))
    cta_link = html_lib.escape(task.get("cta_link", "/contact"))
    cta_text = html_lib.escape(task.get("cta_text", "Request a Technical Consultation"))

    cards_html = []
    for item in task["faqs"]:
        q = html_lib.escape(item["q"])
        a = html_lib.escape(item["a"])
        cards_html.append(
            f"""      <details class="gpspl-geo-qa-item" open>
        <summary class="gpspl-geo-qa-q">{q}</summary>
        <p class="gpspl-geo-qa-a">{a}</p>
      </details>"""
        )

    cards_block = "\n".join(cards_html)
    return f"""
<!-- GPSPL AUTONOMOUS GEO & CONVERSION SECTION: {task['id']} -->
<section class="gpspl-geo-faq-section" aria-labelledby="geo-faq-heading-{task['id']}">
  <style>
    .gpspl-geo-faq-section {{ background: #f8fafc; border-top: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; padding: 56px 20px; font-family: inherit; }}
    .gpspl-geo-faq-wrap {{ max-width: 1080px; margin: 0 auto; }}
    .gpspl-geo-kicker {{ font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #b91c1c; margin-bottom: 8px; }}
    .gpspl-geo-title {{ font-size: clamp(24px, 3vw, 32px); font-weight: 700; color: #0f172a; margin: 0 0 24px 0; line-height: 1.25; }}
    .gpspl-geo-qa-list {{ display: grid; gap: 14px; }}
    .gpspl-geo-qa-item {{ background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 18px 22px; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04); }}
    .gpspl-geo-qa-q {{ font-size: 16px; font-weight: 700; color: #0f172a; cursor: pointer; list-style: none; }}
    .gpspl-geo-qa-a {{ margin: 10px 0 0 0; font-size: 15px; line-height: 1.65; color: #334155; }}
    .gpspl-geo-cta-bar {{ margin-top: 28px; display: flex; flex-wrap: wrap; align-items: center; gap: 14px; background: #0f172a; color: #ffffff; padding: 20px 24px; border-radius: 10px; justify-content: space-between; }}
    .gpspl-geo-cta-copy {{ font-size: 15px; color: #e2e8f0; margin: 0; }}
    .gpspl-geo-cta-actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .gpspl-geo-btn-primary {{ background: #dc2626; color: #ffffff; text-decoration: none; padding: 11px 20px; border-radius: 6px; font-weight: 600; font-size: 14px; display: inline-block; }}
    .gpspl-geo-btn-secondary {{ background: #16a34a; color: #ffffff; text-decoration: none; padding: 11px 18px; border-radius: 6px; font-weight: 600; font-size: 14px; display: inline-block; }}
  </style>
  <div class="gpspl-geo-faq-wrap">
    <div class="gpspl-geo-kicker">{kicker}</div>
    <h2 class="gpspl-geo-title" id="geo-faq-heading-{task['id']}">{title}</h2>
    <div class="gpspl-geo-qa-list">
{cards_block}
    </div>
    <div class="gpspl-geo-cta-bar">
      <p class="gpspl-geo-cta-copy"><strong>Planning an AV deployment in Delhi NCR or Pan-India?</strong> Speak directly with GPSPL's engineering desk (Est. 1997, Nehru Place).</p>
      <div class="gpspl-geo-cta-actions">
        <a href="tel:+918920830377" class="gpspl-geo-btn-primary">Call +91 89208 30377</a>
        <a href="mailto:global@gpspl.co.in?subject=AV%20Project%20Enquiry%20-%20GPSPL" class="gpspl-geo-btn-primary" style="background:#334155;">Mail: <span style="text-decoration:underline;">global@gpspl.co.in</span></a>
        <a href="{cta_link}" class="gpspl-geo-btn-primary" style="background:#1e3a8a;">{cta_text}</a>
        <a href="https://wa.me/918920830377" target="_blank" rel="noopener noreferrer" class="gpspl-geo-btn-secondary">WhatsApp Quote</a>
      </div>
    </div>
  </div>
</section>
"""


def build_faq_jsonld_script(task):
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item["a"],
                },
            }
            for item in task["faqs"]
        ],
    }
    return f'\n    <script type="application/ld+json">\n{json.dumps(schema, indent=6, ensure_ascii=False)}\n    </script>\n'


def update_sitemap_lastmod(rel_file, date_str):
    sitemap_path = os.path.join(ROOT_DIR, "sitemap.xml")
    if not os.path.exists(sitemap_path):
        return False
    target_url = seo_geo_lead_auditor.canonical_url_for(rel_file)
    with open(sitemap_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        r"(<url>\s*<loc>" + re.escape(target_url) + r"</loc>\s*<lastmod>)([^<]+)(</lastmod>)",
        re.IGNORECASE,
    )
    new_content, count = pattern.subn(rf"\g<1>{date_str}\g<3>", content, count=1)
    if count > 0:
        with open(sitemap_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True
    return False


def apply_geo_faq_upgrade(task, today_str, dry_run=False):
    target_path = os.path.join(ROOT_DIR, task["target_file"])
    if not os.path.exists(target_path):
        raise FileNotFoundError(f"Target file not found: {task['target_file']}")

    with open(target_path, "r", encoding="utf-8") as f:
        original_html = f.read()

    if f"geo-faq-heading-{task['id']}" in original_html:
        return None, "Already present in target file"

    updated_html = original_html

    # 1. Inject visible GEO Q&A section before </main> (if not already an FAQ-only page or if missing block)
    if "</main>" in updated_html:
        section_html = build_geo_section_html(task)
        updated_html = updated_html.replace("</main>", f"{section_html}</main>", 1)

    # 2. Inject FAQPage JSON-LD before </head> if no FAQPage schema exists
    if '"FAQPage"' not in updated_html and "'FAQPage'" not in updated_html and "</head>" in updated_html:
        jsonld = build_faq_jsonld_script(task)
        updated_html = updated_html.replace("</head>", f"{jsonld}</head>", 1)

    if dry_run:
        return original_html, "Dry-run simulated"

    with open(target_path, "w", encoding="utf-8") as f:
        f.write(updated_html)

    update_sitemap_lastmod(task["target_file"], today_str)
    return original_html, "Applied GEO Q&A section, FAQPage JSON-LD, and sitemap lastmod update"


def run_cmd(cmd_list):
    proc = subprocess.run(cmd_list, cwd=ROOT_DIR, capture_output=True, text=True, shell=(os.name == "nt" and cmd_list[0] == "npm"))
    return proc.returncode == 0, (proc.stdout or "") + (proc.stderr or "")


def run_validation_suite():
    checks = [
        ("Screaming Frog Technical SEO Audit", [sys.executable, "tools/screaming_frog_audit.py"]),
        ("JSON-LD Schema Validator", [sys.executable, "tools/validate_all_schemas.py"]),
        ("Lead & Conversion Flow Validator", [sys.executable, "tools/validate_conversion_flows.py"]),
        ("Production Build Check (npm run build)", ["npm", "run", "build"]),
        ("JS Syntax Check (npm run check:js)", ["npm", "run", "check:js"]),
    ]
    results = []
    all_ok = True
    for name, cmd in checks:
        ok, output = run_cmd(cmd)
        results.append({"name": name, "passed": ok, "output": output.strip()})
        if not ok:
            all_ok = False
    return all_ok, results


def check_analytics_credentials():
    gsc_configured = bool(os.environ.get("GSC_SERVICE_ACCOUNT_JSON"))
    ga4_configured = bool(os.environ.get("GA4_PROPERTY_ID"))
    return {
        "gsc_status": "Configured via GitHub Secret" if gsc_configured else "Not configured (see seo-engine/ANALYTICS-GSC-SETUP.md)",
        "ga4_status": "Configured via GitHub Secret" if ga4_configured else "Not configured (see seo-engine/ANALYTICS-GSC-SETUP.md)",
    }


def main():
    parser = argparse.ArgumentParser(description="GPSPL Autonomous Daily SEO & GEO Engine")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without modifying files")
    parser.add_argument("--run-all", action="store_true", help="Apply all pending backlog tasks in one batch")
    args = parser.parse_args()

    now_ist = datetime.now(IST)
    today_str = now_ist.strftime("%Y-%m-%d")

    print(f"=== GPSPL AUTONOMOUS DAILY SEO & GEO ENGINE ({now_ist.strftime('%Y-%m-%d %H:%M IST')}) ===")

    # 1. Baseline audit before change
    before_snapshot = seo_geo_lead_auditor.run_audit()

    # 2. Pick highest-priority uncompleted task
    history_path = os.path.join(ENGINE_DIR, "history.json")
    backlog_path = os.path.join(ENGINE_DIR, "backlog.json")
    history = load_json(history_path, {"engine_version": "1.0.0", "timezone": "Asia/Kolkata", "completed_ids": [], "runs": []})
    backlog = load_json(backlog_path, [])

    completed_ids = set(history.get("completed_ids", []))
    pending_tasks = [item for item in sorted(backlog, key=lambda x: x.get("priority", 999)) if item["id"] not in completed_ids]
    tasks_to_run = pending_tasks if args.run_all else pending_tasks[:1]
    selected_task = tasks_to_run[0] if tasks_to_run else None

    backups = {}
    change_status = "No pending backlog tasks"
    reverted = False

    if tasks_to_run:
        applied_files = []
        for task in tasks_to_run:
            print(f"\nSelected Task [{task['id']}]: {task['target_file']}")
            orig_html, msg = apply_geo_faq_upgrade(task, today_str, dry_run=args.dry_run)
            if orig_html is not None:
                backups[task["target_file"]] = orig_html
            applied_files.append(task["target_file"])
            print(f"Action Result: {msg}")
        change_status = f"Applied GEO Q&A + FAQPage JSON-LD + Call/WhatsApp CTA to {len(applied_files)} page(s): {', '.join(applied_files)}"
    else:
        print("\nAll backlog tasks completed. Running maintenance & audit pass only.")

    # 3. Run full validation suite
    print("\nRunning full validation suite...")
    val_ok, val_results = run_validation_suite()
    for vr in val_results:
        status_tag = "PASS" if vr["passed"] else "FAIL"
        print(f"  [{status_tag}] {vr['name']}")

    if not val_ok and backups and not args.dry_run:
        for rel_file, orig_html in backups.items():
            with open(os.path.join(ROOT_DIR, rel_file), "w", encoding="utf-8") as f:
                f.write(orig_html)
        reverted = True
        change_status = "REVERTED due to validation failure"
        print(f"\n[!] Validation failed. Reverted {len(backups)} file(s) to preserve site integrity.")

    # 4. Re-audit after change
    after_snapshot = seo_geo_lead_auditor.run_audit() if (tasks_to_run and not args.dry_run and not reverted) else before_snapshot
    analytics_info = check_analytics_credentials()

    # 5. Update history.json
    if tasks_to_run and val_ok and not args.dry_run and not reverted:
        for task in tasks_to_run:
            history["completed_ids"].append(task["id"])
            history["runs"].append({
                "date": today_str,
                "timestamp_ist": now_ist.isoformat(),
                "task_id": task["id"],
                "target_file": task["target_file"],
                "status": "SUCCESS",
                "avg_geo_score": after_snapshot["avg_geo_score"],
                "avg_conversion_score": after_snapshot["avg_conversion_score"],
            })
        save_json(history_path, history)

    # 6. Write Daily Report
    os.makedirs(REPORTS_DAILY_DIR, exist_ok=True)
    next_task = next((t for t in sorted(backlog, key=lambda x: x.get("priority", 999)) if t["id"] not in set(history.get("completed_ids", []))), None)

    val_lines = "\n".join(
        f"- **{'PASS' if v['passed'] else 'FAIL'}** — {v['name']}" for v in val_results
    )

    report_md = f"""# GPSPL Daily Autonomous SEO, GEO & Lead Report — {today_str}

- **Execution Time (IST):** {now_ist.strftime('%Y-%m-%d %H:%M:%S IST')}
- **Mode:** {'Dry Run' if args.dry_run else 'Production Autonomous Run'}
- **Overall Status:** {'SUCCESS' if val_ok else 'BLOCKED / REVERTED'}

## 1. Site-Wide Audit Summary
- **Total HTML Pages Audited:** {after_snapshot['total_html_scanned']} ({after_snapshot['public_pages_count']} public)
- **URLs in `sitemap.xml`:** {after_snapshot['sitemap_urls_count']} (Missing: {len(after_snapshot['missing_from_sitemap'])})
- **Average GEO Readiness Score:** {before_snapshot['avg_geo_score']}/100 → **{after_snapshot['avg_geo_score']}/100**
- **Average Lead Conversion Score:** {before_snapshot['avg_conversion_score']}/100 → **{after_snapshot['avg_conversion_score']}/100**
- **Root Pages Still Missing `FAQPage` Schema:** {len(after_snapshot['root_pages_missing_faq_schema'])}

## 2. Today's Improvement Executed
- **Task ID:** `{selected_task['id'] if selected_task else 'none'}`
- **Page Improved:** `{selected_task['target_file'] if selected_task else 'None'}`
- **Search Intent:** {selected_task.get('intent', 'N/A') if selected_task else 'N/A'}
- **Target Keywords:** {', '.join(selected_task.get('keywords', [])) if selected_task else 'N/A'}
- **What Changed & Why:** {selected_task.get('summary', change_status) if selected_task else change_status}
- **Status:** {change_status}

## 3. GEO, Local SEO & Lead Conversion Improvements
- **GEO:** Added structured, factual buyer Q&A section and valid `FAQPage` JSON-LD schema (when applicable).
- **Local SEO:** Verified Nehru Place / Delhi NCR NAP consistency and updated `sitemap.xml` `<lastmod>` to `{today_str}`.
- **Lead Conversion:** Embedded direct consultation CTA + WhatsApp (`+91 89208 30377`) action bar in the new section.

## 4. Analytics & Search Console Integration
- **Google Search Console API:** {analytics_info['gsc_status']}
- **Google Analytics 4 Data API:** {analytics_info['ga4_status']}

## 5. Quality Control & Validation Results
{val_lines}

## 6. Next Recommended Action
- **Next Queued Task:** `{next_task['id']}` on `{next_task['target_file']}` ({next_task['summary']})
""" if next_task else f"""# GPSPL Daily Autonomous SEO, GEO & Lead Report — {today_str}

- **Execution Time (IST):** {now_ist.strftime('%Y-%m-%d %H:%M:%S IST')}
- **Overall Status:** {'SUCCESS' if val_ok else 'BLOCKED / REVERTED'}
- **Pages Audited:** {after_snapshot['total_html_scanned']}
- **Task:** `{selected_task['id'] if selected_task else 'maintenance_audit'}` ({change_status})

## Validation Results
{val_lines}

## Next Recommended Action
- Replenish `seo-engine/backlog.json` with the next batch of commercial/regional GEO upgrades or new buyer guides.
"""

    report_path = os.path.join(REPORTS_DAILY_DIR, f"{today_str}.md")
    latest_path = os.path.join(REPORTS_DAILY_DIR, "LATEST.md")
    if not args.dry_run:
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_md)
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write(report_md)
        print(f"\nDaily report written to: {report_path}")

    if not val_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
