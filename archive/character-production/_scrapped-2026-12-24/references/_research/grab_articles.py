"""Download article inline images to a staging folder, named by article id and index."""
import re, html, sys, urllib.request, os, json, hashlib
from PIL import Image

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
for url in sys.argv[2:]:
    article_id = url.rstrip("/").split("/")[-1]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
    try:
        s = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    except Exception as e:
        print("ARTICLE_ERROR", url, e)
        continue
    imgs = []
    for m in re.finditer(r'<img[^>]+>', s, re.S):
        tag = m.group(0)
        for attr in ["src", "data-src", "data-original", "data-lazy-src"]:
            mm = re.search(attr + r'=["\']([^"\']+)', tag)
            if mm:
                u = html.unescape(mm.group(1))
                if u.startswith("https://t1.daumcdn.net/news/") and u not in imgs:
                    imgs.append(u)
    title = re.search(r'<title[^>]*>(.*?)</title>', s, re.S)
    title = html.unescape(title.group(1)).strip() if title else ""
    print("ARTICLE", article_id, len(imgs), title[:110])
    for i, u in enumerate(imgs):
        ext = os.path.splitext(u.split("?")[0])[1].lower() or ".jpg"
        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            ext = ".jpg"
        dest = os.path.join(outdir, f"{article_id}_{i:02d}{ext}")
        if not os.path.exists(dest):
            try:
                rq = urllib.request.Request(u, headers={"User-Agent": UA, "Referer": url})
                data = urllib.request.urlopen(rq, timeout=40).read()
                open(dest, "wb").write(data)
            except Exception as e:
                print("  DL_ERROR", i, u, e)
                continue
        try:
            im = Image.open(dest)
            im.verify()
            im = Image.open(dest)
            print("  ", os.path.basename(dest), im.size, im.format, os.path.getsize(dest), u)
        except Exception as e:
            print("  BAD_IMAGE", dest, e)
