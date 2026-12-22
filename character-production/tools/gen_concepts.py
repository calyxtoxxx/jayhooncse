"""Generate substitute 2D concept images through the verified no-key Pollinations/Sana route.

Google Flow was unavailable (sign-in gated). These are clearly labelled substitute
concept art, not Google Flow outputs and not proof of likeness.
"""
from pathlib import Path
import sys, time, json, urllib.parse, urllib.request, hashlib

OUT = Path(__file__).resolve().parent.parent / "concepts" / "pollinations"
OUT.mkdir(parents=True, exist_ok=True)
jobs = [
    ("jay_marshall_fullbody_v1", 768, 1152, "Full body 3D render of a handsome stylized young Korean man with sharp jawline, warm beige skin, dark brown eyes, black medium-length curtain-parted layered hair, as Marshall Lee the vampire king musician. He wears a tailored crimson red and charcoal tartan plaid button-up shirt with rolled sleeves, faded indigo blue jeans with rolled cuffs, red and cream sneakers, small silver earrings. A dark red and black axe-shaped electric bass guitar hangs across his torso on a leather strap. Confident relaxed stance, full figure head to toe, clean dark burgundy gradient studio background, cinematic rim light, soft shadows, high detail collectible figure, Adventure Time high fashion reinterpretation, original character concept art, no text"),
    ("sunghoon_gumball_fullbody_v1", 768, 1152, "Full body 3D render of an elegant handsome stylized young Korean man with porcelain fair skin, long oval V-line face, cool dark eyes, soft lips, dark structured swept-up quiff with off-center part, as Prince Gumball the candy prince. He wears a regal hot pink and raspberry royal tunic with purple brocade yoke, light pink puffed shoulders with magenta slits, fitted dark pink trousers with violet seams, polished indigo violet boots, ornate gold crown with blue jewels tilted on his head, holding an intricate golden scepter topped with a sapphire star. Regal confident stance, full figure head to toe, clean dark violet, rose gradient studio background, cinematic rim light, high detail collectible figure, Adventure Time high fashion reinterpretation, original character concept art, no text"),
    ("jay_marshall_closeup_v1", 896, 896, "Cinematic beauty portrait 3D render of a handsome stylized young Korean man, ENHYPEN Jay inspired, warm beige skin, defined cheekbones, soft oval jaw, dark expressive eyes, straight brows, refined nose, black curtain-parted layered hair falling around ears, subtle fang smile, silver ear piercing, crimson and charcoal tartan shirt collar, dark burgundy studio lighting, rim light, photoreal stylized collectible figurine, symmetrical frontal face, high detail, no text"),
    ("sunghoon_gumball_closeup_v1", 896, 896, "Cinematic beauty portrait 3D render of an elegant handsome stylized young Korean man, ENHYPEN Sunghoon inspired, fair porcelain skin, long sharp V-line face, cool dark almond eyes, soft full lips, tiny beauty mark on cheek, dark voluminous swept-back quiff hair with off center part, tilted ornate gold crown with sapphire gems, hot pink high collar with purple brocade and gold embroidery, sapphire brooch, dark violet and rose studio lighting, rim light, photoreal stylized collectible figurine, symmetrical frontal face, high detail, no text"),
]

meta = []
for i, (name, w, h, prompt) in enumerate(jobs):
    q = urllib.parse.urlencode({"width": w, "height": h, "seed": 4100 + i * 17, "nologo": "true", "model": "flux"})
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?" + q
    dest = OUT / (name + ".jpg")
    rec = {"name": name, "width": w, "height": h, "prompt": prompt, "request_url": url, "provider": "Pollinations anonymous / Sana (despite model=flux)", "substitute_for": "Google Flow unavailable"}
    if dest.exists() and dest.stat().st_size > 10000:
        print("exists", name, flush=True)
        rec["status"] = "cached"
    else:
        for attempt in range(5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=150) as r:
                    data = r.read()
                    ct = r.headers.get("Content-Type", "")
                if data[:2] == b"\xff\xd8" or data[:4] == b"\x89PNG":
                    dest.write_bytes(data)
                    rec.update(status="ok", bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type=ct)
                    print("saved", dest.name, len(data), flush=True)
                    break
                else:
                    rec["last_error"] = data[:300].decode("utf-8", "replace")
            except Exception as e:  # noqa: BLE001
                rec["last_error"] = str(e)
            print("rate/err", name, attempt, rec["last_error"][:120], flush=True)
            time.sleep(46)
        else:
            rec["status"] = "failed"
    meta.append(rec)
    (OUT / "generation-manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    if i < len(jobs) - 1:
        time.sleep(48)
print("done", flush=True)
