#!/usr/bin/env python3
"""Write blog/feed.xml (Atom) for fission-systems.dev from the blog posts.

Each blog/*.html page other than index.html is an entry. Its title, summary,
URL and date come from the page's own og:title, description, og:url and
article:published_time tags, so a post carries its metadata once. Run from the
repository root after adding or changing a post, and commit the result:

    python3 tools/build_feed.py
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

SITE = "https://fission-systems.dev"


def tag(html: str, attr: str, name: str, page: Path) -> str:
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', html)
    if not m:
        raise SystemExit(f"{page}: no <meta {attr}=\"{name}\">")
    return m.group(1)


def main() -> None:
    entries = []
    for page in sorted(Path("blog").glob("*.html")):
        if page.name == "index.html":
            continue
        html = page.read_text(encoding="utf-8")
        entries.append({
            "title": tag(html, "property", "og:title", page),
            "summary": tag(html, "name", "description", page),
            "url": tag(html, "property", "og:url", page),
            "date": tag(html, "property", "article:published_time", page),
        })
    entries.sort(key=lambda e: (e["date"], e["url"]), reverse=True)
    updated = entries[0]["date"] if entries else "1970-01-01"
    rows = "".join(
        "  <entry>\n"
        f"    <title>{escape(e['title'])}</title>\n"
        f"    <link href=\"{escape(e['url'])}\"/>\n"
        f"    <id>{escape(e['url'])}</id>\n"
        f"    <published>{e['date']}T00:00:00Z</published>\n"
        f"    <updated>{e['date']}T00:00:00Z</updated>\n"
        f"    <summary>{escape(e['summary'])}</summary>\n"
        "  </entry>\n" for e in entries)
    Path("blog/feed.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        "  <title>Fission blog</title>\n"
        "  <subtitle>Notes from building Fission, a decompiler CLI for agents and scripts.</subtitle>\n"
        f"  <link href=\"{SITE}/blog/\"/>\n"
        f"  <link rel=\"self\" href=\"{SITE}/blog/feed.xml\"/>\n"
        f"  <id>{SITE}/blog/</id>\n"
        f"  <updated>{updated}T00:00:00Z</updated>\n"
        "  <author><name>Fission Systems</name></author>\n"
        + rows + "</feed>\n", encoding="utf-8")
    print(f"blog/feed.xml: {len(entries)} entries")


if __name__ == "__main__":
    main()
