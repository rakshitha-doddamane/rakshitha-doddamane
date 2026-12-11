import html
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

FEED = os.environ.get("FEED", "https://medium.com/feed/@rkraksha")
README = os.environ.get("README", "README.md")
COUNT = 3
START = "<!-- BLOG-POST-LIST:START -->"
END = "<!-- BLOG-POST-LIST:END -->"

req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
ns = {"content": "http://purl.org/rss/1.0/modules/content/"}

cells = []
for item in root.findall("./channel/item")[:COUNT]:
    title = html.escape(item.findtext("title") or "Untitled")
    link = (item.findtext("link") or "").split("?")[0]
    body = item.findtext("content:encoded", namespaces=ns) or ""
    imgs = [s for s in re.findall(r'<img[^>]+src="([^"]+)"', body) if "/_/stat" not in s]
    img = f'<img src="{imgs[0]}" width="100%" alt="{title}"/><br/>' if imgs else ""
    cells.append(
        f'<td width="{100 // COUNT}%" align="center" valign="top">'
        f'<a href="{link}">{img}<b>{title}</b></a></td>'
    )

block = "<table>\n<tr>\n" + "\n".join(cells) + "\n</tr>\n</table>"

text = open(README, encoding="utf-8").read()
pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
new = pattern.sub(lambda m: f"{START}\n{block}\n{END}", text)
open(README, "w", encoding="utf-8").write(new)
print(f"Updated {len(cells)} posts")
