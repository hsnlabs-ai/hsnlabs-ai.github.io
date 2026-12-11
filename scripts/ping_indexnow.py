#!/usr/bin/env python3
import json
import re
import urllib.request
from pathlib import Path

SITE_ROOT = Path("/Users/hugosoares/site_hsn_labs")
INDEXNOW_KEY = "fb6d944d28fc4484bd669f6d9c4d3292"
HOST = "hsnlabs.ai"
KEY_LOCATION = f"https://{HOST}/{INDEXNOW_KEY}.txt"


def collect_urls():
    urls = [
        f"https://{HOST}/llms.txt",
        f"https://{HOST}/llms-full.txt",
        f"https://{HOST}/sitemap.xml",
    ]
    sitemap_path = SITE_ROOT / "sitemap.xml"
    if sitemap_path.exists():
        xml_text = sitemap_path.read_text(encoding="utf-8")
        for loc in re.findall(r"<loc>([^<]+)</loc>", xml_text):
            urls.append(loc.strip())
    deduped = []
    seen = set()
    for u in urls:
        if u not in seen:
            seen.add(u)
            deduped.append(u)
    return deduped


def ping(endpoint, urls):
    payload = {
        "host": HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"[IndexNow] {endpoint} ({len(urls)} URLs) -> HTTP {resp.status}")


if __name__ == "__main__":
    all_urls = collect_urls()
    for ep in ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
        try:
            ping(ep, all_urls)
        except Exception as exc:
            print(f"[IndexNow Warning] {ep} -> {exc}")
