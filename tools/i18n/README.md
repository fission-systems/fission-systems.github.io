# Landing page translations

`template.en.html` is the English source of the landing page. Edit it, then run

    python3 tools/i18n/build_i18n.py tools/i18n/template.en.html .

to write `index.html` (English) and `ko/`, `ja/`, `zh-CN/`. Each translation is
an exact English fragment and its Korean, Japanese and Chinese text in
`build_i18n.py`; a fragment that no longer matches the template stops the build,
so a changed English sentence never ships untranslated.
