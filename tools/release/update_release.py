#!/usr/bin/env python3
"""Write the current Fission release into the landing pages.

Usage: update_release.py <tag> <YYYY-MM-DD> [--site .] [--allow-rollback]

Each landing page (index.html, ko/, ja/, zh-CN/, the English template) and
/install/ has one generated block in the hero's link row, between
`<!-- fission-release:begin ... -->` and `<!-- fission-release:end -->`:
a link to the release's page with its downloads, the version and date, and
a link to its release notes. The labels come from the page's language. The
schema.org data gets the same `softwareVersion`, and a command pinned with
`--tag vX.Y.Z` (cargo install) gets the new tag. Nothing else in a page is
touched, so hand-written content and design stay as they are; the pages are
edited in place rather than regenerated from the template.

A page without the block gets it in place of its "Latest release" link (the
first run). A tag older than the one on the pages is refused unless
--allow-rollback. Writes nothing when every page already says this release.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PAGES = ("index.html", "ko/index.html", "ja/index.html", "zh-CN/index.html", "tools/i18n/template.en.html", "install/index.html")
REPO = "https://github.com/fission-systems/Fission"
DOCS = "https://docs.fission-systems.dev"
TAG = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# (Latest release, Release notes) per <html lang>. "Latest release" is the
# label build_i18n.py already translates; keep both in step with it.
LABELS = {
    "en": ("Latest release", "Release notes"),
    "ko": ("최신 릴리스", "릴리스 노트"),
    "ja": ("最新リリース", "リリースノート"),
    "zh-CN": ("最新版本", "发行说明"),
}
BLOCK = re.compile(r"[ \t]*<!-- fission-release:begin [^\n]*-->\n.*?<!-- fission-release:end -->\n", re.S)
FIRST_RUN = re.compile(r'[ \t]*<a href="https://github\.com/fission-systems/Fission/releases/latest">([^<]+)</a>\n')
CURRENT = re.compile(r'data-fission-release="(v[^"]+)"')
LD_VERSION = re.compile(r'"softwareVersion": "[^"]*"')
LD_ANCHOR = re.compile(r'("downloadUrl": "[^"]*")')
# Commands that build a specific release from source (cargo install --tag).
PINNED_TAG = re.compile(r"(--tag )v\d+\.\d+\.\d+\b")


def version_key(tag: str) -> tuple[int, int, int]:
    m = TAG.match(tag)
    if not m:
        raise SystemExit(f"not a final release tag: {tag!r}")
    return tuple(int(g) for g in m.groups())


def block(lang: str, tag: str, date: str, indent: str = "      ") -> str:
    latest, notes = LABELS[lang]
    return (
        f"{indent}<!-- fission-release:begin {tag} (tools/release/update_release.py writes this block) -->\n"
        f'{indent}<a href="{REPO}/releases/tag/{tag}" data-fission-release="{tag}">{latest}</a>\n'
        f'{indent}<span class="release-meta">{tag} · {date}</span>\n'
        f'{indent}<a href="{DOCS}/changelog/{tag}/">{notes}</a>\n'
        f"{indent}<!-- fission-release:end -->\n"
    )


def page_lang(text: str) -> str:
    m = re.search(r'<html lang="([^"]+)"', text)
    lang = m.group(1) if m else "en"
    if lang not in LABELS:
        raise SystemExit(f"no labels for language {lang!r}")
    return lang


def update_page(text: str, tag: str, date: str) -> str:
    lang = page_lang(text)
    new = block(lang, tag, date)
    blocks = BLOCK.findall(text)
    if len(blocks) == 1:
        text = BLOCK.sub(lambda _m: new, text)
    elif not blocks and len(FIRST_RUN.findall(text)) == 1:
        text = FIRST_RUN.sub(lambda _m: new, text)
    else:
        raise SystemExit("expected exactly one release block (or one Latest release link to replace)")
    version = f'"softwareVersion": "{tag[1:]}"'
    if LD_VERSION.search(text):
        text = LD_VERSION.sub(version, text, count=1)
    elif len(LD_ANCHOR.findall(text)) == 1:
        text = LD_ANCHOR.sub(lambda m: f"{m.group(1)}, {version}", text)
    return PINNED_TAG.sub(lambda m: m.group(1) + tag, text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("date")
    ap.add_argument("--site", default=".")
    ap.add_argument("--allow-rollback", action="store_true")
    args = ap.parse_args(argv)
    version_key(args.tag)
    if not DATE.match(args.date):
        raise SystemExit(f"not a YYYY-MM-DD date: {args.date!r}")
    site = Path(args.site)
    texts = {p: (site / p).read_text(encoding="utf-8") for p in PAGES}
    on_page = {m for t in texts.values() for m in CURRENT.findall(t)}
    for current in on_page:
        if version_key(current) > version_key(args.tag) and not args.allow_rollback:
            raise SystemExit(f"the pages show {current}, newer than {args.tag}; pass --allow-rollback to go back")
    changed = []
    for path, text in texts.items():
        new = update_page(text, args.tag, args.date)
        if new != text:
            (site / path).write_text(new, encoding="utf-8")
            changed.append(path)
    print(f"{args.tag} ({args.date}): " + (", ".join(changed) if changed else "no change"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
