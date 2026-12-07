# GDorks CLI

A Python package and command-line tool for browsing its bundled search-query
catalogue. Local mode does not start a web server or make network requests.

## Related projects

- [GDorks-CLI](https://github.com/Ishanoshada/GDorks-CLI) — this Python
  package and command-line interface.
- [GDorks-web](https://github.com/Ishanoshada/GDorks-web) — a Flask web app
  for browsing and retrieving dorks from the GDorks repository.
- [GDorks](https://github.com/Ishanoshada/GDorks) — the main GDorks catalogue,
  with 320+ categories and a web app.

## Installation

Install from PyPI:

```bash
pip install gdorks
```

For development, install the local checkout in editable mode:

```bash
python -m pip install -e .
```

## Use

```bash
gdorks --list
gdorks --list --json
gdorks --get SQLi 10
gdorks --get SQLi 10 --json
gdorks --get CCTV 10 --live
gdorks --get-all
gdorks --get-all --json
gdorks --get-all --live
gdorks --browser
```

`--get-all` prints queries for every category. With `--live`, it requests up
to 100 queries per category from the GDorks API. `--live` with `--get` sends
that category and count to the API. `--browser` opens the GDorks website. Use
search queries only with systems you own or are authorized to assess.

## Test

```bash
python -m unittest discover -s tests -v
```

![Views](https://dynamic-repo-badges.vercel.app/svg/count/7/Repository%20Views/gdorks-cli)

