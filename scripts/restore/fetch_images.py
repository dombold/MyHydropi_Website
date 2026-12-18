"""Parallel image fetch from the Wayback Machine with CDX fallback.

usage: python fetch_images2.py <images.json> <public_dir>
"""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

imgs = json.load(open(sys.argv[1]))
pub = sys.argv[2]


def get(url, dest):
    r = subprocess.run(["curl", "-sL", "--max-time", "120", "-o", dest, "-w", "%{http_code} %{content_type}", url],
                       capture_output=True, text=True)
    return r.stdout.startswith("200 image") and os.path.getsize(dest) > 100


def cdx(prefix):
    q = f"https://web.archive.org/cdx/search/cdx?url={quote(prefix, safe='')}*&output=json&fl=original,timestamp,mimetype&filter=statuscode:200&filter=mimetype:image.*"
    r = subprocess.run(["curl", "-s", "--max-time", "60", q], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)[1:]
    except Exception:
        return []


def wait_for_archive():
    while subprocess.run(["curl", "-sI", "--max-time", "20", "-o", "/dev/null", "-w", "%{http_code}", "https://web.archive.org/"], capture_output=True, text=True).stdout in ("", "000", "429"):
        print("archive unreachable, waiting 120s", flush=True)
        time.sleep(120)


def fetch(item):
    u, loc = item
    if not (os.path.exists(pub + loc) and os.path.getsize(pub + loc) > 100):
        wait_for_archive()
        time.sleep(4)
    dest = pub + loc
    if os.path.exists(dest) and os.path.getsize(dest) > 100:
        return (loc, "skip")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for _ in range(2):
        if get(f"https://web.archive.org/web/2021id_/{u}", dest):
            return (loc, "ok")
        time.sleep(8)
    # Fallback: any capture of this file, or of a resized variant (name-WxH.ext).
    path = re.sub(r"^https://", "", u)
    stem, ext = os.path.splitext(path)
    rows = cdx(path.split("//")[-1]) or cdx(re.sub(r"-\d+x\d+$", "", stem))
    exact = [r for r in rows if r[0].endswith(os.path.basename(path))]
    sized = [r for r in rows if re.search(r"-(\d+)x(\d+)" + re.escape(ext) + "$", r[0])]
    sized.sort(key=lambda r: -int(re.search(r"-(\d+)x\d+", r[0]).group(1)))
    for orig, ts, _ in exact + sized:
        if get(f"https://web.archive.org/web/{ts}id_/{orig}", dest):
            return (loc, "ok-fallback " + orig.split("/")[-1])
    if os.path.exists(dest):
        os.remove(dest)
    return (loc, "FAIL")


fails = []
with ThreadPoolExecutor(max_workers=1) as ex:
    for i, (loc, status) in enumerate(ex.map(fetch, sorted(imgs.items()))):
        print(i, status, loc, flush=True)
        if status == "FAIL":
            fails.append(loc)
json.dump(fails, open(sys.argv[1] + ".fails", "w"), indent=1)
print("done, failures:", len(fails))
