"""Build and validate the standalone review site with Zola 0.19.2."""
from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import tomllib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent
ARTICLE = "2026/learning-perceptual-rules/"
ASSETS = {
    "https://upload.wikimedia.org/wikipedia/commons/1/15/1413_Structure_of_the_Eye.jpg": "human-eye.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/6/65/A_close_up_view_of_two_horses_behind_a_fence_%281%29.jpg": "horses-behind-fence.jpg",
}


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []
        self.ids = set()
        self.images = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "img":
            self.images += 1
        if tag in ("img", "script", "source", "video") and attrs.get("src"):
            self.references.append((attrs["src"], True))
        if tag in ("a", "link") and attrs.get("href"):
            self.references.append((attrs["href"], tag == "link"))


def validate(public, base_url):
    parsed = {}
    for page in public.rglob("*.html"):
        parser = References()
        parser.feed(page.read_text(encoding="utf-8"))
        parsed[page.resolve()] = parser
    base = urlsplit(base_url)
    prefix = base.path.rstrip("/") + "/"
    checked = 0
    for page, parser in parsed.items():
        origin = base_url + "/" + page.relative_to(public).as_posix()
        for reference, asset in parser.references:
            if reference.startswith(("mailto:", "data:", "tel:")):
                continue
            target = urlsplit(urljoin(origin, reference))
            if target.netloc != base.netloc:
                if asset:
                    raise RuntimeError(f"Unbundled page resource: {reference}")
                continue
            if target.path.rstrip("/") == base.path.rstrip("/"):
                target_path = ""
            elif target.path.startswith(prefix):
                target_path = target.path[len(prefix):]
            else:
                raise RuntimeError(f"Link escapes repository path: {reference}")
            destination = (public / unquote(target_path)).resolve()
            if not destination.is_relative_to(public):
                raise RuntimeError(f"Link escapes output: {reference}")
            if destination.is_dir():
                destination /= "index.html"
            if not destination.is_file():
                raise RuntimeError(f"Missing target in {page.name}: {reference}")
            if target.fragment and destination.suffix == ".html":
                if unquote(target.fragment) not in parsed[destination].ids:
                    raise RuntimeError(f"Missing anchor: {reference}")
            checked += 1
    article = public / ARTICLE / "index.html"
    text = article.read_text(encoding="utf-8")
    if "Review draft" not in text or "TODO: CSD faculty" in text:
        raise RuntimeError("Draft status was not rendered correctly")
    if "localhost" in text or "127.0.0.1" in text:
        raise RuntimeError("A local preview URL remains in the article")
    if parsed[article.resolve()].images < 13:
        raise RuntimeError("An article illustration is missing")
    print(json.dumps({"html_pages": len(parsed), "local_references_checked": checked,
                      "images_in_article_page": parsed[article.resolve()].images,
                      "output": str(public)}, indent=2))


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--zola", default="zola")
    args = args.parse_args()
    public = (ROOT / "public").resolve()
    if public.parent != ROOT:
        raise RuntimeError("Build output must remain inside this repository")
    config = tomllib.loads((ROOT / "site/config.toml").read_text(encoding="utf-8"))
    base_url = config["base_url"].rstrip("/")
    source = ROOT / "site/content" / (ARTICLE.rstrip("/") + ".md")
    if any(delimiter in source.read_text(encoding="utf-8") for delimiter in ("\\(", "\\[", "$$")):
        raise RuntimeError("Math expressions were added; enable and bundle KaTeX before publishing")
    subprocess.run([args.zola, "--root", str(ROOT / "site"), "build", "--drafts", "--force",
                    "--output-dir", str(public)], check=True)
    for page in public.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        for url, name in ASSETS.items():
            text = text.replace(url, base_url + "/review-assets/" + name)
        page.write_text(text, encoding="utf-8")
    (public / ARTICLE / source.name).write_bytes(source.read_bytes())
    destination = html.escape(base_url + "/" + ARTICLE, quote=True)
    (public / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex, nofollow">'
        f'<meta http-equiv="refresh" content="0; url={destination}">'
        f'<link rel="canonical" href="{destination}">'
        '<title>Learning a Visual Grammar from Natural Images</title></head>'
        f'<body><p><a href="{destination}">Read the blog post</a></p></body></html>\n',
        encoding="utf-8")
    (public / ".nojekyll").touch()
    (public / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    validate(public, base_url)


if __name__ == "__main__":
    main()
