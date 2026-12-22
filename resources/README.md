# Resources

Static blog and downloadables hub for [lifeofvraj.github.io/portfolio/resources/](https://lifeofvraj.github.io/portfolio/resources/).

GitHub Pages serves these files as-is from `main`. There is no extra deploy build. After you add a post or PDF, run the generator locally and commit the updated HTML.

## 3-step publishing flow

### Add a new article

1. Copy the Markdown draft to `resources/posts/your-slug.md`. Keep any `# Publishing Metadata` block at the top; the generator strips it from the article body.
2. Add an item to `resources/resources.json` with `"type": "article"`, `"categories": ["articles"]`, the slug, source path, title, summary, date, and meta description. If the post has a companion PDF, put the file in `resources/downloads/` and fill in `companion`.
3. Run `python3 resources/build.py`, then commit `resources.json`, the Markdown file, any new PDF, `resources/index.html`, and `resources/your-slug/index.html`.

### Add a new downloadable PDF

1. Copy the file into `resources/downloads/` using a clean filename, for example `brand-checklist.pdf`.
2. Add an item to `resources/resources.json` with `"type": "download"`, `"categories": ["downloads"]` and/or `["templates"]`, `"href"` and `"file"` pointing at `downloads/brand-checklist.pdf`, `"download": true`, page count, and `"cta": "Download PDF"`.
3. Run `python3 resources/build.py` and commit the PDF, `resources.json`, and the regenerated `resources/index.html`.

Downloads are instant. There is no email gate.

## Local preview

From the repository root, serve the parent folder so paths match GitHub Pages:

```bash
mkdir -p /tmp/pages
ln -sfn "$PWD" /tmp/pages/portfolio
python3 -m http.server 8080 --directory /tmp/pages
```

Open `http://127.0.0.1:8080/portfolio/resources/`.
