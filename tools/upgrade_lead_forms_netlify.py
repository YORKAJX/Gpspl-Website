#!/usr/bin/env python3
"""
Upgrade all 49 .vertical-enquiry-form forms and contact.html #contact-project-form:
1. Add data-netlify="true" netlify-honeypot="bot-field" so Netlify Forms durably captures every enquiry
   even when external email (RESEND_API_KEY) is not configured.
2. Ensure <input type="hidden" name="form-name" value="..."> and submitted_at exist.
3. Promote/add a visible purchase_scope dropdown (Supply Only / Installation Only / Supply + Installation /
   Complete Turnkey SITC / Upgrade or AMC) right above the Requirement textarea, removing any duplicate
   purchase_scope inside collapsed <details>.
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

SCOPE_OPTIONS = (
    '<option value="">Select scope (Supply / Installation / Complete SITC)</option>'
    '<option>Equipment supply only</option>'
    '<option>Installation &amp; commissioning only (already have hardware)</option>'
    '<option>Supply and installation</option>'
    '<option>Complete turnkey SITC (design, supply, installation, testing &amp; commissioning)</option>'
    '<option>Upgrade or AMC for an existing system</option>'
    '<option>Need help choosing the scope</option>'
)


def upgrade_vertical_form(html: str, stem: str) -> tuple[str, bool]:
    changed = False

    def repl(match: re.Match) -> str:
        nonlocal changed
        block = match.group(0)
        open_tag_m = re.match(r"<form\b[^>]*>", block, re.I)
        if not open_tag_m:
            return block
        open_tag = open_tag_m.group(0)
        name_m = re.search(r'\bname="([^"]+)"', open_tag)
        form_name = name_m.group(1) if name_m else f"{stem}-enquiry"

        new_open = open_tag
        if "data-netlify" not in new_open.lower():
            new_open = new_open[:-1] + ' data-netlify="true" netlify-honeypot="bot-field">'
            changed = True
        elif "netlify-honeypot" not in new_open.lower():
            new_open = new_open[:-1] + ' netlify-honeypot="bot-field">'
            changed = True

        new_block = new_open + block[len(open_tag):]

        if 'name="form-name"' not in new_block:
            hidden = f'\n   <input type="hidden" name="form-name" value="{form_name}">'
            new_block = new_block.replace(new_open, new_open + hidden, 1)
            changed = True

        if 'name="submitted_at"' not in new_block:
            hidden = '\n   <input type="hidden" name="submitted_at" value="">'
            new_block = new_block.replace(new_open, new_open + hidden, 1)
            changed = True

        if 'name="bot-field"' not in new_block:
            hp = '\n   <input name="bot-field" tabindex="-1" autocomplete="off" aria-hidden="true" class="vertical-enquiry-honeypot">'
            new_block = new_block.replace(new_open, new_open + hp, 1)
            changed = True

        # Remove any existing purchase_scope label inside collapsed <details> to avoid duplicate id/name
        old_scope_re = re.compile(
            r'\s*<label\b[^>]*>\s*[^<]*<select\b[^>]*\bname="purchase_scope"[^>]*>.*?</select>\s*</label>',
            re.I | re.S,
        )
        new_block_no_old = old_scope_re.sub("", new_block)
        if new_block_no_old != new_block:
            new_block = new_block_no_old
            changed = True

        # Insert visible purchase_scope selector right before the Requirement textarea label
        scope_id = f"scope-{re.sub(r'[^a-z0-9-]+', '-', form_name.lower())}"
        scope_html = (
            f'\n   <label class="vertical-enquiry-scope" for="{scope_id}">'
            f'What do you need?'
            f'<select id="{scope_id}" name="purchase_scope">{SCOPE_OPTIONS}</select>'
            f'</label>'
        )
        msg_label_re = re.compile(r'(\s*<label\b[^>]*>(?:(?!</label>).)*?<textarea\b)', re.I | re.S)
        if msg_label_re.search(new_block):
            new_block = msg_label_re.sub(scope_html + r"\1", new_block, count=1)
            changed = True

        return new_block

    updated = re.sub(
        r'<form\b[^>]*class="vertical-enquiry-form"[^>]*>.*?</form>',
        repl,
        html,
        flags=re.I | re.S,
    )
    return updated, changed


def upgrade_contact_form(html: str) -> tuple[str, bool]:
    changed = False
    open_re = re.compile(r'<form\b[^>]*id="contact-project-form"[^>]*>', re.I)
    m = open_re.search(html)
    if not m:
        return html, False
    open_tag = m.group(0)
    if "data-netlify" not in open_tag.lower():
        new_open = (
            open_tag[:-1]
            + ' name="contact-project-enquiry" method="POST" action="/thank-you" '
            'data-netlify="true" netlify-honeypot="bot-field">'
        )
        extra_hidden = (
            '\n                        <input type="hidden" name="form-name" value="contact-project-enquiry">'
            '\n                        <input type="hidden" name="page_url" value="">'
            '\n                        <input type="hidden" name="submitted_at" value="">'
            '\n                        <input type="text" name="bot-field" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none !important;">'
        )
        html = html.replace(open_tag, new_open + extra_hidden, 1)
        changed = True

    if 'name="purchase_scope"' not in html:
        target = '<label for="contact-timeline"'
        scope_block = (
            '<div class="form-group" style="display: flex; flex-direction: column; gap: 6px;">\n'
            '                                <label for="contact-purchase-scope" style="font-size: 0.86rem; font-weight: 700; color: #1e293b;">Project Scope (Supply / Installation / SITC)</label>\n'
            '                                <select id="contact-purchase-scope" name="purchase_scope" style="width: 100%; padding: 13px 16px; border: 1.5px solid #cbd5e1; border-radius: 10px; font-size: 0.94rem; outline: none; background: #ffffff; color: #0f172a; box-sizing: border-box;">\n'
            f'                                    {SCOPE_OPTIONS}\n'
            '                                </select>\n'
            '                            </div>\n\n                            <div class="form-group" style="display: flex; flex-direction: column; gap: 6px;">\n                                <label for="contact-timeline"'
        )
        old_timeline_open = '<div class="form-group" style="display: flex; flex-direction: column; gap: 6px;">\n                                <label for="contact-timeline"'
        if old_timeline_open in html:
            html = html.replace(old_timeline_open, scope_block, 1)
            changed = True
        elif target in html:
            # fallback CRLF match
            old_crlf = old_timeline_open.replace("\n", "\r\n")
            if old_crlf in html:
                html = html.replace(old_crlf, scope_block.replace("\n", "\r\n"), 1)
                changed = True

    return html, changed


def main() -> None:
    updated_files = []
    for p in sorted(ROOT.glob("*.html")):
        if p.name in ("404.html", "thank-you.html", "brand-detail.html"):
            continue
        html = p.read_text(encoding="utf-8", errors="ignore")
        changed = False
        if 'class="vertical-enquiry-form"' in html:
            html, ch = upgrade_vertical_form(html, p.stem)
            changed = changed or ch
        if p.name == "contact.html":
            html, ch = upgrade_contact_form(html)
            changed = changed or ch
        # Bump form-validation.js cache buster if present with ?v=
        new_html = re.sub(
            r'form-validation\.js(\?v=[^"\']*)?',
            'form-validation.js?v=20261222-netlify-backup',
            html,
        )
        if new_html != html:
            html = new_html
            changed = True
        if changed:
            p.write_text(html, encoding="utf-8")
            updated_files.append(p.name)
    print(f"Upgraded {len(updated_files)} HTML files:")
    for f in updated_files:
        print(" -", f)


if __name__ == "__main__":
    main()
