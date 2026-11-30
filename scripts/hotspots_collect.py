#!/usr/bin/env python3
"""Collect new hotspot candidates from public APIs (no LLM, no X).

Output: JSON list of {title, summary, links, topic?} on stdout (and --out file).
Title and summary are taken verbatim from the source (title + a one-line template
with source name and a public metric). Failures on one source are skipped.
"""
from __future__ import annotations
import json, os, sys, datetime, urllib.request, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
UA = {"User-Agent": "IdeaLab-hotspots/1.0 (+https://ideas.incidental.site)"}
SH = datetime.timezone(datetime.timedelta(hours=8))

def get(url, timeout=20, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def hn():
    out = []
    q = "https://hn.algolia.com/api/v1/search_by_date?query=AI%20OR%20LLM%20OR%20agent&tags=story&hitsPerPage=30"
    d = json.loads(get(q))
    for h in d.get("hits") or []:
        title = (h.get("title") or "").strip()
        if not title:
            continue
        link = h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}"
        disc = f"https://news.ycombinator.com/item?id={h['objectID']}"
        pts = h.get("points") or 0
        links = [link] if link.startswith("http") else []
        if disc not in links:
            links.append(disc)
        out.append({
            "title": title,
            "summary": f"Hacker News · {pts} points · {title}",
            "links": links,
        })
    return out

def github():
    since = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    h = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    url = f"https://api.github.com/search/repositories?q=created:%3E{since}+stars:%3E10&sort=stars&order=desc&per_page=20"
    d = json.loads(get(url, headers=h))
    out = []
    for x in d.get("items") or []:
        title = x.get("full_name") or ""
        desc = (x.get("description") or "").strip()
        link = x.get("html_url") or ""
        if not title or not link.startswith("http"):
            continue
        stars = x.get("stargazers_count") or 0
        summary = f"GitHub · {stars} stars" + (f" · {desc[:180]}" if desc else "")
        out.append({"title": title if not desc else f"{title} — {desc[:80]}", "summary": summary, "links": [link]})
    return out

def v2ex():
    out = []
    try:
        rows = json.loads(get("https://www.v2ex.com/api/topics/hot.json"))
    except Exception:
        return out
    for x in rows or []:
        title = (x.get("title") or "").strip()
        link = x.get("url") or ""
        if not title or not str(link).startswith("http"):
            continue
        out.append({
            "title": title,
            "summary": f"V2EX · {x.get('replies', 0)} replies · {title}",
            "links": [link],
        })
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/hotspots-new.json")
    args = ap.parse_args()
    found, stat = [], {}
    for name, fn in (("hn", hn), ("github", github), ("v2ex", v2ex)):
        try:
            rows = fn()
            found.extend(rows)
            stat[name] = len(rows)
        except Exception as e:
            stat[name] = "ERR " + type(e).__name__ + " " + str(e)[:80]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(found, f, ensure_ascii=False, indent=1)
    print(json.dumps({"wrote": args.out, "count": len(found), "sources": stat, "at": datetime.datetime.now(SH).isoformat(timespec="seconds")}, ensure_ascii=False))
    # non-zero only if every source failed and we have nothing
    if not found and all(isinstance(v, str) for v in stat.values()):
        sys.exit(2)

if __name__ == "__main__":
    main()
