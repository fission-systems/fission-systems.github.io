# Landing page translations

`template.en.html` is the English source of the landing page. Edit it, then run

    python3 tools/i18n/build_i18n.py tools/i18n/template.en.html .

to write `index.html` (English) and `ko/`, `ja/`, `zh-CN/`. Each translation is
an exact English fragment and its Korean, Japanese and Chinese text in
`build_i18n.py`; a fragment that no longer matches the template stops the build,
so a changed English sentence never ships untranslated.

The release block in the hero (between the `fission-release` markers) and the
schema.org `softwareVersion` are written by `tools/release/update_release.py`
when Fission publishes a release (`.github/workflows/release-info.yml`). It
edits those lines in every page in place and touches nothing else; do not edit
the block by hand. Its "Release notes" label is translated here too, so the
template still builds.
