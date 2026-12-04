# Analytics, Google Search Console & Lead Delivery Setup Guide

The GPSPL website already has frontend tracking and serverless form handlers implemented, **without** exposing private API keys in source code. To enable full live API reporting and automated email delivery, configure the following credentials in **Netlify** and **GitHub Actions**:

---

## 1. Lead Form Email Delivery (Netlify Environment Variables)
In **Netlify Dashboard → Site configuration → Environment variables**, set:
- `RESEND_API_KEY`: Your Resend API key (`re_...`) used by `netlify/functions/submit-enquiry.js` and `boq-lead-email.js`.
- `BOQ_MAIL_FROM`: `GPSPL <no-reply@gpspl.co.in>`
- `BOQ_TEAM_EMAILS`: `global@gpspl.co.in,khurana.s@gpspl.co.in`
- `ENABLE_BOQ_AUTO_EMAIL`: `true`

> **Verification:** Run `node tools/test_click_tracking.cjs` or submit a test enquiry on `/contact` after setting `RESEND_API_KEY` on Netlify.

---

## 2. Google Analytics 4 (GA4) & Google Search Console (GSC) Live API Pulls
Frontend GA4 (`G-DWG4ZQNV0W`) is configured in `JS/site-config.js` and tracks:
- `page_view`, `scroll_depth_milestone`, `user_engagement_time`
- `whatsapp_lead_click`, `request_quote_click`, `generate_lead`
- `form_submit_attempt`, `form_submit_failed`

To allow the **Daily 2:00 PM IST GitHub Actions Engine** to include live GSC/GA4 search impressions, clicks, CTR, and top queries in `reports/daily/YYYY-MM-DD.md`:
1. Create a Google Cloud Service Account with **Search Console API** and **Google Analytics Data API** enabled.
2. Add the service account email as a **Restricted User** in Google Search Console (`https://gpspl.co.in`) and **Viewer** in GA4 Property (`G-DWG4ZQNV0W`).
3. In **GitHub Repository → Settings → Secrets and variables → Actions**, add:
   - `GSC_SERVICE_ACCOUNT_JSON`: Full JSON key of the service account.
   - `GSC_SITE_URL`: `https://gpspl.co.in/` (or `sc-domain:gpspl.co.in`).
   - `GA4_PROPERTY_ID`: Numeric GA4 property ID.

When these secrets are absent, the daily engine **never fabricates traffic or ranking numbers** — it explicitly marks Analytics/GSC API pulls as `Not configured (requires GitHub Secrets)`.

---

## 3. GitHub Actions Deployment Mode
In `.github/workflows/daily-seo-geo-engine.yml`:
- Default schedule: `30 8 * * *` (2:00 PM IST daily).
- `PUBLISH_MODE` repository variable (`Settings → Variables → Actions`):
  - `commit` (default): Validates with `npm run build`, `npm run check:js`, `screaming_frog_audit.py`, `validate_all_schemas.py`, and `seo_geo_lead_auditor.py`, then commits and pushes to `master` (triggering Netlify production build).
  - `pr`: Creates a branch and opens a Pull Request for human review before Netlify deploys.
