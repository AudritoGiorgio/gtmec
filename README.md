# GTmec website

Static site in Italian and English, served with GitHub Pages from the root of `main`.

- `build.py` holds the texts and writes the five HTML pages: `python3 build.py`
- `style.css`, `script.js`, `img/` and `fonts/` are used as they are

At the top of `build.py`:

- `COMPANY` holds phone, email, address, VAT number and privacy page. Empty values do not appear on the site.
- `PROJECTS` holds the real projects. While it is empty, the Projects pages and links are hidden.
- `PUBLIC` is `False`, so search engines are asked not to list the site. Set it to `True` when the data is complete.

Font: Hanken Grotesk, SIL Open Font License 1.1.
