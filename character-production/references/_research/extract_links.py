import re, sys, html, urllib.parse

for path in sys.argv[1:]:
    s = open(path, encoding="utf-8", errors="ignore").read()
    print("FILE", path, "len", len(s), "hits jay", s.count("제이"), "sunghoon", s.count("성훈"))
    links = sorted(set(re.findall(r'https?://[^\s"\'<>]+', s)))
    domain = sys.argv[0]  # placeholder
    interesting = []
    for l in links:
        l = html.unescape(l)
        if any(k in l for k in ["vogue.co.kr/20", "wkorea.com/20", "elle.co.kr", "marieclaire", "gqkorea", "dazedkorea", "cosmopolitan", "esquire"]):
            if l not in interesting and len(l) < 240:
                interesting.append(l)
    for l in interesting[:40]:
        print(" ", l)
