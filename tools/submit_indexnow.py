#!/usr/bin/env python3
"""
GPSPL Instant Indexing Engine (IndexNow API)
Submits all sitemap.xml URLs + llms.txt + llms-full.txt to IndexNow
(Bing, ChatGPT Search, Copilot, Yandex, Seznam, Naver) using the verified
key hosted at https://gpspl.co.in/7e4b52df39a84594a10dc812d6a5be89.txt.
"""

import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "gpspl.co.in"
INDEXNOW_KEY = "c5fa776859ec427985c0dc3701893c67"
KEY_LOCATION = f"https://{HOST}/{INDEXNOW_KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"


def collect_urls():
    sitemap_path = os.path.join(ROOT_DIR, "sitemap.xml")
    tree = ET.parse(sitemap_path)
    root = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [loc.text.strip() for loc in root.findall("sm:url/sm:loc", ns) if loc.text]
    for extra in (f"https://{HOST}/llms.txt", f"https://{HOST}/llms-full.txt"):
        if extra not in urls:
            urls.append(extra)
    return urls


def submit_urls(urls):
    payload = {
        "host": HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "GPSPL-SEO-Engine/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", errors="ignore")
            print(f"[IndexNow] HTTP {status} — Submitted {len(urls)} URLs successfully. {body}".strip())
            return status in (200, 202)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"[IndexNow] HTTP {e.code} error: {err_body}")
        return False
    except Exception as e:
        print(f"[IndexNow] Network error: {e}")
        return False


def main():
    urls = collect_urls()
    print(f"Collected {len(urls)} URLs for IndexNow submission ({KEY_LOCATION}).")
    ok = submit_urls(urls)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
