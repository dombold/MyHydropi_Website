# My HydroPi — restored static site

A static rebuild of **myhydropi.com**, the Raspberry Pi pool monitor blog that ran on WordPress from 2016 to 2021. The content was recovered from the Internet Archive and converted to Markdown. The site is built with [Astro](https://astro.build) into plain HTML, so the server needs no database, PHP or Node.

## Layout

| Path | What it holds |
| --- | --- |
| `src/content/posts/*.md` | Blog posts (29). Frontmatter: title, date, categories, hero image |
| `src/content/pages/*.md` | Standalone pages: about, overview, parts list, resources, etc. `listCategory` appends a list of posts |
| `src/content/comments/*.json` | Read-only comments recovered from the original site, keyed by post slug |
| `src/data/categories.json` | Category slug → display name |
| `public/images/uploads/` | Images, kept at their original WordPress paths |
| `scripts/restore/` | The one-off scripts used to pull the archive and convert it |

URLs match the original site (`/connecting-a-ph-sensor-to-a-raspberry-pi/`, `/category/sensors/`), so old links and search results still resolve.

## Working on it

Needs Node 22.23.4 or newer (`nvm use` reads `.nvmrc`).

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # outputs dist/
```

To edit an article, change its Markdown file. To add one, drop a new `.md` into `src/content/posts/` with the same frontmatter.

## Deploying

`dist/` is a folder of static files. Serve it with nginx (or any web server) using `try_files $uri $uri/ =404;` and `error_page 404 /404.html;`. Set `SITE_URL` at build time so canonical URLs point at the real domain:

```bash
SITE_URL=https://example.com npm run build
```

## Restore notes

- Captures came from 2019–2021. Later captures of the domain belong to whoever holds it now and were not used.
- 14 pages were cut off at 1 MB in their newest captures, so earlier complete captures were used for those.
- Amazon product widgets and Google ads were removed. Inline Amazon affiliate links (tag `dombold-20`) were kept, as the affiliate disclosure page says.
- After conversion, a few pages were edited by hand: `contact.md` (no form any more), `privacy-policy.md` (rewritten for a site with no ads, cookies or analytics), and ad-tracker redirect links replaced with direct `amzn.to` links. Re-running `scripts/restore/convert.py` would overwrite those edits.
- 87 of the 228 images used on the old site were recovered from the archive. For the rest, the Internet Archive saved nothing, or saved an HTML page in place of the image. `scripts/restore/mark_missing_images.py` replaces each image whose file isn't in `public/` with an "Image not preserved" note (153 places). If you find originals, drop them into `public/images/uploads/` at the same path, then put the image Markdown back in place of the note.
