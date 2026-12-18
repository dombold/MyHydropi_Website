"""Replace Markdown images whose file is missing from public/ with a short note.

Some images were never saved by the Internet Archive. Run from the project root
after convert.py (or after recovering more images, to check what is still missing):

    python3 scripts/restore/mark_missing_images.py
"""
import glob
import html
import os
import re

IMG = re.compile(r'!\[([^\]]*)\]\((/images/[^)\s]+)(?:\s+"[^"]*")?\)')
# An image wrapped in a link to itself (WordPress "link to media file").
LINKED = re.compile(r'\[(!\[[^\]]*\]\((/images/[^)\s]+)(?:\s+"[^"]*")?\))\]\((/images/[^)\s]+)\)')


def note(alt):
    alt = alt.strip()
    text = f"Image not preserved: {html.escape(alt)}" if alt else "Image not preserved"
    return f'<span class="img-missing">{text}</span>'


def missing(path):
    return not os.path.exists("public" + path)


total = 0
for f in sorted(glob.glob("src/content/**/*.md", recursive=True)):
    src = open(f, encoding="utf-8").read()
    out = LINKED.sub(lambda m: m.group(1) if missing(m.group(2)) else m.group(0), src)
    out = IMG.sub(lambda m: note(m.group(1)) if missing(m.group(2)) else m.group(0), out)
    n = out.count('class="img-missing"') - src.count('class="img-missing"')
    if out != src:
        open(f, "w", encoding="utf-8").write(out)
        print(f"{f}: {n}")
        total += n
print("marked", total)
