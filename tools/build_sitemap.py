#!/usr/bin/env python3
"""Write sitemap.xml for fission-systems.dev from the published HTML pages.

Every .html page outside tools/ is listed by its canonical URL (index.html as
its directory), with <lastmod> from the page's last commit. The four landing
pages also carry their hreflang alternates. Run from the repository root after
adding or changing a page, and commit the result:

    python3 tools/build_sitemap.py
"""
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

SITE = "https://fission-systems.dev"
LANDING = [("en", "/"), ("ko", "/ko/"), ("ja", "/ja/"), ("zh-CN", "/zh-CN/")]


def url_of(page: Path) -> str:
    path = "/" + page.as_posix()
    return SITE + (path[: -len("index.html")] if path.endswith("/index.html") else path)


def lastmod(page: Path) -> str:
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(page)],
                         capture_output=True, text=True, check=True).stdout.strip()
    if not out:
        raise SystemExit(f"{page} is not committed yet: commit it, then rerun")
    return out


def main() -> None:
    pages = sorted(p for p in Path(".").rglob("*.html")
                   if p.parts[0] not in ("tools", ".git"))
    landing = {SITE + path for _, path in LANDING}
    alternates = "".join(
        f'    <xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{path}"/>\n'
        for code, path in LANDING) + \
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>\n'
    rows = []
    for page in pages:
        url = url_of(page)
        extra = alternates if url in landing else ""
        rows.append(f"  <url>\n    <loc>{escape(url)}</loc>\n    <lastmod>{lastmod(page)}</lastmod>\n{extra}  </url>\n")
    Path("sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(rows) + "</urlset>\n",
        encoding="utf-8")
    print(f"sitemap.xml: {len(rows)} URLs")


if __name__ == "__main__":
    main()
