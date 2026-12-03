#!/usr/bin/env python3
"""Collect product-level leads from Home Depot's public Clearance category page.

No news/RSS headlines are accepted. Each record must have a Home Depot product
URL and a product title. Public-page access may be blocked or its markup may
change; in that case the run records a warning rather than inventing products.
"""
import json, os, re, urllib.request, urllib.error
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser

REPO = os.environ["GITHUB_REPOSITORY"]
PATH = "deals.json"
CLEARANCE_URL = "https://www.homedepot.com/b/Clearance/N-5yc1vZ1z11adf"
PENNY_FEED_URL = "https://www.pennyrecon.com/data/items.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

class JsonLdParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.in_json=False; self.parts=[]; self.blocks=[]
    def handle_starttag(self, tag, attrs):
        if tag.lower()=="script" and dict(attrs).get("type","").lower()=="application/ld+json":
            self.in_json=True; self.parts=[]
    def handle_data(self, data):
        if self.in_json: self.parts.append(data)
    def handle_endtag(self, tag):
        if tag.lower()=="script" and self.in_json:
            self.blocks.append("".join(self.parts)); self.in_json=False

def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values(): yield from walk(value)
    elif isinstance(obj, list):
        for value in obj: yield from walk(value)

def textval(v):
    if isinstance(v, dict): return v.get("name") or v.get("value") or ""
    out=str(v or "").strip()
    return "" if out.lower() in {"undefined","$undefined","null","none"} else out

def product_record(p, now):
    typ=p.get("@type", [])
    if isinstance(typ,str): typ=[typ]
    if "Product" not in typ: return None
    name=textval(p.get("name")).strip()
    url=textval(p.get("url")).strip()
    if not url and isinstance(p.get("offers"),dict): url=textval(p["offers"].get("url"))
    if url.startswith("/"): url="https://www.homedepot.com"+url
    if "homedepot.com/p/" not in url or not name: return None
    offers=p.get("offers") or {}
    if isinstance(offers,list): offers=offers[0] if offers else {}
    price=offers.get("price") if isinstance(offers,dict) else None
    original=offers.get("highPrice") if isinstance(offers,dict) else None
    try: price=float(str(price).replace("$","").replace(",","")) if price is not None else None
    except: price=None
    try: original=float(str(original).replace("$","").replace(",","")) if original is not None else None
    except: original=None
    if original is None and isinstance(offers,dict):
        original=offers.get("priceSpecification",{}).get("price") if isinstance(offers.get("priceSpecification"),dict) else None
        try: original=float(original) if original is not None else None
        except: original=None
    discount=round((original-price)/original*100) if original and price is not None and original>price else None
    item_id=url.rstrip("/").split("/")[-1].split("?")[0]
    sku=textval(p.get("sku") or p.get("mpn")) or item_id
    brand=textval(p.get("brand"))
    image=p.get("image") or ""
    if isinstance(image,list): image=image[0] if image else ""
    if isinstance(image,dict): image=image.get("url","")
    return {
        "type":"clearance","name":name,"sku":sku,"upc":textval(p.get("gtin13") or p.get("gtin")),
        "original":original,"price":price,"discount":discount,"date":now[:10],
        "department":"Other","verification":"national","source":url,
        "image":image,"brand":brand,
        "notes":"Product page discovered from Home Depot's public Clearance category. Online listing only; Store #0568 shelf price and quantity are not confirmed."
    }

def scrape_clearance(now):
    req=urllib.request.Request(CLEARANCE_URL,headers=HEADERS)
    with urllib.request.urlopen(req,timeout=35) as response:
        html=response.read().decode("utf-8","replace")
    if "errors.edgesuite.net" in html[:12000] or "Access Denied" in html[:12000]:
        raise RuntimeError("Home Depot returned an anti-bot/access-denied page.")
    parser=JsonLdParser(); parser.feed(html)
    found={}
    for block in parser.blocks:
        try: payload=json.loads(block)
        except Exception: continue
        for obj in walk(payload):
            rec=product_record(obj,now)
            if rec: found[rec["source"]]=rec
    # Some product pages expose product JSON in application scripts rather than JSON-LD.
    # Only parse explicit Product objects; never infer a price from arbitrary page text.
    for match in re.finditer(r'<script[^>]*>(.*?)</script>',html,re.I|re.S):
        raw=match.group(1).strip()
        if len(raw)>2_000_000 or '"@type"' not in raw or '"Product"' not in raw: continue
        try: payload=json.loads(raw)
        except Exception: continue
        for obj in walk(payload):
            rec=product_record(obj,now)
            if rec: found[rec["source"]]=rec
    return list(found.values())


def fetch_penny_feed(now):
    req=urllib.request.Request(PENNY_FEED_URL,headers={"User-Agent":"Mozilla/5.0 (compatible; HomeDepotDealRecon/1.0)","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=35) as response:
        payload=json.loads(response.read().decode("utf-8"))
    found=[]
    for item in payload if isinstance(payload,list) else []:
        hd_url=textval(item.get("hdUrl")).strip()
        if not hd_url.startswith("https://www.homedepot.com/p/"):
            continue
        last_seen=textval(item.get("lastSeenAt"))
        states=item.get("states") if isinstance(item.get("states"),dict) else {}
        found.append({
            "type":"penny","name":textval(item.get("name")),"brand":textval(item.get("brand")),
            "sku":textval(item.get("skuFmt") or item.get("sku")),"upc":textval(item.get("upc")),
            "model":textval(item.get("modelNumber")),"internet_number":textval(item.get("internetNumber")),
            "original":item.get("retail"),"price":None,"discount":None,
            "date":last_seen[:10] if last_seen else "",
            "report_count":int(item.get("reports") or 0),"states":states,
            "texas_reports":int(states.get("TX") or 0),
            "report_tier":textval(item.get("tier")),"likelihood":textval(item.get("likelihood")),
            "score":item.get("score"),"source_count":item.get("sourceCount"),
            "verification":"national","source":hd_url,"penny_recon_url":textval(item.get("url")),
            "image":textval(item.get("imageUrl")),"source_name":"Penny Recon",
            "notes":"Penny Recon public watchlist record. Its feed provides retail price and report activity, not a current scanned price or confirmation at Store #0568. Verify the exact SKU and register price."
        })
    return found

def main():
    import base64
    token=os.environ["GITHUB_TOKEN"]
    api=f"https://api.github.com/repos/{REPO}/contents/{PATH}"
    req=urllib.request.Request(api,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(req,timeout=25) as response: current=json.loads(response.read())
    existing=json.loads(base64.b64decode(current["content"]).decode("utf-8"))
    now=datetime.now(timezone.utc).isoformat()
    status_parts=[]
    try:
        penny_items=fetch_penny_feed(now)
        status_parts.append(f"Penny Recon feed: {len(penny_items)} products")
    except Exception as exc:
        penny_items=[]
        status_parts.append("Penny Recon feed unavailable: "+str(exc)[:140])
        print(status_parts[-1])
    try:
        discovered=scrape_clearance(now)
        status_parts.append(f"Home Depot clearance scan: {len(discovered)} products")
    except Exception as exc:
        discovered=[]
        status_parts.append("Home Depot scan unavailable: "+str(exc)[:140])
        print(status_parts[-1])
    # Replace prior Penny Recon snapshots with the newest feed while preserving separately sourced records.
    previous=existing.get("items",[])
    previous=[x for x in previous if "homedepot.com/p/" in (x.get("source") or "") and x.get("name") and x.get("source_name")!="Penny Recon"]
    combined=penny_items+discovered
    known={x.get("source") for x in previous}
    added=[x for x in combined if x["source"] not in known]
    existing["items"]=(combined+previous)[:1000]
    status="; ".join(status_parts)
    history=existing.get("history",[])
    history.insert(0,{"date":now,"new_leads":len(added),"products_found":len(combined),"status":status})
    existing["history"]=history[:60]
    existing["last_updated"]=now
    body=json.dumps(existing,indent=2,ensure_ascii=False)+"\n"
    update={"message":f"Product-level clearance scan: {len(added)} new products","content":base64.b64encode(body.encode()).decode(),"sha":current["sha"]}
    data=json.dumps(update).encode()
    put=urllib.request.Request(api,data=data,method="PUT",headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(put,timeout=30) as response: print("Updated product feed:",response.status,"new:",len(added),"found:",len(discovered))
if __name__=="__main__": main()
