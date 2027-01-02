import re, html, sys
for path in sys.argv[1:]:
    s = open(path, encoding="utf-8", errors="ignore").read()
    print("---", path)
    for m in re.finditer(r'<img[^>]+>', s):
        t = m.group(0)
        if "t1.daumcdn.net/news" not in t:
            continue
        a = re.search(r'alt="([^"]*)"', t)
        u = re.search(r'data-org-src="([^"]*)"', t)
        print((u.group(1).split("/")[-1] if u else "?"), "|", html.unescape(a.group(1))[:200] if a else "")
