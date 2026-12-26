#!/usr/bin/env python3
"""Sync upstream catalogue into this repo, filter store本体, rewrite URLs."""
import json, hashlib, os, urllib.request

UPSTREAM = "https://sensus.yuzhoutong.xyz/v1/spappstore.json"
BASE = "https://sensus.yuzhoutong.xyz"
DROP_IDS = {"0x5A000003"}  # upstream store本体, avoid dual-store conflict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def main():
    cat = json.loads(fetch(UPSTREAM))
    apps = []
    for a in cat.get("apps", []):
        if a.get("id") in DROP_IDS:
            continue
        url = a.get("url", "")
        if url.startswith("/"):
            url = BASE + url
        data = fetch(url)
        sha = hashlib.sha256(data).hexdigest()
        assert sha == a.get("sha256"), f"hash mismatch {a.get('id')}"
        fname = f"{a['id']}-{a.get('version','1')}.zip"
        with open(os.path.join(ROOT, "packages", fname), "wb") as f:
            f.write(data)
        a = dict(a)
        a["url"] = f"packages/{fname}"
        a["size"] = len(data)
        apps.append(a)
    # merge own apps listed in own-apps.json if present
    own_path = os.path.join(ROOT, "own-apps.json")
    if os.path.exists(own_path):
        apps += json.load(open(own_path))
    out = {"format": 1, "name": "Sensus Apps", "apps": apps}
    with open(os.path.join(ROOT, "spappstore.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"synced {len(apps)} apps")

if __name__ == "__main__":
    main()
