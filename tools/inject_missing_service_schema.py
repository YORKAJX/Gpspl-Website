#!/usr/bin/env python3
"""Inject valid Service JSON-LD schema into commercial pages missing Service/Product/LocalBusiness schema."""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = {
    "digital-signage-solutions.html": (
        "Digital Signage, Commercial Displays & Cloud CMS Solutions India",
        "Supply and SITC installation of Samsung QBC/QMC and LG 24/7 commercial digital signage, floor-standing standees, menu boards, and Cloud CMS across Delhi NCR and India.",
    ),
    "corporate-projects.html": (
        "Corporate AV & Boardroom SITC Projects India",
        "Turnkey corporate AV integration for boardrooms, town halls, Active LED lobbies, and multi-floor office buildings across Delhi NCR and India.",
    ),
    "education-projects.html": (
        "Education, University & Smart Classroom AV SITC Projects",
        "Turnkey smart classrooms, LG CreateBoard interactive panels, lecture capture, and university auditorium AV integration across India.",
    ),
    "government-projects.html": (
        "Government & PSU Turnkey AV & Command Room SITC",
        "Turnkey AV system integration, Active LED command centers, video conferencing, and auditorium systems for government and PSU institutions in India.",
    ),
    "healthcare-projects.html": (
        "Healthcare, Hospital OT & Telemedicine AV Integration",
        "Medical-grade 4K OT streaming, telemedicine, CME auditoriums, and hospital OPD digital signage solutions across India.",
    ),
    "kvm-av-switching-solutions.html": (
        "KVM Matrix & AV-over-IP Switching Solutions India",
        "ATEN KVM extenders, matrix switchers, and zero-latency AV-over-IP distribution for NOC/SOC control rooms and enterprise AV.",
    ),
    "lg-commercial-tv-nu88c.html": (
        "LG Commercial TV NU88C Supply & Installation India",
        "Commercial-grade LG NU88C 4K hospitality and corporate displays with Pro:Centric CMS and pan-India warranty from GPSPL.",
    ),
    "lg-commercial-tv-ua831c.html": (
        "LG Commercial TV UA831C Supply & Installation India",
        "LG UA831C commercial 4K UHD TVs for hotels, offices, lounges, and healthcare rooms supplied and installed by GPSPL.",
    ),
    "samsung-commercial-display-qmc.html": (
        "Samsung QMC Ultra-Slim 24/7 Signage Display Supply India",
        "Samsung QMC 43-inch to 98-inch ultra-slim 24/7 4K commercial signage displays with MagicINFO CMS from authorized partner GPSPL.",
    ),
    "technology-partners.html": (
        "Authorized OEM AV & IT Equipment Distribution India",
        "Direct Tier-1 distribution of Absen, Samsung, LG, JBL, Crown, Shure, Crestron, Poly, Barco, Sony, BenQ, and ATEN for dealers and end-clients.",
    ),
    "it-infrastructure-solutions.html": (
        "Enterprise IT Infrastructure, Structured Cabling & Rack Solutions",
        "Turnkey passive networking, AV/IT rack fabrication, switches, and enterprise workplace infrastructure across Delhi NCR and India.",
    ),
    "ups-power-backup-solutions.html": (
        "Online UPS & AV Power Backup Solutions India",
        "Clean conditioned power backup and online UPS systems for Active LED video walls, auditoriums, and server/AV racks.",
    ),
}

def main():
    updated = 0
    for fname, (name, desc) in PAGES.items():
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path):
            continue
        html = open(path, "r", encoding="utf-8").read()
        if "gpspl-service-geo-schema" in html:
            continue
        slug = fname.replace(".html", "")
        schema = {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": name,
            "url": f"https://gpspl.co.in/{slug}",
            "description": desc,
            "serviceType": "AV System Integration, Supply, Installation, Testing and Commissioning (SITC)",
            "areaServed": {"@type": "Country", "name": "India"},
            "provider": {
                "@type": "Organization",
                "name": "Global Peripheral Solution Pvt. Ltd.",
                "alternateName": "GPSPL",
                "url": "https://gpspl.co.in/",
                "telephone": "+91-8920830377",
                "email": "global@gpspl.co.in",
                "foundingDate": "1997",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "304, Padma Palace, Nehru Place",
                    "addressLocality": "New Delhi",
                    "addressRegion": "Delhi",
                    "postalCode": "110019",
                    "addressCountry": "IN",
                },
            },
        }
        tag = f'\n<script id="gpspl-service-geo-schema" type="application/ld+json">\n{json.dumps(schema, indent=2)}\n</script>\n</head>'
        if "</head>" in html:
            html = html.replace("</head>", tag, 1)
            open(path, "w", encoding="utf-8").write(html)
            updated += 1
            print(f"[SCHEMA ADDED] {fname}")
    print(f"Total updated: {updated}")

if __name__ == "__main__":
    main()
