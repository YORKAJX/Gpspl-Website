#!/usr/bin/env python3
"""
GPSPL All-Vertical 3D Architecture, Small/High SITC & 24-Link SEO Hub Injector
Upgrades all 25 core AV solution, industry, and product pages with:
1. studio-vertical.css & clean aten-wordmark.svg
2. Small Project vs High-Budget SITC vs Dealer/End-Client 3-column Studio scope cards
3. Domain-specific 3D Isometric System Architecture Diagram (where not already present)
4. 24-Link Complete AV Vertical & Keyword Directory (zero keyword stuffing, clean UX)
5. Direct Call (+91 89208 30377), WhatsApp Quote, and Mail (global@gpspl.co.in) CTAs
"""

import os
import re

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VERTICAL_LINKS = [
    ("Active LED Video Walls", "/active-led-wall-solutions"),
    ("Active LED Installation", "/active-led-wall-installation"),
    ("Conference Room AV", "/conference-room-solutions"),
    ("Boardroom Automation", "/control-automation"),
    ("Video Conferencing (MTR/Zoom)", "/unified-communication-collaboration"),
    ("Auditorium & Cinema AV", "/auditorium-av-solutions"),
    ("JBL Speakers & Pro Audio", "/professional-audio-solutions"),
    ("Commercial Projectors & ALR", "/projector-accessories"),
    ("Digital Signage Solutions", "/digital-signage-solutions"),
    ("Digital Standees & Kiosks", "/digital-standee-supplier-india"),
    ("LG Interactive Panels", "/lg-createboard-tr3er"),
    ("Smart Classroom Solutions", "/smart-classroom-solutions"),
    ("Interactive Flat Panels", "/interactive-display-solutions"),
    ("Hospitality & Hotel AV", "/hotel-hospitality-av-solutions"),
    ("Healthcare & OT AV", "/healthcare-projects"),
    ("Newsroom & Broadcast LED", "/newsroom-broadcast-av-solutions"),
    ("Religious & Temple Sound", "/religious-place-av-solutions"),
    ("Command & Control NOC", "/command-control-center-av-solutions"),
    ("Coworking Space AV", "/coworking-space-av-solutions"),
    ("Experience Center AV", "/experience-center-av-solutions"),
    ("Turnkey SITC Projects", "/turnkey-av-projects-india"),
    ("Dealer & OEM Wholesale", "/technology-partners"),
    ("KVM & AV-over-IP Matrix", "/kvm-av-switching-solutions"),
    ("AV AMC & 4-Hour SLA", "/amc-maintenance-services"),
]

# Domain-specific 3D architecture specs (title, left_box, mid_box, right_box, bottom_box)
DOMAIN_DIAGRAMS = {
    "conference": ("3D Boardroom & Video Conferencing Signal Flow", "4K PTZ + Ceiling Mic", "Shure MXA920 • Dante AEC", "MTR / Zoom Compute", "Crestron / Poly Touch Control", "4K Display / LED Wall", "Barco ClickShare Wireless BYOD", "Acoustic RT60 + Online UPS"),
    "audio": ("3D JBL Line Array, Amplifier & DSP Sound Architecture", "Wireless Mics & Sources", "Shure UHF • Podium • DJ/Gym", "Digital Matrix DSP", "BSS / Q-SYS Echo & EQ Tuning", "Crown Amps + JBL Arrays", "Gym • Auditorium • Cinema • Temple", "Online UPS + Acoustic Panels"),
    "classroom": ("3D Smart Classroom & LG Interactive Panel Architecture", "LG CreateBoard / Samsung", "65\"/75\"/86\" 4K EDLA Touch", "Digital Podium & OPS", "AI Tracking Cam + Wireless Mic", "Classroom PA + Recording", "Hybrid Lecture Capture + LAN", "4-Hour Campus NCR SLA"),
    "projector": ("3D High-Lumen Laser Projection & ALR Screen Setup", "4K HDMI / AVoIP Feed", "Laptop • Podium • Media PC", "Laser Projector (5K–20K lm)", "20,000-Hr Maintenance-Free", "Motorized ALR Screen", "Rejects Overhead Office Glare", "Ceiling Mount + Online UPS"),
    "hospitality": ("3D Hotel Ballroom, Banquet & Hospitality TV Network", "Multi-Zone Audio Sources", "Banquet Mic • DJ • BGM", "BSS Partition Matrix", "Combines / Splits Hall Zones", "Ballroom LED + Pro:Centric", "LG / Samsung Hotel 4K TVs", "Event Standby + 4-Hr SLA"),
    "religious": ("3D Worship Hall & Temple Acoustic PA + Darshan LED", "Purohit / Stage Mics", "Shure Feedback-Free Wireless", "DSP Acoustic Control", "Eliminates Marble/Dome Echo", "Steerable Column Arrays", "+ Outdoor IP65 Darshan LED", "Weatherproof + Online UPS"),
    "sitc": ("3D Complete Building SITC & Dealer Wholesale Architecture", "Direct Tier-1 OEM Stock", "Samsung • LG • JBL • Shure • ATEN", "In-House CAD & Staging", "BOQ • Rack Dressing • DSP", "Single Room or Full Tower", "End-Client SITC or Dealer Supply", "GST + OEM Warranty + 4-Hr SLA"),
}


def pick_domain(filename):
    if any(k in filename for k in ("conference", "control", "unified", "coworking")):
        return "conference"
    if any(k in filename for k in ("audio", "auditorium")):
        return "audio"
    if any(k in filename for k in ("classroom", "interactive", "createboard", "education")):
        return "classroom"
    if "projector" in filename:
        return "projector"
    if "hospitality" in filename or "hotel" in filename:
        return "hospitality"
    if "religious" in filename:
        return "religious"
    return "sitc"


def build_3d_svg(domain_key):
    title, b1, b1_sub, b2, b2_sub, b3, b3_sub, b4_sub = DOMAIN_DIAGRAMS[domain_key]
    return f"""<div style="background:rgba(255,255,255,0.04); border:1px solid rgba(56,189,248,0.22); border-radius:16px; padding:20px; margin-bottom:24px;">
  <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; margin-bottom:14px;">
    <h3 style="color:#ffffff; font-size:1.1rem; font-weight:800; margin:0;">{title}</h3>
    <span style="font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.08em; color:#38bdf8; background:rgba(56,189,248,0.12); padding:4px 10px; border-radius:999px;">Small &amp; Large SITC Ready</span>
  </div>
  <svg viewBox="0 0 880 210" width="100%" height="auto" role="img" aria-label="{title}" style="display:block; border-radius:12px; background:linear-gradient(145deg,#071526,#0b1f3a);">
    <rect x="20" y="34" width="210" height="86" rx="12" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
    <text x="125" y="68" fill="#38bdf8" font-size="13" font-weight="800" text-anchor="middle">{b1}</text>
    <text x="125" y="90" fill="#cbd5e1" font-size="11" text-anchor="middle">{b1_sub}</text>
    <path d="M 230 77 L 315 77" stroke="#38bdf8" stroke-width="2.5" fill="none"/>
    <polygon points="315,72 325,77 315,82" fill="#38bdf8"/>
    <rect x="325" y="28" width="230" height="98" rx="12" fill="#0f172a" stroke="#d82d2d" stroke-width="2"/>
    <text x="440" y="66" fill="#ffffff" font-size="13" font-weight="800" text-anchor="middle">{b2}</text>
    <text x="440" y="88" fill="#fca5a5" font-size="11" font-weight="700" text-anchor="middle">{b2_sub}</text>
    <text x="440" y="108" fill="#94a3b8" font-size="10" text-anchor="middle">Tested &amp; Calibrated at Nehru Place Hub</text>
    <path d="M 555 77 L 635 77" stroke="#4ade80" stroke-width="2.5" fill="none"/>
    <polygon points="635,72 645,77 635,82" fill="#4ade80"/>
    <!-- 3D Isometric Output Block -->
    <polygon points="650,24 855,14 855,134 650,144" fill="#1d4ed8" stroke="#4ade80" stroke-width="2"/>
    <text x="752" y="70" fill="#ffffff" font-size="13" font-weight="800" text-anchor="middle">{b3}</text>
    <text x="752" y="92" fill="#e2e8f0" font-size="10.5" font-weight="700" text-anchor="middle">{b3_sub}</text>
    <!-- Bottom Support Bar -->
    <rect x="20" y="156" width="835" height="36" rx="8" fill="rgba(34,197,94,0.12)" stroke="#22c55e" stroke-width="1.2"/>
    <text x="437" y="179" fill="#4ade80" font-size="11.5" font-weight="800" text-anchor="middle">{b4_sub} • Direct OEM Warranty • 1,500+ Turnkey Projects Delivered</text>
  </svg>
</div>"""


def build_hub_section(filename, include_svg=True):
    domain_key = pick_domain(filename)
    svg_block = build_3d_svg(domain_key) if include_svg else ""
    links_html = "\n".join(
        f'        <a href="{url}" style="background:#ffffff; border:1px solid rgba(15,23,42,0.1); border-radius:8px; padding:10px 12px; color:#0f172a; font-size:0.82rem; font-weight:700; text-decoration:none; display:flex; align-items:center; justify-content:space-between; transition:transform 0.2s ease, border-color 0.2s ease;"><span>{label}</span><span style="color:#d82d2d;">&rarr;</span></a>'
        for label, url in VERTICAL_LINKS
    )

    return f"""
<!-- GPSPL COMPLETE VERTICAL SCOPE, 3D DIAGRAM & 24-LINK HUB -->
<section id="gpspl-vertical-3d-hub" class="section-padding" aria-label="Complete AV Solutions, Small and High-Budget SITC &amp; Dealer Supply" style="background:#0f172a; color:#ffffff; padding:56px 20px; border-top:1px solid rgba(255,255,255,0.08);">
  <div class="container" style="max-width:1180px; margin:0 auto;">
    <div style="text-align:center; max-width:820px; margin:0 auto 32px;">
      <p style="color:#38bdf8; font-weight:800; font-size:0.78rem; letter-spacing:0.12em; text-transform:uppercase; margin:0 0 8px;">1,500+ Projects Delivered &bull; Small Rooms to High-Budget Building SITC</p>
      <h2 style="color:#ffffff; font-size:clamp(1.6rem, 2.8vw, 2.25rem); font-weight:800; margin:0 0 10px;">End-Client Turnkey SITC &amp; Direct Dealer Supply Across Every AV Vertical</h2>
      <p style="color:#cbd5e1; font-size:0.95rem; margin:0;">Whether you need 1 LG interactive panel, a single conference room, gym JBL sound, or complete high-budget building AV SITC, get direct OEM pricing today.</p>
    </div>

    {svg_block}

    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:18px; margin-bottom:28px;">
      <div style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-top:3px solid #38bdf8; border-radius:14px; padding:20px;">
        <strong style="display:block; color:#38bdf8; font-size:0.82rem; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:6px;">01 &bull; Small Projects &amp; Single Rooms</strong>
        <h3 style="color:#ffffff; font-size:1.08rem; margin:0 0 8px;">Single Conference Room, Gym, Retail &amp; School</h3>
        <p style="color:#cbd5e1; font-size:0.86rem; line-height:1.6; margin:0;">Fast supply &amp; setup for 1 conference room, 1–5 LG CreateBoard / Samsung displays, gym JBL speakers &amp; amplifiers, retail menu boards, or single-hall sound.</p>
      </div>
      <div style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-top:3px solid #d82d2d; border-radius:14px; padding:20px;">
        <strong style="display:block; color:#fca5a5; font-size:0.82rem; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:6px;">02 &bull; High-Budget Complete Building SITC</strong>
        <h3 style="color:#ffffff; font-size:1.08rem; margin:0 0 8px;">Multi-Floor Towers, Auditoriums, Cinema &amp; Hotels</h3>
        <p style="color:#cbd5e1; font-size:0.86rem; line-height:1.6; margin:0;">End-to-end CAD, acoustic RT60 modeling, Active LED walls, movie theatre / auditorium sound, newsroom studios, hospital OT streaming, and religious hall AV.</p>
      </div>
      <div style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-top:3px solid #4ade80; border-radius:14px; padding:20px;">
        <strong style="display:block; color:#4ade80; font-size:0.82rem; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:6px;">03 &bull; Direct Dealer &amp; End-Client Desk</strong>
        <h3 style="color:#ffffff; font-size:1.08rem; margin:0 0 8px;">Authorized OEM Wholesale + 4-Hour NCR SLA</h3>
        <p style="color:#cbd5e1; font-size:0.86rem; line-height:1.6; margin:0 0 12px;">Direct Tier-1 supply of Samsung, LG, JBL, Crown, Shure, Crestron, Poly, Barco, and ATEN with full GST &amp; manufacturer warranty.</p>
        <div style="display:flex; flex-wrap:wrap; gap:8px;">
          <a href="tel:+918920830377" style="background:#d82d2d; color:#ffffff; padding:8px 12px; border-radius:6px; font-weight:800; font-size:0.8rem; text-decoration:none;">Call +91 89208 30377</a>
          <a href="mailto:global@gpspl.co.in?subject=AV%20Enquiry%20-%20GPSPL" style="background:#ffffff; color:#0f172a; padding:8px 12px; border-radius:6px; font-weight:800; font-size:0.8rem; text-decoration:none;">Mail: <span style="text-decoration:underline;">global@gpspl.co.in</span></a>
        </div>
      </div>
    </div>

    <div style="background:#fbf9f6; border-radius:16px; padding:24px;">
      <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; margin-bottom:16px;">
        <h3 style="color:#0f172a; font-size:1.12rem; font-weight:800; margin:0;">Explore All 24 AV Solutions, Verticals &amp; Product Desks</h3>
        <a href="https://wa.me/918920830377?text=Hello%20GPSPL%2C%20I%20need%20a%20quote%20for%20AV%20supply%20or%20turnkey%20SITC." target="_blank" rel="noopener noreferrer" style="background:#15803d; color:#ffffff; padding:8px 16px; border-radius:8px; font-weight:800; font-size:0.82rem; text-decoration:none;">WhatsApp Fast Quote &rarr;</a>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:10px;">
{links_html}
      </div>
    </div>
  </div>
</section>
"""


TARGETS = [
    "active-led-wall-solutions.html",
    "digital-signage-solutions.html",
    "conference-room-solutions.html",
    "auditorium-av-solutions.html",
    "professional-audio-solutions.html",
    "smart-classroom-solutions.html",
    "interactive-display-solutions.html",
    "projector-accessories.html",
    "hotel-hospitality-av-solutions.html",
    "religious-place-av-solutions.html",
    "newsroom-broadcast-av-solutions.html",
    "turnkey-av-projects-india.html",
    "audio-visual-integration.html",
    "technology-partners.html",
    "video-wall-solutions.html",
    "command-control-center-av-solutions.html",
    "coworking-space-av-solutions.html",
    "experience-center-av-solutions.html",
    "amc-maintenance-services.html",
    "lg-createboard-tr3er.html",
    "samsung-commercial-display-qbc.html",
    "samsung-commercial-display-qmc.html",
    "samsung-business-tv-befx-h2.html",
    "lg-commercial-tv-nu88c.html",
    "lg-commercial-tv-ua831c.html",
    "digital-standee-supplier-india.html",
    "active-led-wall-installation.html",
    "corporate-projects.html",
    "education-projects.html",
    "government-projects.html",
    "healthcare-projects.html",
    "av-system-integrator-delhi-ncr.html",
    "av-system-integrator-gurgaon.html",
    "av-system-integrator-noida.html",
    "av-system-integrator-bangalore.html",
    "av-system-integrator-mumbai.html",
    "av-system-integrator-hyderabad.html",
    "active-led-wall-supplier-noida.html",
    "unified-communication-collaboration.html",
    "control-automation.html",
    "kvm-av-switching-solutions.html",
    "ptz-camera-solutions.html",
    "audio-technologies.html",
    "video-technologies.html",
    "av-project-discovery-consultation.html",
    "av-technology-distribution.html",
    "it-infrastructure-solutions.html",
    "ups-power-backup-solutions.html",
    "peripheral-solutions.html",
]


def main():
    upgraded = 0
    for rel in TARGETS:
        path = os.path.join(ROOT_DIR, rel)
        if not os.path.exists(path):
            print(f"[SKIP] Missing: {rel}")
            continue
        with open(path, "r", encoding="utf-8") as f:
            html = f.read()

        orig = html
        if "studio-vertical.css" not in html and "</head>" in html:
            html = html.replace("</head>", '    <link rel="stylesheet" href="css/studio-vertical.css?v=20261207-v1">\n</head>', 1)
        html = html.replace("patners/aten.svg", "patners/aten-wordmark.svg")

        if 'id="gpspl-vertical-3d-hub"' not in html:
            include_svg = rel not in ("active-led-wall-solutions.html", "digital-signage-solutions.html")
            hub_html = build_hub_section(rel, include_svg=include_svg)
            if "</main>" in html:
                html = html.replace("</main>", f"{hub_html}</main>", 1)
            elif '<div id="footer-container">' in html:
                html = html.replace('<div id="footer-container">', f'{hub_html}<div id="footer-container">', 1)

        if html != orig:
            with open(path, "w", encoding="utf-8") as f:
                f.write(html)
            upgraded += 1
            print(f"[UPGRADED] {rel}")

    print(f"\nTotal vertical/product pages upgraded: {upgraded}/{len(TARGETS)}")


if __name__ == "__main__":
    main()
