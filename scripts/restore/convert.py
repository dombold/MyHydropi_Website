"""Convert archived myhydropi.com WordPress/Divi HTML into Astro content.

usage: python convert.py <archive_html_dir> <site_dir> <images_json_out>
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote

from bs4 import BeautifulSoup, NavigableString, Comment
from markdownify import MarkdownConverter

SRC, SITE, IMG_OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

# Listing pages are regenerated from categories, so they are not converted.
LISTING = {"index", "blog", "books", "hardware", "hardware-reviews", "projects",
           "reviews", "software", "tutorials"}
# Pages whose body is intro text followed by a list of posts in a category.
PAGE_LISTS = {"pool-monitor": "pool-monitor", "getting-started": "getting-started"}

images: dict[str, str] = {}  # original absolute URL -> local public path
cat_names: dict[str, str] = {}


def abs_url(u: str) -> str:
    u = u.strip()
    u = re.sub(r"^https?://web\.archive\.org/web/\d+[a-z_]*/", "", u)
    if u.startswith("//"):
        u = "https:" + u
    if u.startswith("/"):
        u = "https://myhydropi.com" + u
    return re.sub(r"^https?://(www\.)?myhydropi\.com(:\d+)?", "https://myhydropi.com", u)


def local_image(u: str) -> str | None:
    u = abs_url(u)
    p = urlparse(u)
    if p.netloc != "myhydropi.com" or "/wp-content/uploads/" not in p.path:
        return None
    local = "/images/uploads/" + unquote(p.path.split("/wp-content/uploads/", 1)[1])
    images[u] = local
    return local


def local_link(u: str) -> str:
    u = abs_url(u)
    p = urlparse(u)
    if p.netloc != "myhydropi.com":
        return u
    if "/wp-content/uploads/" in p.path:
        return local_image(u) or u
    path = p.path.rstrip("/")
    if path.startswith("/category/"):
        return "/category/" + path.split("/")[-1] + "/"
    if path in ("", "/blog"):
        return "/"
    if path.endswith("/amp"):
        path = path[:-4]
    frag = "#" + p.fragment if p.fragment and not p.fragment.startswith(("respond", "comment")) else ""
    return path + "/" + frag


def guess_lang(code: str) -> str:
    c = code.strip()
    if "<?php" in c or re.search(r"\$\w+\s*=", c) and ";" in c:
        return "php"
    if re.search(r"^\s*(import |from \w+ import |def |class \w+|print\()", c, re.M) or c.startswith("#!/usr/bin/python") or c.startswith("#!/usr/bin/env python"):
        return "python"
    if re.search(r"^\s*(CREATE|INSERT|SELECT|UPDATE|ALTER|GRANT|USE|DROP)\b", c, re.M | re.I) and ";" in c:
        return "sql"
    if re.search(r"<(html|div|head|body|script|table)\b", c, re.I):
        return "html"
    if re.search(r"^\s*(sudo|cd|ls|nano|wget|git|pip|apt|python3?|mysql|crontab|ifconfig|cat|chmod|ssh|scp|raspi-config|i2cdetect)\b", c, re.M):
        return "bash"
    return "text"


class MD(MarkdownConverter):
    def convert_pre(self, el, text, parent_tags=None, **kw):
        code = el.get_text()
        code = code.replace("\r\n", "\n").strip("\n")
        known = {"python", "php", "sql", "bash", "html", "xml", "javascript", "css", "shell", "ini", "apache", "nginx", "json"}
        cls = el.code.get("class", []) if el.code else []
        lang = next((c for c in cls if c in known), None) or guess_lang(code)
        lang = {"shell": "bash", "xml": "html"}.get(lang, lang)
        return f"\n\n```{lang}\n{code}\n```\n\n"


def to_md(node) -> str:
    md = MD(heading_style="ATX", bullets="-", escape_underscores=False, escape_asterisks=False).convert_soup(node)
    md = re.sub(r"YOUTUBEEMBED([\w-]+)YOUTUBEEMBED",
                lambda m: f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{m.group(1)}" title="YouTube video" loading="lazy" allowfullscreen></iframe></div>', md)
    md = re.sub(r"^#{1,6}[ \t]*$", "", md, flags=re.M)
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = re.sub(r"(\n---\s*)+$", "\n", md.strip())
    md = re.sub(r"^(\s*---\n)+", "", md)
    return md.strip() + "\n"


def clean(ec):
    for fr in ec.select("iframe"):
        m = re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]{6,})", fr.get("src", ""))
        if m:
            p = ec.new_tag("p")
            p.string = f"YOUTUBEEMBED{m.group(1)}YOUTUBEEMBED"
            fr.replace_with(p)
    for sel in ["script", "style", "noscript", "ins", "iframe", "form",
                ".et_pb_post_title", ".et_pb_comments_module", "#comment-wrap",
                ".et_pb_blog_grid_wrapper", ".et_pb_posts", ".et_pb_blog_grid", "article.et_pb_post",
                ".et_pb_social_media_follow", ".et_pb_sidebar", ".et_pb_post_nav", ".et_pb_signup",
                ".et_pb_contact_form_container", ".sharedaddy", ".monarch_icons", ".et_social_inline",
                ".et_pb_search", ".widget", ".et_pb_widget"]:
        for x in ec.select(sel):
            x.decompose()
    for x in ec.select(".et_pb_code"):
        if not x.find("pre"):
            x.decompose()
    for c in ec.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()
    # Amazon ad images, tracking pixels, gravatars.
    for img in ec.select("img"):
        src = img.get("src") or img.get("data-src") or ""
        if "amazon-adsystem" in src or "gravatar" in src or (img.get("width") in ("1", "0")):
            img.decompose()
            continue
        # prefer full-size srcset entry when present
        best = src
        if img.get("srcset"):
            cands = [c.strip().split(" ") for c in img["srcset"].split(",") if c.strip()]
            cands = [(int(c[1][:-1]) if len(c) > 1 and c[1].endswith("w") else 0, c[0]) for c in cands]
            if cands:
                best = max(cands)[1]
        loc = local_image(best) or local_image(src)
        if not loc:
            img.decompose()
            continue
        for a in list(img.attrs):
            if a not in ("alt",):
                del img[a]
        img["src"] = loc
        img["alt"] = img.get("alt", "") or ""
    for a in ec.select("a"):
        href = a.get("href")
        if not a.get_text(strip=True) and not a.find("img"):
            a.decompose()
            continue
        if href:
            a.attrs = {"href": local_link(href)}
            # unwrap links that just point at the image itself
            if a.find("img") and a["href"].startswith("/images/"):
                a.unwrap()
    return ec


def parse_comments(s):
    def walk(ul):
        out = []
        for li in ul.find_all("li", class_="comment", recursive=False):
            body = li.find("article", class_="comment-body") or li
            name = body.select_one(".fn")
            date = body.select_one(".comment_date")
            content = body.select_one(".comment-content")
            if content:
                for r in content.select(".reply-container"):
                    r.decompose()
                paras = [re.sub(r"[ \t]+", " ", p.get_text("\n")).strip() for p in content.find_all(["p", "pre", "li"])] or [content.get_text("\n").strip()]
                paras = [p for p in paras if p]
            else:
                paras = []
            item = {
                "author": name.get_text(strip=True) if name else "Anonymous",
                "date": re.sub(r"\s+", " ", date.get_text()).strip().removeprefix("on ") if date else "",
                "byAuthor": "bypostauthor" in li.get("class", []),
                "body": paras,
            }
            kids = li.find("ul", class_="children") or li.find("ol", class_="children")
            item["replies"] = walk(kids) if kids else []
            out.append(item)
        return out

    root = s.select_one("ol.commentlist") or s.select_one("ol.comment-list")
    return walk(root) if root else []


def first_para(md: str) -> str:
    for block in md.split("\n\n"):
        b = block.strip()
        if b and not b.startswith(("#", "!", "```", "-", "|", "<")):
            t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", b)
            t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t).replace("*", "").strip()
            t = re.sub(r"\s+", " ", t)
            if len(t) > 40:
                return (t[:157] + "…") if len(t) > 160 else t
    return ""


def fm(d: dict) -> str:
    lines = ["---"]
    for k, v in d.items():
        if v is None:
            continue
        lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    lines.append("---\n")
    return "\n".join(lines)


def main():
    posts_dir = SITE / "src/content/posts"
    pages_dir = SITE / "src/content/pages"
    com_dir = SITE / "src/content/comments"
    for d in (posts_dir, pages_dir, com_dir):
        d.mkdir(parents=True, exist_ok=True)

    # category slug -> display name, from every rel=category link seen
    for f in SRC.glob("*.html"):
        s = BeautifulSoup(f.read_text(errors="ignore"), "lxml")
        for a in s.select('a[rel~="category"]'):
            slug = a["href"].rstrip("/").split("/")[-1]
            cat_names[slug] = a.get_text(strip=True)

    report = []
    for f in sorted(SRC.glob("*.html")):
        slug = f.stem
        if slug in LISTING:
            continue
        raw = f.read_text(errors="ignore")
        s = BeautifulSoup(raw, "lxml")
        is_post = "single-post" in (s.body.get("class") or [])
        h1 = s.select_one("h1.entry-title") or s.find("h1")
        title = h1.get_text(strip=True) if h1 else slug
        m = re.search(r'"datePublished":"([^"]+)"', raw)
        date = m.group(1)[:10] if m else None
        m2 = re.search(r'"dateModified":"([^"]+)"', raw)
        updated = m2.group(1)[:10] if m2 else None
        art = s.select_one("article.post, article.page, article[id^=post-]")
        cats = [c[len("category-"):] for c in (art.get("class") if art else []) if c.startswith("category-")]
        feat = s.select_one(".et_pb_title_featured_container img") or s.select_one(".et_post_meta_wrapper img")
        hero = None
        if feat:
            fsrc = feat.get("src")
            if feat.get("srcset"):
                cands = [c.strip().split(" ") for c in feat["srcset"].split(",") if c.strip()]
                fsrc = max((int(c[1][:-1]) if len(c) > 1 and c[1].endswith("w") else 0, c[0]) for c in cands)[1]
            hero = local_image(fsrc)
        hero_alt = (feat.get("alt") or title) if feat else None
        comments = parse_comments(s)
        ec = s.select_one(".entry-content")
        body = to_md(clean(ec))
        # drop a leading duplicate of the title
        body = re.sub(r"^#+\s*" + re.escape(title) + r"\s*\n", "", body).lstrip()
        meta = {
            "title": title,
            "description": first_para(body),
            "date": date,
            "updated": updated if updated and updated != date else None,
            "categories": cats if is_post else None,
            "hero": hero,
            "heroAlt": hero_alt if hero else None,
            "listCategory": PAGE_LISTS.get(slug),
            "archivedFrom": None,
        }
        out = (posts_dir if is_post else pages_dir) / f"{slug}.md"
        out.write_text(fm(meta) + "\n" + body)
        if comments:
            (com_dir / f"{slug}.json").write_text(json.dumps({"comments": comments}, indent=1, ensure_ascii=False))

        def count(cs):
            return sum(1 + count(c["replies"]) for c in cs)
        report.append((slug, "post" if is_post else "page", date, cats, len(body.split()), body.count("```") // 2, body.count("!["), count(comments)))

    (SITE / "src/data").mkdir(parents=True, exist_ok=True)
    (SITE / "src/data/categories.json").write_text(json.dumps(cat_names, indent=1, ensure_ascii=False))
    IMG_OUT.write_text(json.dumps(images, indent=1))
    for r in report:
        print(*r, sep=" | ")
    print("images:", len(images), "categories:", cat_names)


main()
