"""Update the README's GOODREADS-LIST block from a public Goodreads shelf page."""
import re, sys, urllib.request
from bs4 import BeautifulSoup

USER = "81429668-lauren-bourque"
SHELF = "currently-reading"
MAX = 3
URL = f"https://www.goodreads.com/review/list/{USER}?shelf={SHELF}&per_page=20"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
soup = BeautifulSoup(html, "html.parser")

books = []
for row in soup.select("tr.bookalike.review"):
    t = row.select_one("td.field.title a")
    a = row.select_one("td.field.author a")
    if not t:
        continue
    title = (t.get("title") or t.get_text(" ", strip=True)).strip()
    href = "https://www.goodreads.com" + t["href"] if t["href"].startswith("/") else t["href"]
    author = a.get_text(" ", strip=True) if a else ""
    if "," in author:  # Goodreads shows "Last, First"
        last, first = [p.strip() for p in author.split(",", 1)]
        author = f"{first} {last}"
    books.append(f"- [{title}]({href})" + (f" by {author}" if author else ""))
    if len(books) >= MAX:
        break

print(f"Found {len(books)} book(s)")
for b in books:
    print(b)
if not books:
    print("No books parsed; leaving README unchanged. Page title:", soup.title.string if soup.title else None)
    sys.exit(0)

readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- GOODREADS-LIST:START -->\n).*?(<!-- GOODREADS-LIST:END -->)",
             lambda m: m.group(1) + "\n".join(books) + "\n" + m.group(2), readme, flags=re.S)
open("README.md", "w", encoding="utf-8").write(new)
