#!/usr/bin/env python3
"""Publish scheduled posts due in Asia/Dubai and rebuild blog index and sitemap."""
import json, os, shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
BASE = "https://eliterentalsdubai.github.io"
today = os.environ.get("PUBLISH_DATE") or datetime.now(ZoneInfo("Asia/Dubai")).date().isoformat()
posts = json.loads((ROOT / "scheduled" / "posts.json").read_text())
due = [p for p in posts if p["date"] <= today]
future = [p for p in posts if p["date"] > today]
(ROOT / "blog").mkdir(exist_ok=True)
(ROOT / "images").mkdir(exist_ok=True)
for p in due:
    shutil.copyfile(ROOT / "scheduled" / f'{p["slug"]}.html', ROOT / "blog" / f'{p["slug"]}.html')
    shutil.copyfile(ROOT / "scheduled" / "images" / p["image"], ROOT / "images" / p["image"])
for p in future:
    for path in [ROOT / "blog" / f'{p["slug"]}.html', ROOT / "images" / p["image"]]:
        if path.exists():
            path.unlink()

existing = [
    ("choosing-a-yacht-in-dubai-marina.html", "Choosing a Yacht in Dubai Marina", "Start with guest count, occasion and preferred cruising time before comparing yacht styles."),
    ("sunset-cruise-planning-guide.html", "Sunset Cruise Planning Guide", "Golden light, gentle breezes and skyline views make timing the heart of a sunset cruise."),
    ("birthday-celebrations-on-the-water.html", "Birthday Celebrations on the Water", "A private deck gives birthday guests room to gather, dine, dance and enjoy the Marina views."),
    ("corporate-events-with-a-marina-view.html", "Corporate Events with a Marina View", "A yacht setting can turn a client reception or team reward into a memorable shared experience."),
    ("family-yacht-trips-made-simple.html", "Family Yacht Trips Made Simple", "Families often value shade, comfortable seating and a route that keeps everyone engaged."),
]
cards = "".join(
    f'<article class="card"><img src="images/{p["image"]}" alt="{p["title"]}" style="width:100%;border-radius:10px"><h3>{p["title"]}</h3><p>{p["description"]}</p><a href="blog/{p["slug"]}.html">Read the guide</a></article>'
    for p in reversed(due)
)
cards += "".join(
    f'<article class="card"><h3>{t}</h3><p>{d}</p><a href="{u}">Read the guide</a></article>'
    for u, t, d in existing
)
blog = (ROOT / "blog.html").read_text()
start = blog.index('<div class="grid">') + len('<div class="grid">')
end = blog.index("</div></main>")
blog = blog[:start] + cards + blog[end:]
(ROOT / "blog.html").write_text(blog)

urls = ["/", "/about.html", "/contact.html", "/faq.html", "/blog.html"]
urls += [f"/{u}" for u, _, _ in existing]
urls += [f'/blog/{p["slug"]}.html' for p in due]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in urls)
sitemap += "</urlset>\n"
(ROOT / "sitemap.xml").write_text(sitemap)
print(f"Publish date {today}: {len(due)} scheduled posts live, {len(future)} waiting, {len(urls)} sitemap URLs")
