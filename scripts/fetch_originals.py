#!/usr/bin/env python3
"""
Download every source photograph from Wikimedia Commons into ./originals.

The originals are the unmodified files as uploaded by their photographers.
They are deliberately not committed to this repository (~700 MB), but every
direct URL lives in credits.json, so the whole set is reproducible:

    python3 scripts/fetch_originals.py
    python3 scripts/render.py

Already-downloaded files are skipped, so this is safe to re-run.
"""
import json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "originals")
CREDITS = json.load(open(os.path.join(ROOT, "credits.json")))

# Wikimedia asks for a descriptive User-Agent identifying the tool.
UA = "golfy-wallpapers/1.0 (https://github.com/; reproducible wallpaper build)"


def fetch(url, dest, tries=4):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=240) as r, open(dest, "wb") as f:
                f.write(r.read())
            return True
        except Exception as e:
            print(f"    retry {attempt + 1}/{tries}: {e}")
            time.sleep(4 * (attempt + 1))
    return False


def main():
    os.makedirs(ORIG, exist_ok=True)
    ok = skipped = failed = 0
    for r in sorted(CREDITS, key=lambda x: x["number"]):
        safe = re.sub(r"[/:]", "-", r["original_filename"])
        dest = os.path.join(ORIG, f"{r['number']:02d} -- {safe}")
        if os.path.exists(dest) and os.path.getsize(dest) > 50_000:
            skipped += 1
            continue
        print(f"[{r['number']:02d}] {r['course']} ({r['original_resolution']})")
        if fetch(r["direct_file_url"], dest):
            ok += 1
            time.sleep(1.2)          # be polite to Wikimedia
        else:
            failed += 1
            print(f"    FAILED - fetch manually from {r['source_page']}")
    print(f"\ndownloaded {ok}, already present {skipped}, failed {failed}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
