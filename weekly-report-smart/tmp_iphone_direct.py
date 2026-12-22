"""TEMPORARY (delete after use): which iPhone browsers sent the new Direct visits from Sep 14, 2026? Matomo, read-only.
Writes aggregate counts only (no visitor-level data) to tmp_iphone_direct.zip."""
import os, time, json, zipfile, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
URL, SITE, TOKEN = "https://analytics-cms.whitebeard.me/index.php", 2, os.environ["MATOMO_TOKEN"].strip()
HOSTS = {"OLJ": "www.lorientlejour.com", "OT": "today.lorientlejour.com"}   # web only (apps are tracked as ios:/android:)
WEEKS = ["2026-08-31", "2026-09-07", "2026-09-14", "2026-09-21", "2026-12-14"]
CUTS = {  # name: (API method, extra segment)
    "browsers_direct": ("DevicesDetection.getBrowsers", ";referrerType==direct"),
    "browsers_social": ("DevicesDetection.getBrowsers", ";referrerType==social"),
    "browsers_all":    ("DevicesDetection.getBrowsers", ""),
    "versions_direct": ("DevicesDetection.getBrowserVersions", ";referrerType==direct"),
    "versions_social": ("DevicesDetection.getBrowserVersions", ";referrerType==social"),
    "os_direct_noversion": ("DevicesDetection.getOsVersions", ";referrerType==direct;browserCode==MF;browserVersion=="),
    "pages_direct_noversion": ("Actions.getEntryPageUrls", ";referrerType==direct;browserCode==MF;browserVersion=="),
}
def call(method, seg, week):
    data = {"module": "API", "method": method, "idSite": SITE, "period": "week", "date": week, "segment": seg,
            "format": "JSON", "filter_limit": 40, "flat": 1, "token_auth": TOKEN}   # token in the POST body, never the URL
    wait = 15
    for _ in range(6):
        try:
            r = requests.post(URL, data=data, timeout=600)
            if r.status_code in (429, 500, 502, 503, 504, 520, 522, 524): raise RuntimeError(f"HTTP {r.status_code}")
            out = r.json()
            if isinstance(out, dict) and out.get("result") == "error": raise RuntimeError(out.get("message", "error")[:200])
            return out
        except Exception as e:
            last = str(e)[:200]; time.sleep(wait); wait = min(wait * 2, 120)
    return {"error": last}
jobs = [(b, cut, w) for b in HOSTS for cut in CUTS for w in WEEKS]
def run(job):
    b, cut, w = job; method, extra = CUTS[cut]
    t = time.time(); res = call(method, f"dimension5=={HOSTS[b]};operatingSystemCode==IOS{extra}", w)
    print(f"{b} {cut} {w}: {'ERROR ' + res['error'] if isinstance(res, dict) and 'error' in res else str(len(res)) + ' rows'} ({time.time()-t:.0f}s)", flush=True)
    return job, res
rows, errors = [], []
with ThreadPoolExecutor(4) as ex:
    for (b, cut, w), res in ex.map(run, jobs):
        if isinstance(res, dict): errors.append({"brand": b, "cut": cut, "week": w, **res}); continue
        for x in res:
            rows.append({"brand": b, "cut": cut, "week": w, "label": x.get("label"), "visits": x.get("nb_visits")})
pd.DataFrame(rows).to_csv("tmp_iphone_direct.csv", index=False)
with zipfile.ZipFile("tmp_iphone_direct.zip", "w") as z:
    z.write("tmp_iphone_direct.csv"); z.writestr("errors.json", json.dumps(errors, indent=1))
print("done:", len(rows), "rows,", len(errors), "errors")
