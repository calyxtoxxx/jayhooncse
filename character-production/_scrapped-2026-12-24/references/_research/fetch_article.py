import re, html, sys, urllib.request, urllib.error, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

for url in sys.argv[1:]:
    print("\n### ARTICLE:", url)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"})
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        final = resp.geturl()
        s = resp.read().decode("utf-8", "ignore")
    except Exception as e:
        print(" ERROR", e)
        continue
    print("FINAL:", final)
    for pat, label in [
        (r'<title[^>]*>(.*?)</title>', "TITLE"),
        (r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)', "OG_TITLE"),
        (r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', "OG_IMAGE"),
        (r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)', "DESC"),
        (r'<meta[^>]+property=["\']article:published_time["\'][^>]+content=["\']([^"\']+)', "PUBLISHED"),
        (r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', "CANONICAL"),
    ]:
        m = re.search(pat, s, re.S | re.I)
        if m:
            print(label + ":", html.unescape(m.group(1))[:500])
    # image urls
    imgs = []
    for m in re.finditer(r'<img[^>]+>', s, re.S):
        tag = m.group(0)
        for attr in ["src", "data-src", "data-original", "data-lazy-src"]:
            mm = re.search(attr + r'=["\']([^"\']+)', tag)
            if mm and "http" in mm.group(1) and mm.group(1) not in imgs:
                imgs.append(html.unescape(mm.group(1)))
    for i, u in enumerate(imgs[:30]):
        print("IMG", i, u[:350])
    # publisher / original links
    links = re.findall(r'href=["\'](https?://[^"\']+)["\']', s)
    uniq = []
    for l in links:
        l = html.unescape(l)
        if l not in uniq and not any(x in l for x in ["daum.net", "daumcorp", "kakao", "kakaoent"]):
            uniq.append(l)
    for l in uniq[:20]:
        print("LINK", l[:250])
