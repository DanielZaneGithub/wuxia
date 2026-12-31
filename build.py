#!/usr/bin/env python3
"""Builds the website and RSS feed into _site from articles/*.md.

Usage: python build.py https://USER.github.io/REPO/ [--now "2027-01-31 12:00"]
Articles whose publish time is still in the future are left out.
"""
import argparse
import html
import shutil
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown

TITLE = "Rivers and Lakes"
SUBTITLE = "The ideas behind wuxia and xianxia"
TZ = ZoneInfo("Europe/Bratislava")
ROOT = Path(__file__).parent
OUT = ROOT / "_site"
E_ = html.escape


def load(path):
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = {}
    for line in head.strip().splitlines():
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    missing = {"title", "glyph", "publish", "summary"} - meta.keys()
    if missing:
        raise SystemExit(f"{path.name}: missing {', '.join(sorted(missing))}")
    meta["id"] = path.stem
    meta["dt"] = datetime.strptime(meta["publish"], "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    meta["date"] = f"{meta['dt'].day} {meta['dt']:%B %Y}"
    meta["html"] = markdown.markdown(body.strip(), extensions=["sane_lists"])
    return meta


def page(title, body, prefix, description):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E_(title)}</title>
<meta name="description" content="{E_(description)}">
<link rel="stylesheet" href="{prefix}style.css">
<link rel="alternate" type="application/rss+xml" title="{TITLE}" href="{prefix}feed.xml">
</head>
<body>
{body}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--now")
    args = ap.parse_args()
    base = args.base.rstrip("/") + "/"
    now = datetime.now(TZ)
    if args.now:
        now = datetime.strptime(args.now, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)

    everything = sorted((load(p) for p in (ROOT / "articles").glob("*.md")), key=lambda a: a["dt"])
    for number, a in enumerate(everything, 1):
        a["part"] = f"Part {number}"
    live = [a for a in everything if a["dt"] <= now]

    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "articles").mkdir(parents=True)
    shutil.copy(ROOT / "style.css", OUT / "style.css")

    for i, a in enumerate(live):
        nav = ""
        if i > 0:
            nav += f'<a href="{live[i-1]["id"]}.html">Previous: {E_(live[i-1]["title"])}</a>'
        if i + 1 < len(live):
            nav += f'<a href="{live[i+1]["id"]}.html">Next: {E_(live[i+1]["title"])}</a>'
        body = (
            f'<header class="top"><a href="../index.html">{TITLE}</a></header>\n<main>\n<article>\n'
            f'<p class="glyph" lang="zh" aria-hidden="true">{a["glyph"]}</p>\n<h1>{E_(a["title"])}</h1>\n'
            f'<p class="date">{a["part"]}, {a["date"]}</p>\n{a["html"]}\n</article>\n<nav>{nav}</nav>\n</main>'
        )
        (OUT / "articles" / f'{a["id"]}.html').write_text(
            page(f'{a["title"]} | {TITLE}', body, "../", a["summary"]), encoding="utf-8")

    rows = "".join(
        f'<li><a href="articles/{a["id"]}.html"><span class="mark" lang="zh" aria-hidden="true">{a["glyph"]}</span>'
        f'<span class="text"><strong>{E_(a["title"])}</strong><span>{E_(a["summary"])}</span>'
        f'<small>{a["part"]}, {a["date"]}</small></span></a></li>\n'
        for a in live
    )
    home = (f'<main class="home">\n<h1>{TITLE}</h1>\n<p class="sub">{SUBTITLE}</p>\n<ul class="list">\n{rows}</ul>\n'
            f'<p class="feed"><a href="feed.xml">RSS feed</a></p>\n</main>')
    (OUT / "index.html").write_text(page(TITLE, home, "", SUBTITLE), encoding="utf-8")

    items = "".join(
        f'<item><title>{E_(a["title"])}</title><link>{base}articles/{a["id"]}.html</link>'
        f'<guid isPermaLink="false">rivers-and-lakes/{a["id"]}</guid><pubDate>{format_datetime(a["dt"])}</pubDate>'
        f'<description>{E_(a["summary"])}</description>'
        f'<content:encoded>{E_(a["html"])}</content:encoded></item>\n'
        for a in reversed(live)
    )
    (OUT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
        'xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
        f'<title>{TITLE}</title><link>{base}</link><description>{SUBTITLE}</description><language>en-gb</language>'
        f'<atom:link href="{base}feed.xml" rel="self" type="application/rss+xml"/>'
        f'<lastBuildDate>{format_datetime(now)}</lastBuildDate>\n{items}</channel></rss>\n', encoding="utf-8")
    print(f"{len(live)} of {len(everything)} articles published")


if __name__ == "__main__":
    main()
