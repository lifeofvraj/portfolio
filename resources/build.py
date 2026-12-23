#!/usr/bin/env python3
"""Generate the static Resources hub and article pages from resources.json.

Zero dependencies. Run from the repository root:

    python3 resources/build.py
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "resources.json"
SITE_URL = "https://lifeofvraj.github.io/portfolio/"

THEME_BUTTON = """<button class="btn o mode" id="theme" aria-label="Switch to night mode" title="Day or night"><svg class="moon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg><svg class="sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>"""
FONT_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">"""


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def word_count(text: str) -> int:
    cleaned = re.sub(r"[#*_`\[\]()>-]", " ", text)
    return len([w for w in cleaned.split() if w])


def reading_time(text: str) -> str:
    minutes = max(1, round(word_count(text) / 200))
    return f"{minutes} min read"


def strip_publishing_metadata(markdown: str) -> str:
    text = markdown.replace("\r\n", "\n").strip() + "\n"
    if text.lstrip().startswith("# Publishing Metadata"):
        parts = re.split(r"\n---\n", text, maxsplit=1)
        if len(parts) == 2:
            return parts[1].strip() + "\n"
    return text


def inline(text: str) -> str:
    escaped = html.escape(text, quote=False)

    def link(match: re.Match[str]) -> str:
        label, href = match.group(1), match.group(2)
        extra = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        return f'<a href="{html.escape(href, quote=True)}"{extra}>{label}</a>'

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def is_table_separator(line: str) -> bool:
    return bool(re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", line))


def split_table_row(line: str) -> list[str]:
    row = line.strip().strip("|")
    return [cell.strip() for cell in row.split("|")]


def markdown_to_html(markdown: str) -> str:
    lines = markdown.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    skipped_title = False
    skipped_dek = False

    def flush_paragraph(buf: list[str]) -> None:
        if not buf:
            return
        text = " ".join(part.strip() for part in buf).strip()
        if not text:
            return
        if text.startswith("**TL;DR:**") or text.startswith("TL;DR:"):
            out.append(f'<aside class="tldr"><p>{inline(text)}</p></aside>')
        elif text.startswith("*") and text.endswith("*") and text.count("*") == 2:
            out.append(f'<p class="bio">{inline(text)}</p>')
        else:
            out.append(f"<p>{inline(text)}</p>")

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            out.append("<hr>")
            i += 1
            continue

        heading = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            if level == 1 and not skipped_title:
                skipped_title = True
                i += 1
                continue
            out.append(f"<h{level}>{inline(title)}</h{level}>")
            i += 1
            continue

        if (
            not skipped_dek
            and skipped_title
            and stripped.startswith("*")
            and stripped.endswith("*")
            and not stripped.startswith("**")
        ):
            skipped_dek = True
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
            headers = split_table_row(stripped)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline(h)}</th>" for h in headers)
            body = []
            for row in rows:
                cells = "".join(f"<td>{inline(c)}</td>" for c in row)
                body.append(f"<tr>{cells}</tr>")
            out.append(
                '<div class="table-wrap"><table><thead><tr>'
                + thead
                + "</tr></thead><tbody>"
                + "".join(body)
                + "</tbody></table></div>"
            )
            continue

        ul = re.match(r"^[-*]\s+(.*)$", stripped)
        ol = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ul or ol:
            ordered = bool(ol)
            tag = "ol" if ordered else "ul"
            items = []
            pattern = r"^\d+\.\s+(.*)$" if ordered else r"^[-*]\s+(.*)$"
            while i < len(lines):
                item = re.match(pattern, lines[i].strip())
                if not item:
                    break
                items.append(f"<li>{inline(item.group(1))}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        buf = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
            r"^(#{1,3}\s+|[-*]\s+|\d+\.\s+|\||---$)", lines[i].strip()
        ):
            buf.append(lines[i].strip())
            i += 1
        flush_paragraph(buf)

    return "\n".join(out)


def nav_html(home: str, resources: str, current: bool) -> str:
    current_attr = ' aria-current="page"' if current else ""
    return f"""<nav><div class="w"><a class="logo" href="{home}"><span class="mark" aria-hidden="true">VS</span>Vraj Shah</a><div class="links"><a href="{home}#marketing">Marketing</a><a href="{home}#creative">Creative Direction</a><a href="{home}#work">Case studies</a><a href="{resources}"{current_attr}>Resources</a></div><div class="nav-end"><span class="count">Guides · PDFs</span>{THEME_BUTTON}<a class="btn s" href="https://www.linkedin.com/in/lifeofvraj" target="_blank" rel="noopener">Let's talk</a></div></div></nav>"""


def footer_html(home: str, resources: str) -> str:
    return f'<footer><div class="w">Vraj R Shah, Ahmedabad, India · <a href="{resources}">Resources</a> · <a href="{home}">Portfolio</a></div></footer>'


def page_shell(
    *,
    title: str,
    description: str,
    canonical: str,
    og_type: str,
    css_href: str,
    js_href: str,
    home: str,
    resources: str,
    current_resources: bool,
    body: str,
    extra_head: str = "",
) -> str:
    site_css = "../../site.css" if css_href.startswith("../") else "../site.css"
    favicon = "../../favicon.svg" if css_href.startswith("../") else "../favicon.svg"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>(function(){{var p=location.pathname;if(!p.endsWith("/")&&!/\\.[a-z0-9]+$/i.test(p))location.replace(p+"/"+location.search+location.hash)}})();</script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:url" content="{esc(canonical)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<link rel="icon" href="{esc(favicon)}" type="image/svg+xml">
{extra_head}{FONT_LINKS}
<link rel="stylesheet" href="{esc(site_css)}">
<link rel="stylesheet" href="{esc(css_href)}">
</head>
<body class="muse">
{nav_html(home, resources, current_resources)}
{body}
{footer_html(home, resources)}
<script src="{esc(js_href)}"></script>
</body>
</html>
"""


def badge_for(item: dict) -> str:
    if item.get("type") == "article":
        return item.get("readingTime") or "Article"
    pages = item.get("pages")
    file_type = item.get("fileType") or "File"
    if pages:
        return f"{file_type} · {pages} pages"
    return file_type


def category_label(item: dict) -> str:
    cats = item.get("categories") or []
    labels = {"articles": "Article", "downloads": "Download", "templates": "Template"}
    return " · ".join(labels.get(c, c.title()) for c in cats) or item.get("type", "Resource").title()


def card_html(item: dict) -> str:
    href = item["href"]
    download_attr = " download" if item.get("download") else ""
    cats = " ".join(item.get("categories") or [])
    search = " ".join(
        [
            item.get("title", ""),
            item.get("summary", ""),
            category_label(item),
            " ".join(item.get("keywords") or []),
        ]
    )
    return f"""<a class="card" href="{esc(href)}"{download_attr} data-categories="{esc(cats)}" data-search="{esc(search)}">
  <div class="meta"><span class="pill">{esc(category_label(item))}</span><small>{esc(badge_for(item))}</small></div>
  <h3>{esc(item["title"])}</h3>
  <p>{esc(item["summary"])}</p>
  <b class="go">{esc(item.get("cta") or "Open")} →</b>
</a>"""


def build_hub(manifest: dict) -> None:
    site = manifest["site"]
    items = manifest["items"]
    cards = "\n".join(card_html(item) for item in items)
    body = f"""<main>
<section class="w hero-res">
  <a class="back" href="../">← Portfolio</a>
  <p class="eyebrow">A practical library</p>
  <h1>Resources</h1>
  <p class="lead">{esc(site["subtitle"])}</p>
</section>
<section class="w" style="padding-bottom:20px">
  <div class="toolbar">
    <div class="filter" role="group" aria-label="Filter resources">
      <button type="button" data-filter="all" aria-pressed="true">All</button>
      <button type="button" data-filter="articles" aria-pressed="false">Articles</button>
      <button type="button" data-filter="downloads" aria-pressed="false">Downloads</button>
      <button type="button" data-filter="templates" aria-pressed="false">Templates</button>
    </div>
    <label class="search"><span hidden>Search resources</span><input id="resource-search" type="search" placeholder="Search resources" autocomplete="off"></label>
  </div>
  <div class="cards" id="resource-grid">
{cards}
  </div>
  <p class="empty" id="resource-empty" hidden>No resources match that filter.</p>
</section>
<section class="w">
  <div class="callout">
    <p class="eyebrow">Downloads</p>
    <h2>Keep the guides open while you work.</h2>
    <p>PDFs download instantly. There is no email gate.</p>
    <div class="row">
      <a class="btn" href="downloads/meta-muse-guide.pdf" download>Download the Meta Muse guide</a>
      <a class="btn o" href="downloads/2027-Global-Marketing-Calendar-Vraj-Shah.pdf" download>Download the 2027 calendar</a>
    </div>
  </div>
</section>
<section class="w end">
  <div class="end-card">
    <p class="eyebrow">Let's work</p>
    <h2>Want this built for your brand?</h2>
    <p>Tell me what you are launching. I will tell you what I would post, test, or download first.</p>
    <div class="row">
      <a class="btn" href="{esc(site["linkedin"])}" target="_blank" rel="noopener">Message me on LinkedIn</a>
      <a class="btn o" href="../">Back to the portfolio</a>
    </div>
  </div>
</section>
</main>"""
    html_out = page_shell(
        title=f'{site["title"]} · Vraj Shah',
        description=site["subtitle"],
        canonical=SITE_URL + "resources/",
        og_type="website",
        css_href="resources.css",
        js_href="resources.js",
        home="../",
        resources="./",
        current_resources=True,
        body=body,
    )
    (ROOT / "index.html").write_text(html_out, encoding="utf-8")


def article_source_text(item: dict) -> str:
    source = ROOT / item["source"]
    return strip_publishing_metadata(source.read_text(encoding="utf-8"))


def build_article(item: dict, site: dict) -> None:
    markdown = article_source_text(item)
    item["readingTime"] = reading_time(markdown)
    body_html = markdown_to_html(markdown)
    slug = item["slug"]
    companion = item.get("companion") or {}
    download_block = ""
    if companion.get("file"):
        pages = companion.get("pages")
        meta = companion.get("fileType") or "PDF"
        if pages:
            meta = f"{meta} · {pages} pages"
        download_block = f"""<aside class="dl-card">
  <p class="eyebrow">Download</p>
  <p class="why">{esc(meta)}</p>
  <h2>{esc(companion.get("title") or "Download the guide")}</h2>
  <p>A visual companion you can keep open while you test Muse Image 2 and Muse Video 2. Instant download, no email gate.</p>
  <div class="row"><a class="btn" href="../{esc(companion["file"])}" download>Download PDF</a><a class="btn o" href="../">All resources</a></div>
</aside>"""

    extra_head = (
        f'<meta property="article:published_time" content="{esc(item.get("date", ""))}">\n'
        f'<meta property="article:author" content="{esc(item.get("author") or site.get("author") or "Vraj Shah")}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
    )
    # page_shell already writes twitter:card summary; extra_head comes before fonts, keep one card tag by overriding later.
    body = f"""<main>
<article class="w article-wrap">
  <div class="article-shell">
    <div class="article">
      <a class="back" href="../">← Resources</a>
      <p class="eyebrow">A practical guide</p>
      <h1>{esc(item["title"])}</h1>
      <p class="dek">{esc(item["summary"])}</p>
      <div class="byline"><span class="pill">{esc(item.get("author") or "Vraj Shah")}</span><span class="chip">{esc(item.get("dateLabel") or item.get("date") or "")}</span><span class="chip">{esc(item["readingTime"])}</span></div>
      {download_block}
      {body_html}
    </div>
  </div>
</article>
<section class="w end">
  <div class="end-card">
    <p class="eyebrow">Let's work</p>
    <h2>Want this built for your brand?</h2>
    <p>If you want Meta creative, paid social, or a content system handled with the same care, start with a conversation.</p>
    <div class="row">
      <a class="btn" href="{esc(site["linkedin"])}" target="_blank" rel="noopener">Message me on LinkedIn</a>
      <a class="btn o" href="../">More resources</a>
    </div>
  </div>
</section>
</main>"""
    html_out = page_shell(
        title=f'{item["title"]} · Vraj Shah',
        description=item.get("metaDescription") or item["summary"],
        canonical=SITE_URL + "resources/" + slug + "/",
        og_type="article",
        css_href="../resources.css",
        js_href="../resources.js",
        home="../../",
        resources="../",
        current_resources=True,
        body=body,
        extra_head=extra_head,
    )
    # Prefer the large image card on articles without duplicating summary.
    html_out = html_out.replace(
        '<meta name="twitter:card" content="summary">\n<meta name="twitter:title"',
        '<meta name="twitter:title"',
        1,
    )
    out_dir = ROOT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html_out, encoding="utf-8")


def main() -> None:
    manifest = load_manifest()
    site = manifest["site"]
    for item in manifest["items"]:
        if item.get("type") == "article" and item.get("source"):
            markdown = article_source_text(item)
            item["readingTime"] = reading_time(markdown)
            build_article(item, site)
        elif item.get("type") != "article":
            file_path = ROOT / item.get("file", item.get("href", ""))
            if item.get("file") and not file_path.exists():
                raise SystemExit(f"Missing download: {file_path}")
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    build_hub(manifest)
    print(f"Built resources hub with {len(manifest['items'])} items.")


if __name__ == "__main__":
    main()
