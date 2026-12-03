#!/usr/bin/env python3
"""Collect public web mentions of Home Depot clearance; never infer price or store stock."""
import json, os, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

REPO = os.environ.get("GITHUB_REPOSITORY", "")
PATH = "deals.json"
QUERIES = [
    ('"Home Depot" clearance markdown', 'national', 'clearance'),
    ('"Home Depot" penny item OR penny deal', 'national', 'penny'),
    ('"Home Depot" clearance Texas Houston Spring', 'regional', 'clearance'),
    ('"Home Depot" "Store #0568" OR "20131 N. I-45"', 'unverified', 'clearance'),
]
def get_feed(query):
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": query, "hl":"en-US", "gl":"US", "ceid":"US:en"})
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 PropertyDealFinderResearch/1.0"})
    with urllib.request.urlopen(req, timeout=25) as response:
        return ET.fromstring(response.read())

def main():
    token = os.environ["GITHUB_TOKEN"]
    api = f"https://api.github.com/repos/{REPO}/contents/{PATH}"
    req = urllib.request.Request(api, headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(req, timeout=25) as response:
        current = json.loads(response.read())
    import base64
    existing = json.loads(base64.b64decode(current["content"]).decode("utf-8"))
    items = existing.get("items", [])
    known = {x.get("source") for x in items if x.get("source")}
    added = []
    now = datetime.now(timezone.utc).isoformat()
    for query, verification, kind in QUERIES:
        try:
            root = get_feed(query)
            for item in root.findall("./channel/item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub = (item.findtext("pubDate") or "").strip()
                if not title or not link or link in known:
                    continue
                # Keep results only when the headline itself clearly concerns Home Depot.
                if "home depot" not in title.lower() and "homedepot" not in title.lower():
                    continue
                record = {
                    "type": kind,
                    "name": title,
                    "sku": "",
                    "upc": "",
                    "original": None,
                    "price": None,
                    "discount": None,
                    "date": now[:10],
                    "department": "Other",
                    "verification": verification,
                    "source": link,
                    "notes": "Automated public-source mention. Original publication date: " + (pub or "not supplied") + ". Price, SKU/UPC, current markdown, and Store #0568 inventory have NOT been verified. Treat as a research lead only."
                }
                added.append(record)
                known.add(link)
        except Exception as exc:
            print(f"Feed failed for {query!r}: {exc}")
    # newest leads first, retain a bounded history for the static dashboard
    combined = added + items
    existing["items"] = combined[:500]
    history = existing.get("history", [])
    history.insert(0, {"date": now, "new_leads": len(added), "status": "Completed; public-source leads only"})
    existing["history"] = history[:60]
    existing["last_updated"] = now
    body = json.dumps(existing, indent=2, ensure_ascii=False) + "\n"
    update = {"message": f"Daily clearance research: {len(added)} new public leads", "content": base64.b64encode(body.encode()).decode(), "sha": current["sha"]}
    data = json.dumps(update).encode()
    put = urllib.request.Request(api, data=data, method="PUT", headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(put, timeout=30) as response:
        print("Updated deals.json:", response.status, "new leads:", len(added))
if __name__ == "__main__":
    main()
