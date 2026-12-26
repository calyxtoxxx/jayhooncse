import re, html, sys

path = sys.argv[1]
s = open(path, encoding="utf-8", errors="ignore").read()
print("len", len(s))
seen = set()
for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', s, re.S):
    href = html.unescape(m.group(1))
    txt = re.sub(r"<[^>]+>", " ", html.unescape(m.group(2)))
    txt = re.sub(r"\s+", " ", txt).strip()
    if not txt or len(txt) < 8:
        continue
    if href in seen:
        continue
    seen.add(href)
    print(href[:240], "|", txt[:180])
