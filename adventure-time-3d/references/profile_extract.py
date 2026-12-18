import re, sys, urllib.request, html as htmllib
sys.stdout.reconfigure(encoding='utf-8')

for name, url in [
    ('Jay', 'https://kprofiles.com/jay-enhypen-profile/'),
    ('Sunghoon', 'https://kprofiles.com/sunghoon-enhypen-profile/'),
]:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'ignore')
    html = re.sub(r'(?is)<(script|style).*?</\1>', ' ', html)
    text = re.sub(r'(?s)<[^>]+>', '\n', html)
    text = htmllib.unescape(text)
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    joined = '\n'.join(lines)
    marker = joined.find('Stage Name')
    if marker < 0:
        marker = joined.find('Birth Name')
    print('=' * 25, name, '=' * 25)
    print(joined[max(0, marker - 100):marker + 2200] if marker >= 0 else joined[-3000:])
    print()
