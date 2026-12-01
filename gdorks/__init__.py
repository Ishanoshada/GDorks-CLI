#!/usr/bin/env python3
"""GDorks catalogue and command-line interface."""

from __future__ import annotations

import argparse
import json
import random
import sys
import webbrowser
from urllib.request import Request, urlopen

__version__ = "0.1.0"
LIVE_API_URL = "https://gdroks.ishanoshada.com/get-dorks"
WEBSITE_URL = "https://gdroks.ishanoshada.com/"
__all__ = [
    "main",
    "get_dorks",
    "get_live_dorks",
    "get_all_dorks",
    "list_categories",
    "DORKS",
]


# ---------------------------------------------------------------------------
# Dork catalogue
# ---------------------------------------------------------------------------
DORKS = {
    "CCTV": [
        'inurl:"view.shtml" "Network Camera"',
        'intitle:"Live View / - AXIS"',
        "inurl:axis-cgi/mjpg",
        'inurl:"ViewerFrame?Mode="',
        'intitle:"WJ-NT104 Main Page"',
        "inurl:indexFrame.shtml Axis",
        "inurl:/view.shtml",
        '"vmonitor" "vmonitor.exe"',
        'intitle:"Toshiba Network Camera"',
        'inurl:"/cgi-bin/viewer/video.jpg"',
    ],
    "Dorks(1M)": [
        'intext:"Powered by" "WordPress"',
        "inurl:'.php?id='",
        'intitle:"index of"',
        'filetype:env "DB_PASSWORD"',
        'filetype:sql "INSERT INTO"',
        "inurl:/phpmyadmin/",
        'intext:"sql syntax near"',
        'filetype:log "password"',
    ],
    "Joomla": [
        'inurl:"index.php?option=com_"',
        "inurl:com_jdownloads",
        "inurl:com_fabrik",
        "inurl:com_k2",
        "inurl:com_media",
        "inurl:com_user",
        "inurl:com_content",
        "inurl:com_weblinks",
        '"Joomla!" intext:"configuration.php"',
        'inurl:administrator/index.php "Joomla!"',
    ],
    "LFI": [
        "inurl:/index.php?page=",
        "inurl:index.php?file=",
        "inurl:/modules.php?name=",
        "inurl:inc/",
        "inurl:include=",
        "inurl:main.php?id=",
        "inurl:page=intro.php",
        "inurl:pagina=",
        "inurl:path=",
        "inurl:index2.php?option=",
    ],
    "Laravel": [
        'inurl:"/storage/logs/laravel.log"',
        "inurl:laravel",
        '"laravel" "telescope"',
        'inurl:"/telescope/requests"',
        '"Whoops! There was an error."',
        'intext:"laravel_session"',
        'inurl:".env" "APP_KEY"',
    ],
    "More-Dorks": [
        'intitle:"index of" "parent directory"',
        "inurl:/phpinfo.php",
        'filetype:bak inurl:"htaccess|passwd|shadow|htusers"',
        'filetype:xls inurl:"email.xls"',
        "filetype:reg reg HKEY_CURRENT_USER",
        'intitle:"phpMyAdmin" "Welcome to phpMyAdmin"',
        '"Fatal error: Call to undefined function"',
    ],
    "Netflix": [
        "site:netflix.com inurl:watch",
        'inurl:"netflix.com/watch"',
        'site:netflix.com "login"',
        'site:netflix.com inurl:"browse"',
        'site:netflix.com intext:"password"',
    ],
    "RFI": [
        "inurl:/?url=",
        "inurl:/?inc=",
        "inurl:/?require=",
        "inurl:/?pg=",
        "inurl:/?style=",
        "inurl:/?lang=",
        "inurl:/?path=",
        "inurl:/?site=",
        "inurl:/?template=",
    ],
    "SQLi": [
        "inurl:index.php?id=",
        "inurl:news.php?id=",
        "inurl:product.php?id=",
        "inurl:article.php?id=",
        "inurl:item.php?id=",
        "inurl:category.php?id=",
        "inurl:page.php?id=",
        "inurl:profile.php?id=",
        "inurl:details.php?id=",
        "inurl:content.php?id=",
        "inurl:view.php?id=",
        "inurl:show.php?id=",
    ],
    "WordPress": [
        "inurl:/wp-content/",
        "inurl:/wp-includes/",
        "inurl:/wp-admin/",
        "inurl:/wp-login.php",
        '"wp-config.php"',
        "inurl:wp-json/wp/v2/users",
        'inurl:"/wp-content/uploads/"',
        'intext:"Powered by WordPress"',
    ],
    "XSS": [
        'inurl:"search.php?q="',
        'inurl:"index.php?search="',
        'inurl:"search?q="',
        'inurl:"query="',
        'inurl:"keyword="',
        'inurl:"s=" "search"',
        'inurl:"q=" "results"',
    ],
}


def list_categories():
    """Return the list of supported dork categories."""
    return list(DORKS.keys())


def get_dorks(category: str, num: int = 10):
    """Return up to ``num`` random dorks for the given category."""
    if category not in DORKS:
        raise ValueError(f"Unknown category: {category}")
    pool = DORKS[category]
    n = max(1, min(int(num), len(pool)))
    return random.sample(pool, n)


def get_live_dorks(category: str, num: int = 10):
    """Fetch dorks for a category from the GDorks live API."""
    request_body = json.dumps(
        {"category": category, "num_dorks": str(num)}
    ).encode("utf-8")
    request = Request(
        LIVE_API_URL,
        data=request_body,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=15) as response:
        raw_response = response.read(1_048_577)

    if len(raw_response) > 1_048_576:
        raise ValueError("Live API response exceeded 1 MiB")
    try:
        result = json.loads(raw_response.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Live API returned invalid JSON") from exc
    if not isinstance(result, dict):
        raise ValueError("Live API returned an invalid response")
    dorks = result.get("dorks")
    if not isinstance(dorks, list) or not all(isinstance(dork, str) for dork in dorks):
        raise ValueError("Live API response must contain a list of dorks")
    return dorks


def get_all_dorks(live: bool = False):
    """Return all categories and their queries from local data or the live API."""
    if live:
        return {
            category: get_live_dorks(category, 100)
            for category in list_categories()
        }
    return {category: list(dorks) for category, dorks in DORKS.items()}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="gdorks",
        description="Browse the bundled GDorks query catalogue.",
    )
    parser.add_argument("--version", action="version", version=f"gdorks {__version__}")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="List all dork categories")
    action.add_argument(
        "--get-all",
        action="store_true",
        help="Print queries for every category",
    )
    action.add_argument(
        "--browser",
        action="store_true",
        help="Open the GDorks website in your browser",
    )
    action.add_argument(
        "--get",
        nargs=2,
        metavar=("CATEGORY", "N"),
        help="Print N queries from CATEGORY",
    )
    parser.add_argument("--live", action="store_true", help="Fetch queries from the live API")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.live and not (args.get or args.get_all):
        parser.error("--live requires --get CATEGORY N or --get-all")

    if args.list:
        categories = list_categories()
        if args.json:
            print(json.dumps({"categories": categories}))
        else:
            print("\n".join(categories))
        return 0

    if args.browser:
        if not webbrowser.open(WEBSITE_URL):
            print("Error: could not open the GDorks website", file=sys.stderr)
            return 1
        return 0

    if args.get_all:
        try:
            results = get_all_dorks(live=args.live)
        except (OSError, TimeoutError, ValueError, TypeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(results, ensure_ascii=False))
        else:
            for category, dorks in results.items():
                print(f"{category}:")
                for dork in dorks:
                    print(f"  {dork}")
        return 0

    if args.get:
        category, count = args.get
        try:
            count = int(count)
            dorks = (
                get_live_dorks(category, count)
                if args.live
                else get_dorks(category, count)
            )
        except (OSError, TimeoutError, ValueError, TypeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps({"category": category, "dorks": dorks}, ensure_ascii=False))
        else:
            print("\n".join(dorks))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
