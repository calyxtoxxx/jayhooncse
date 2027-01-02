import re, html, sys, urllib.parse, urllib.request, time

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

for q in sys.argv[1:]:
    url = "https://search.daum.net/search?w=news&q=" + urllib.parse.quote(q) + "&sort=accuracy"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"})
    print("\n### QUERY:", q)
    try:
        s = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    except Exception as e:
        print(" ERROR", e)
        continue
    found = []
    for m in re.finditer(r'<a[^>]+href="(https?://(?:v\.daum\.net|news\.v\.daum\.net|[^/]*\.co\.kr)[^"]*)"[^>]*>(.*?)</a>', s, re.S):
        txt = re.sub(r"<[^>]+>", " ", html.unescape(m.group(2)))
        txt = re.sub(r"\s+", " ", txt).strip()
        if len(txt) < 12 or m.group(1) in [f[0] for f in found]:
            continue
        found.append((m.group(1), txt))
    for u, t in found[:20]:
        print(t[:150], "|", u)
    time.sleep(1)
