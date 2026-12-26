"""Copy curated originals, verify them, write manifests and Pillow reference boards."""
import os, sys, json, hashlib, shutil, datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE = os.path.join(ROOT, "_research", "staging")
BOARDS = os.path.join(ROOT, "boards")
os.makedirs(BOARDS, exist_ok=True)
COMPILED = "2026-12-22"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def img_info(path):
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        return im.width, im.height, im.format, im.mode

JAY = {
    "id": "jay",
    "display_name": "Jay — Park Jong-seong",
    "legal_name": "Park Jong-seong",
    "korean_name": "박종성",
    "stage_name": "Jay",
    "group": "ENHYPEN",
    "agency": "BELIFT LAB (HYBE)",
    "crossover_role": "Marshall Lee",
    "disambiguation": "ENHYPEN's Jay (Park Jong-seong, 박종성), born 20 April 2002. Not to be confused with any other Korean celebrity sharing a stage or legal name.",
    "accent": "#E5484D",
    "board_subtitle": "PARK JONG-SEONG · 박종성 · ENHYPEN",
    "board_tag": "MARSHALL LEE CROSSOVER / IDENTITY BOARD 01",
    "board": "jay_reference_board.jpg",
    "board_thumbs": ["jay_01_vogue_2026_beige_cover.jpg","jay_07_elle_2025_cover.jpg","jay_02_vogue_2026_car_cover.jpg","jay_03_vogue_2026_grass_cover.jpg","jay_05_vogue_2026_bw_bar_profile.jpg"],
    "items": [
        dict(file="jay_01_vogue_2026_beige_cover.jpg", src="jay/20260609133604611_00.jpg",
             title="Vogue Korea digital cover — beige wall, pale-blue shirt",
             final_url="https://t1.daumcdn.net/news/202606/09/startoday/20260609133607221arog.jpg",
             source_page="https://v.daum.net/v/20260609133604611", publisher="Star Today (스타투데이), via Daum News",
             published_date="2026-06-09", era="Vogue Korea digital cover story, June 2026 (as republished by Star Today)",
             board_label="VOGUE KOREA · BEIGE COVER", board_meta="2026 · digital cover · half-body",
             role="Primary face, grooming and relaxed cover pose; warm neutral palette",
             why_chosen="Clean frontal-to-three-quarter face under soft daylight; short swept-back dark hair, pronounced brows and jawline read clearly. Light-blue striped shirt and denim shorts give a softer, editorial counterpoint to the dark Marshall Lee palette."),
        dict(file="jay_02_vogue_2026_car_cover.jpg", src="jay/20260609133604611_02.jpg",
             title="Vogue Korea digital cover — white tank, seated in a car",
             final_url="https://t1.daumcdn.net/news/202606/09/startoday/20260609133609908qmof.jpg",
             source_page="https://v.daum.net/v/20260609133604611", publisher="Star Today (스타투데이), via Daum News",
             published_date="2026-06-09", era="Vogue Korea digital cover story, June 2026 (as republished by Star Today)",
             board_label="VOGUE KOREA · CAR COVER", board_meta="2026 · digital cover · seated",
             role="Relaxed three-quarter pose; arms/shoulders and on-camera ease",
             why_chosen="Direct, slightly lowered gaze, swept hair and visible upper arms/shoulders give the clearest read on Jay's athletic upper-body build and confident, unforced expression. Strong alternative to a formal suit silhouette."),
        dict(file="jay_03_vogue_2026_grass_cover.jpg", src="jay/20260609133604611_01.jpg",
             title="Vogue Korea digital cover — lying in grass, athletic muse",
             final_url="https://t1.daumcdn.net/news/202606/09/startoday/20260609133608562pgli.jpg",
             source_page="https://v.daum.net/v/20260609133604611", publisher="Star Today (스타투데이), via Daum News",
             published_date="2026-06-09", era="Vogue Korea digital cover story, June 2026 (as republished by Star Today)",
             board_label="VOGUE KOREA · GRASS COVER", board_meta="2026 · digital cover · profile/3/4",
             role="Profile-to-three-quarter angle, cheekbone and nose profile; long-hair styling",
             why_chosen="A rare close profile-ish angle in this set: makes the straight nose bridge, cheekbone and sharp jaw easier to study while hair falls loosely over the forehead. Green setting is useful for a night-creature crossover colour contrast."),
        dict(file="jay_04_vogue_2026_bw_umbrella.jpg", src="jay/20260609152527475_02.jpg",
             title="Vogue Korea 'Spotting Life' — black-and-white umbrella, full body",
             final_url="https://t1.daumcdn.net/news/202606/09/SPORTSSEOUL/20260609152528639aqeu.jpg",
             source_page="https://v.daum.net/v/20260609152527475", publisher="Sports Seoul (스포츠서울), via Daum News",
             published_date="2026-06-09", era="Vogue Korea 'Spotting Life' digital editorial, June 2026 (as republished by Sports Seoul)",
             board_label="VOGUE · B&W UMBRELLA", board_meta="2026 · full-body · monochrome",
             role="Full-body proportion, stance and silhouette under a rain umbrella",
             why_chosen="The only distant full-body option here, showing height-to-shoulder proportion, long-leg line and how a long dark outer layer falls on his frame. Useful for translating Jay's build into a floor-length or oversized Marshall Lee silhouette."),
        dict(file="jay_05_vogue_2026_bw_bar_profile.jpg", src="jay/20260609152527475_03.jpg",
             title="Vogue Korea 'Spotting Life' — black-and-white bar, hand at lips",
             final_url="https://t1.daumcdn.net/news/202606/09/SPORTSSEOUL/20260609152528878pruh.jpg",
             source_page="https://v.daum.net/v/20260609152527475", publisher="Sports Seoul (스포츠서울), via Daum News",
             published_date="2026-06-09", era="Vogue Korea 'Spotting Life' digital editorial, June 2026 (as republished by Sports Seoul)",
             board_label="VOGUE · B&W BAR PROFILE", board_meta="2026 · profile · expression study",
             role="Quiet, brooding profile/three-quarter expression and hand gesture",
             why_chosen="Shows the more introspective, deadpan side of Jay's face with a clear side profile, relaxed brow and hand-to-lip pose. This brooding register is a natural bridge to Marshall Lee's 'too cool' stage persona without copying a costume."),
        dict(file="jay_06_vogue_2026_multiview.jpg", src="jay/20260609152527475_04.jpg",
             title="Vogue Korea 'Spotting Life' — four-panel close-up beauty study",
             final_url="https://t1.daumcdn.net/news/202606/09/SPORTSSEOUL/20260609152529231ytdz.jpg",
             source_page="https://v.daum.net/v/20260609152527475", publisher="Sports Seoul (스포츠서울), via Daum News",
             published_date="2026-06-09", era="Vogue Korea 'Spotting Life' digital editorial, June 2026 (as republished by Sports Seoul)",
             board_label="VOGUE · FOUR-VIEW BEAUTY", board_meta="2026 · four close-ups · cap styling",
             role="Multiple close angles: frontal, three-quarter, leaning, cap profile",
             why_chosen="The densest facial-reference tile: four close views in one file, showing brows, eye shape, nose tip, lip line and jaw from different angles, plus a baseball-cap street styling variant."),
        dict(file="jay_07_elle_2025_cover.jpg", src="jay/20250314090004778_07.jpg",
             title="Elle Korea April 2025 cover — 'jay' white tank, slicked-back hair",
             final_url="https://t1.daumcdn.net/news/202503/14/elle/20250314090017211beof.jpg",
             source_page="https://v.daum.net/v/20250314090004778", publisher="Elle Korea, via Daum News",
             published_date="2025-03-14", era="Elle Korea, April 2025 issue cover; cover line reads 'jay'",
             board_label="ELLE KOREA · APR 2025 COVER", board_meta="2025 · cover · close-up, direct gaze",
             role="Primary high-resolution frontal close-up; brushed-up hair, strong brows and shoulders",
             why_chosen="One of the two highest-resolution facial references and the cleanest straight-on read of Jay's identifying features: thick straight brows, narrow sharp eyes, long straight nose, full lips and angular jaw. Slicked-back hair exposes the full forehead and hairline."),
        dict(file="jay_08_elle_2025_seated.jpg", src="jay/20250328090711185_06.jpg",
             title="Elle Korea April 2025 digital story — Jay seated, black sleeveless styling",
             final_url="https://t1.daumcdn.net/news/202503/28/elle/20250328090724351xzrh.jpg",
             source_page="https://v.daum.net/v/20250328090711185", publisher="Elle Korea, via Daum News",
             published_date="2025-03-28", era="Elle Korea, April 2025 digital cover story/interview; image caption describes the jewellery and clothing worn by Jay",
             board_label="ELLE KOREA · SEATED EDITORIAL", board_meta="2025 · three-quarter · high resolution",
             role="High-resolution three-quarter seated pose; dark styling, jewellery and hands",
             why_chosen="Confirms Jay's identity from a second high-resolution angle and shows how he carries an all-dark, bare-armed look. The article's own image caption identifies the jewellery and outfit as Jay's, making it a reliable cross-check against the cover."),
        dict(file="jay_09_wkorea_2025_white_shirt.jpg", src="jay/20250213134822525_01.jpg",
             title="W Korea, February 2025 — Jay solo portrait in white shirt and gold jewellery",
             final_url="https://t1.daumcdn.net/news/202502/13/newsen/20250213134823250uduv.jpg",
             source_page="https://v.daum.net/v/20250213134822525", publisher="Newsen (뉴스엔), via Daum News; photos credited to W Korea",
             published_date="2025-02-13", era="W Korea feature with Heeseung and Jay, February 2025; the article's image caption reads '사진=제이, 더블유코리아 제공' (photo = Jay, courtesy of W Korea)",
             board_label="W KOREA · GOLD & WHITE", board_meta="2025 · paired feature · warm 3/4",
             role="Warm-toned three-quarter portrait; fringe, gold jewellery, soft luxury styling",
             why_chosen="A softer, more romantic register than the Elle and Vogue covers: longer fringe over the forehead, warm skin tone, gold necklaces and bracelets. The photo credit explicitly names Jay, so it is safe for identity matching despite coming from a two-person feature."),
        dict(file="jay_10_airport_2025_green_polo.jpg", src="jay/20250711135102664_01.jpg",
             title="Airport press portrait — green Ralph Lauren polo, smiling and waving",
             final_url="https://t1.daumcdn.net/news/202507/11/startoday/20250711135105003xxgu.jpg",
             source_page="https://v.daum.net/v/20250711135102664", publisher="Star Today (스타투데이), via Daum News",
             published_date="2025-07-11", era="Airport departure press photos, Incheon, July 2025",
             board_label="AIRPORT PRESS · GREEN POLO", board_meta="2025 · press · natural smile / wave",
             role="Natural daylight, approachable smile, casual preppy styling and waving hand",
             why_chosen="Balances the moody editorials with Jay's warmer public persona: a real unposed smile, soft fringe and preppy green polo. Useful when the crossover needs charm or a spark of humour rather than a sustained scowl."),
    ],
    "supplemental": dict(file="official_belift_profile.jpg", src="jay/belift-profile.jpg",
             title="BELIFT LAB official ENHYPEN artist profile — Jay roster portrait",
             final_url="https://d1pod9gflbwpzj.cloudfront.net/main/b2dba916-ab6a-4e46-a473-79df2c7b3459.jpg",
             source_page="https://beliftlab.com/artist/profile/ENHYPEN?lang=en", publisher="BELIFT LAB (HYBE)", published_date="undated on page; retrieved 2026-12-22",
             era="Official artist profile roster image, current at retrieval",
             why_chosen="Agency-controlled identification: the roster labels this portrait 'JAY' and lists his birth date as 2002.04.20. Included only as provenance/ID verification because the file is too small (230 × 440) for production reference."),
}

SUNGHOON = {
    "id": "sunghoon",
    "display_name": "Sunghoon — Park Sung-hoon",
    "legal_name": "Park Sung-hoon",
    "korean_name": "박성훈",
    "stage_name": "Sunghoon",
    "group": "ENHYPEN",
    "agency": "BELIFT LAB (HYBE)",
    "crossover_role": "Prince Gumball",
    "disambiguation": "ENHYPEN's Sunghoon (Park Sung-hoon, 박성훈), born 8 December 2002. Not the Korean actor Park Sung-hoon (박성훈) or any other namesake; every image in this folder was selected from ENHYPEN coverage and checked against a caption, cover name or agency roster.",
    "accent": "#FF6FA5",
    "board_subtitle": "PARK SUNG-HOON · 박성훈 · ENHYPEN",
    "board_tag": "PRINCE GUMBALL CROSSOVER / IDENTITY BOARD 02",
    "board": "sunghoon_reference_board.jpg",
    "board_thumbs": ["sunghoon_01_elle_2025_cover.jpg","sunghoon_05_hince_2024_blue_closeup.jpg","sunghoon_04_esquire_2025_trench.jpg","sunghoon_08_loreal_2024_red_closeup.jpg","sunghoon_09_loreal_2025_gold_silk.jpg"],
    "items": [
        dict(file="sunghoon_01_elle_2025_cover.jpg", src="sunghoon/20250314090004778_06.jpg",
             title="Elle Korea April 2025 cover — Sunghoon at keyboard, pink 'SUNGHOON' cover type",
             final_url="https://t1.daumcdn.net/news/202503/14/elle/20250314090015836ynea.jpg",
             source_page="https://v.daum.net/v/20250314090004778", publisher="Elle Korea, via Daum News",
             published_date="2025-03-14", era="Elle Korea, April 2025 issue cover; name 'SUNGHOON' printed on the cover",
             board_label="ELLE KOREA · APR 2025 COVER", board_meta="2025 · cover · dramatic light, close-up",
             role="Primary high-resolution close-up; sculpted light, wet-look fringe and sharp jaw",
             why_chosen="Highest-resolution Sunghoon face in the set and a named cover. The hard side-light carves the cheekbone, straight nose and softly tapered jaw, while the wet-look fringe shows how editorial styling frames his eyes. Ideal hero reference for a princely but slightly dangerous Gumball."),
        dict(file="sunghoon_02_elle_2025_keyboard.jpg", src="sunghoon/20250328090711185_02.jpg",
             title="Elle Korea April 2025 digital story — Sunghoon in black leather jacket at keyboard",
             final_url="https://t1.daumcdn.net/news/202503/28/elle/20250328090718285qnpd.jpg",
             source_page="https://v.daum.net/v/20250328090711185", publisher="Elle Korea, via Daum News",
             published_date="2025-03-28", era="Elle Korea, April 2025 digital cover story/interview; the article's image caption identifies Sunghoon's Fellin Studio0 jacket and Recto top",
             board_label="ELLE KOREA · LEATHER & KEYBOARD", board_meta="2025 · three-quarter body · high resolution",
             role="High-resolution three-quarter body, standing; tall lean proportion, black leather styling",
             why_chosen="Shows Sunghoon's full upper-body proportion and posture rather than just the face: long neck, sloping shoulders, narrow torso and long limbs. The leather jacket adds the edgier register that suits a crossover prince with a bit of steel."),
        dict(file="sunghoon_03_dazed_2024_orange.jpg", src="sunghoon/20240820142015950_02.jpg",
             title="Dazed Korea 'Happy September' — Sunghoon solo in black sleeveless top, orange fruit",
             final_url="https://t1.daumcdn.net/news/202408/20/moneyweek/20240820142019896vcrl.jpg",
             source_page="https://v.daum.net/v/20240820142015950", publisher="MoneyWeek (머니위크), via Daum News; photos from Dazed Korea",
             published_date="2024-08-20", era="Dazed Korea, September 2024 ('Fashion Together / Happy September'); image printed 'SUNG HOON'",
             board_label="DAZED KOREA · ORANGE STUDY", board_meta="2024 · solo cover · warm 3/4, bare arms",
             role="Sculptural three-quarter pose and orange prop; bare shoulders and arms, sleek dark hair",
             why_chosen="A named solo image with a very distinctive prop and soft peach light. Reveals Sunghoon's lean shoulder and arm structure and a cooler, high-fashion stare; orange is a direct colour bridge to Prince Gumball's warm candy palette."),
        dict(file="sunghoon_04_esquire_2025_trench.jpg", src="sunghoon/20250521102405038_01.jpg",
             title="Esquire Korea June 2025 cover — Sunghoon in ochre trench coat and striped tie",
             final_url="https://t1.daumcdn.net/news/202505/21/mksports/20250521102408414cyol.jpg",
             source_page="https://v.daum.net/v/20250521102405038", publisher="MK Sports, via Daum News; photos from Esquire Korea",
             published_date="2025-05-21", era="Esquire Korea, June 2025 cover (printed 'ESQUIRE KOREA N° 387 June 2025'); cover story label 'SUNGHOON'",
             board_label="ESQUIRE KOREA · JUN 2025 COVER", board_meta="2025 · solo cover · preppy trench + tie",
             role="Preppy/princely styling: trench coat, shirt, tie and side-swept hair; warm three-quarter",
             why_chosen="The most direct sartorial bridge to Prince Gumball: a buttoned-up, tailored, slightly retro menswear silhouette in caramel and navy. The soft, composed expression and side-parted hair read aristocratic rather than rock-star."),
        dict(file="sunghoon_05_hince_2024_blue_closeup.jpg", src="sunghoon/20240603140247217_00.jpg",
             title="Hince campaign — Sunghoon with blue compact, close-up on cyan",
             final_url="https://t1.daumcdn.net/news/202406/03/NEWS1/20240603140249105aptx.jpg",
             source_page="https://v.daum.net/v/20240603140247217", publisher="News1 (뉴스1), via Daum News; campaign image for Hince",
             published_date="2024-06-03", era="Hince brand-model announcement/campaign, June 2024",
             board_label="HINCE · BLUE CLOSE-UP", board_meta="2024 · beauty campaign · frontal close-up",
             role="Clean frontal beauty close-up; cool pastel blue palette, dewy skin and glossy lip",
             why_chosen="A rare clean, brightly lit frontal close-up at good resolution. Shows Sunghoon's fair-cool complexion, straight dark brows, soft eye line and full, naturally pink lips; the cyan background works surprisingly well with a bubblegum-pink costume for a candy-contrast palette."),
        dict(file="sunghoon_06_cosmopolitan_2023_black.jpg", src="sunghoon/20230816213224503_00.jpg",
             title="Cosmopolitan Korea 2023 — Sunghoon in black turtleneck with gold chain",
             final_url="https://t1.daumcdn.net/news/202308/16/poctan/20230816213225414awsd.jpg",
             source_page="https://v.daum.net/v/20230816213224503", publisher="Poctan, via Daum News; Cosmopolitan Korea photos",
             published_date="2023-08-16", era="Cosmopolitan Korea 2023 cover story with Jake and Sunghoon; companion cover labels 'JAKE & SUNGHOON'",
             board_label="COSMOPOLITAN · BLACK & GOLD", board_meta="2023 · cover story · close-up, hand to face",
             role="Close-up with hand framing the cheek; black turtleneck, gold chain, wispy fringe",
             why_chosen="Shows the softer, prettier side of Sunghoon's features: smooth oval face, long neck, delicate mouth and calm inward gaze. The hand-to-face pose is a useful Gumball-like gesture of poise and slight vanity."),
        dict(file="sunghoon_07_cosmopolitan_2023_white.jpg", src="sunghoon/20230816213224503_01.jpg",
             title="Cosmopolitan Korea 2023 — Sunghoon in white poet blouse with layered gold necklaces",
             final_url="https://t1.daumcdn.net/news/202308/16/poctan/20230816213225584jflx.jpg",
             source_page="https://v.daum.net/v/20230816213224503", publisher="Poctan, via Daum News; Cosmopolitan Korea photos",
             published_date="2023-08-16", era="Cosmopolitan Korea 2023 cover story with Jake and Sunghoon; companion cover labels 'JAKE & SUNGHOON'",
             board_label="COSMOPOLITAN · WHITE & GOLD", board_meta="2023 · cover story · 3/4, romantic white blouse",
             role="Romantic white blouse and layered gold styling; three-quarter torso and face",
             why_chosen="A softer, romantic princeling reference: white open-collar blouse, layered gold necklaces and a direct, slightly tousled look. This is the clearest styling analogue to Prince Gumball's puff-sleeved, jewel-trimmed hot-pink royal outfit."),
        dict(file="sunghoon_08_loreal_2024_red_closeup.jpg", src="sunghoon/20241001015540688_07.jpg",
             title="L'Oréal Paris 2024 — Sunghoon against deep red, black shirt, hand behind head",
             final_url="https://t1.daumcdn.net/news/202410/01/WEDDING21/20241001015544408hyzt.jpg",
             source_page="https://v.daum.net/v/20241001015540688", publisher="Weddings 21 (channel WEDDING21), via Daum News; campaign images for L'Oréal Paris",
             published_date="2024-10-01", era="L'Oréal Paris new-ambassador campaign featuring Sunghoon and Han So-hee, October 2024",
             board_label="L'ORÉAL 2024 · RED CLOSE-UP", board_meta="2024 · campaign · frontal, intense gaze",
             role="Frontal close-up on saturated red; high-contrast dark styling and direct gaze",
             why_chosen="The most intense and saturated portrait: deep red backdrop, black shirt and dark swept-back hair push Sunghoon toward a regal, almost vampiric register. Useful if the crossover wants Gumball to feel less pastel and more commanding."),
        dict(file="sunghoon_09_loreal_2025_gold_silk.jpg", src="sunghoon/20250201190546166_03.jpg",
             title="L'Oréal Paris 2025 — Sunghoon in champagne-gold silk shirt, warm halo light",
             final_url="https://t1.daumcdn.net/news/202502/01/WEDDING21/20250201190553108tqgt.jpg",
             source_page="https://v.daum.net/v/20250201190546166", publisher="Weddings 21 (channel WEDDING21), via Daum News; campaign images for L'Oréal Paris",
             published_date="2025-02-01", era="L'Oréal Paris new-product campaign featuring Han So-hee and Sunghoon, February 2025",
             board_label="L'ORÉAL 2025 · GOLD SILK", board_meta="2025 · campaign · warm frontal/3/4, golden hour",
             role="Soft warm frontal-to-three-quarter beauty portrait; golden silk, glowing skin",
             why_chosen="Shows how Sunghoon's pale, cool-toned features warm up under gold light and why champagne/gold styling makes him look especially princely. The luminous skin and gently parted hair are core to a 'royal jelly prince' reading for Gumball."),
        dict(file="sunghoon_10_press_2026_closeup.jpg", src="sunghoon/20261203184231844_00.jpg",
             title="Newsen press portrait — red-carpet/event close-up, dark hair, navy leather jacket",
             final_url="https://t1.daumcdn.net/news/202612/03/newsen/20261203184231632zvby.jpg",
             source_page="https://v.daum.net/v/20261203184231844", publisher="Newsen (뉴스엔), via Daum News",
             published_date="2026-12-03", era="Newsen 'Photo & HD' event coverage, 3 December 2026",
             board_label="NEWSEN PRESS · DEC 2026", board_meta="2026 · press · clean frontal, natural styling",
             role="Latest clean frontal press close-up; natural dark hair and skin, corroborates identity across eras",
             why_chosen="A crisp, unretouched-looking press photograph that confirms the same facial structure across four years of editorials: straight thick brows, small beauty marks, full pink lips and soft oval jaw. The navy leather jacket and layered silver necklaces suggest a darker, modern prince."),
    ],
    "supplemental": dict(file="official_belift_profile.jpg", src="sunghoon/belift-profile.jpg",
             title="BELIFT LAB official ENHYPEN artist profile — Sunghoon roster portrait",
             final_url="https://d1pod9gflbwpzj.cloudfront.net/main/c8b47d60-b229-4b2a-a464-2043a207e4b9.jpg",
             source_page="https://beliftlab.com/artist/profile/ENHYPEN?lang=en", publisher="BELIFT LAB (HYBE)", published_date="undated on page; retrieved 2026-12-22",
             era="Official artist profile roster image, current at retrieval",
             why_chosen="Agency-controlled identification: the roster labels this portrait 'SUNGHOON' and lists his birth date as 2002.12.08. Included only as provenance/ID verification because the file is too small (230 × 440) for production reference."),
}

def build_person(person):
    outdir = os.path.join(ROOT, person["id"])
    os.makedirs(outdir, exist_ok=True)
    manifest = {
        "schema": "jayhoon-identity-reference-manifest/v1",
        "compiled": COMPILED,
        "subject": {k: person[k] for k in ["display_name","legal_name","korean_name","stage_name","group","agency","crossover_role","disambiguation"]},
        "scope": "Curated real-person identity references for visual development only. Images are third-party editorial, campaign and press photographs; copyright remains with the respective publishers/photographers. Not for redistribution or commercial reuse without permission.",
        "collection_method": "Candidates located through Daum News search; images fetched directly from the publisher's public Daum CDN originals (t1.daumcdn.net/news/...) with Python urllib on 2026-12-22. No login, paywall or anti-bot challenge was bypassed. Dimensions and SHA-256 computed locally with Pillow/hashlib on the final byte-identical files.",
        "primary_image_count": len(person["items"]),
        "supplemental_count": 1,
        "caveats": [
            "Publisher sizes vary: the largest long-edge is 1800 px, but several press reposts are 600–700 px wide. These are the actual delivered dimensions, not upscales.",
            "No agency press-kit or magazine-original CDN was located in the timebox; editorial images are originals as republished on Daum News by the credited outlet/magazine. For print or large-format final art, license the original high-res files from the publisher or BELIFT LAB.",
            "Cover/page typography is baked into some images (Vogue/Elle/Esquire/Dazed); this is useful for verifying attribution but should be masked or kept away from final render textures."
        ],
        "items": [],
        "supplemental_official_id": None
    }
    for rank, item in enumerate(person["items"], 1):
        src = os.path.join(STAGE, item["src"])
        dest = os.path.join(outdir, item["file"])
        shutil.copy2(src, dest)
        w, h, fmt, mode = img_info(dest)
        rec = {
            "id": f"{person['id'][:1].upper()}{rank:02d}",
            "rank": rank,
            "file": item["file"],
            "path": f"character-production/references/{person['id']}/{item['file']}",
            "title": item["title"],
            "why_chosen": item["why_chosen"],
            "role": item["role"],
            "final_url": item["final_url"],
            "source_page": item["source_page"],
            "publisher": item["publisher"],
            "published_date": item["published_date"],
            "date_or_era": item["era"],
            "resolution": {"width": w, "height": h, "megapixels": round(w*h/1e6, 2)},
            "format": fmt, "mode": mode, "bytes": os.path.getsize(dest), "sha256": sha256(dest),
            "board_label": item["board_label"], "board_meta": item["board_meta"],
            "rights": "Third-party editorial/campaign/press image; all rights with publisher/photographer. Reference use only.",
        }
        manifest["items"].append(rec)
    sup = person["supplemental"]
    ssrc = os.path.join(STAGE, sup["src"]); sdest = os.path.join(outdir, sup["file"])
    shutil.copy2(ssrc, sdest)
    w, h, fmt, mode = img_info(sdest)
    manifest["supplemental_official_id"] = {
        "file": sup["file"], "path": f"character-production/references/{person['id']}/{sup['file']}",
        "title": sup["title"], "final_url": sup["final_url"], "source_page": sup["source_page"],
        "publisher": sup["publisher"], "published_date": sup["published_date"], "date_or_era": sup["era"],
        "resolution": {"width": w, "height": h, "megapixels": round(w*h/1e6, 2)},
        "format": fmt, "bytes": os.path.getsize(sdest), "sha256": sha256(sdest), "why_included": sup["why_chosen"],
    }
    with open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return manifest

FONT_DIR = "C:/Windows/Fonts"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_width:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines[:2]

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0,2,4))

def make_board(person, manifest):
    W, H = 2600, 1772
    bg = (16, 16, 20)
    card = (28, 28, 34)
    ink = (244, 241, 236)
    muted = (166, 164, 174)
    accent = hexrgb(person["accent"])
    img = Image.new("RGB", (W, H), bg)
    # subtle vertical gradient + accent glow top-right
    grad = Image.new("RGB", (W, H), bg)
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = y / H
        gd.line([(0,y),(W,y)], fill=(int(16+7*t), int(16+5*t), int(20+9*t)))
    glow = Image.new("RGB", (W, H), (0,0,0))
    gd2 = ImageDraw.Draw(glow)
    gd2.ellipse([W-700, -500, W+300, 500], fill=(int(accent[0]*0.30), int(accent[1]*0.30), int(accent[2]*0.30)))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img = Image.blend(grad, glow, 0.22).convert("RGB")
    d = ImageDraw.Draw(img)
    margin, gap = 72, 32
    cols = 5
    tile_w = (W - 2*margin - (cols-1)*gap) // cols
    img_h, label_h = 590, 112
    top = 206
    # Header
    d.text((margin, 46), person["display_name"].split(" — ")[0].upper(), font=font("georgiab.ttf", 86), fill=ink)
    name_w = d.textlength(person["display_name"].split(" — ")[0].upper(), font=font("georgiab.ttf", 86))
    roman = person["legal_name"].upper() + "  ·  ENHYPEN"
    d.text((margin + name_w + 34, 83), roman, font=font("bahnschrift.ttf", 30), fill=(220,218,224))
    roman_w = d.textlength(roman, font=font("bahnschrift.ttf", 30))
    d.text((margin + name_w + 34 + roman_w + 24, 84), person["korean_name"], font=font("malgunbd.ttf", 28), fill=accent)
    d.text((margin, 152), person["board_tag"], font=font("arialbd.ttf", 22), fill=accent)
    tag = "CURATED IDENTITY REFERENCES  ·  10 ORIGINALS"
    tw = d.textlength(tag, font=font("arialbd.ttf", 21))
    d.text((W-margin-tw, 152), tag, font=font("arialbd.ttf", 21), fill=muted)
    d.line([(margin, 190), (W-margin, 190)], fill=(58,58,66), width=2)
    d.line([(margin, 190), (margin+140, 190)], fill=accent, width=5)
    # tiles
    for i, rec in enumerate(manifest["items"]):
        r, c = divmod(i, cols)
        x = margin + c*(tile_w+gap)
        y = top + r*(img_h+label_h+gap)
        d.rounded_rectangle([x, y, x+tile_w, y+img_h+label_h], radius=20, fill=card)
        with Image.open(os.path.join(ROOT, person["id"], rec["file"])) as im:
            im = im.convert("RGB")
            # fit within tile, preserving entire image
            scale = min((tile_w-12)/im.width, (img_h-12)/im.height)
            nw, nh = int(im.width*scale), int(im.height*scale)
            thumb = im.resize((nw,nh), Image.Resampling.LANCZOS)
            # soft shadow
            sh = Image.new("RGBA", (tile_w, img_h), (0,0,0,0))
            shd = ImageDraw.Draw(sh)
            shd.rounded_rectangle([(tile_w-nw)//2, (img_h-nh)//2, (tile_w+nw)//2, (img_h+nh)//2], radius=10, fill=(0,0,0,150))
            sh = sh.filter(ImageFilter.GaussianBlur(10))
            region = img.crop((x, y, x+tile_w, y+img_h)).convert("RGBA")
            region.alpha_composite(sh)
            img.paste(region.convert("RGB"), (x, y))
            px = x + (tile_w-nw)//2; py = y + (img_h-nh)//2
            img.paste(thumb, (px, py))
            # thin outline on image
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([px-1, py-1, px+nw, py+nh], radius=8, outline=(90,90,100), width=1)
        # rank badge
        bx, by = x+16, y+16
        d.rounded_rectangle([bx, by, bx+62, by+46], radius=10, fill=(14,14,18))
        badge = f"{i+1:02d}"
        bw = d.textlength(badge, font=font("arialbd.ttf", 24))
        d.text((bx+(62-bw)/2, by+7), badge, font=font("arialbd.ttf", 24), fill=accent)
        # labels
        ly = y + img_h + 12
        f1 = font("arialbd.ttf", 22)
        lines = wrap_text(d, rec["board_label"], f1, tile_w-36)
        for li, line in enumerate(lines):
            d.text((x+18, ly+li*26), line, font=f1, fill=ink)
        d.text((x+18, y+img_h+label_h-30), rec["board_meta"], font=font("arial.ttf", 18), fill=muted)
    # Footer
    fy = H - 56
    d.line([(margin, fy-16), (W-margin, fy-16)], fill=(58,58,66), width=1)
    foot = "SOURCES, FINAL URLS, DIMENSIONS & SHA-256 IN manifest.json  ·  REFERENCE USE ONLY — NOT FOR REDISTRIBUTION"
    d.text((margin, fy), foot, font=font("arial.ttf", 19), fill=muted)
    fn = person["board"]
    out = os.path.join(BOARDS, fn)
    img.save(out, quality=94, subsampling=0)
    return out

def make_overview(jm, sm):
    W, H = 2600, 1620
    img = Image.new("RGB", (W,H), (14,14,18))
    d = ImageDraw.Draw(img)
    ink=(244,241,236); muted=(170,168,178)
    jay_accent=hexrgb(JAY["accent"]); sh_accent=hexrgb(SUNGHOON["accent"])
    # header
    d.text((70,44), "TWO PEOPLE. TWO BOARDS. NEVER INTERCHANGEABLE.", font=font("georgiab.ttf", 57), fill=ink)
    d.text((72,119), "JAY → MARSHALL LEE    ×    SUNGHOON → PRINCE GUMBALL    ·    ENHYPEN IDENTITY REFERENCE OVERVIEW", font=font("arialbd.ttf", 23), fill=muted)
    d.line([(70,166),(W-70,166)], fill=(58,58,66), width=2)
    # columns
    for idx, (person, manifest, accent, x0) in enumerate([(JAY,jm,jay_accent,70),(SUNGHOON,sm,sh_accent,1328)]):
        col_w = 1202
        d.rounded_rectangle([x0-1, 196, x0+col_w, 1510], radius=24, fill=(25,25,31))
        d.rectangle([x0, 225, x0+7, 350], fill=accent)
        d.text((x0+30, 222), person["display_name"].split(" — ")[0].upper(), font=font("georgiab.ttf", 58), fill=ink)
        roman = person["legal_name"].upper() + "  ·  ENHYPEN"
        d.text((x0+32, 293), roman, font=font("bahnschrift.ttf", 24), fill=(215,213,220))
        roman_w = d.textlength(roman, font=font("bahnschrift.ttf", 24))
        d.text((x0+32+roman_w+18, 294), person["korean_name"], font=font("malgunbd.ttf", 23), fill=accent)
        d.text((x0+30, 334), person["board_tag"].split(" / ")[0], font=font("arialbd.ttf", 22), fill=accent)
        # 5 thumbs in row, each 206x270 + labels
        tw, th, gap = 210, 272, 22
        for i, fn in enumerate(person["board_thumbs"]):
            rec = next(r for r in manifest["items"] if r["file"] == fn)
            x = x0 + 30 + i*(tw+gap)
            y = 399
            d.rounded_rectangle([x, y, x+tw, y+th], radius=12, fill=(38,38,46))
            with Image.open(os.path.join(ROOT, person["id"], fn)) as im:
                im = im.convert("RGB")
                # cover-crop thumbnail (center) for clean overview
                s = max(tw/im.width, th/im.height)
                nw, nh = int(im.width*s), int(im.height*s)
                im = im.resize((nw,nh), Image.Resampling.LANCZOS)
                left=(nw-tw)//2; topc=(nh-th)//2
                im=im.crop((left,topc,left+tw,topc+th))
                # rounded mask
                mask=Image.new("L",(tw,th),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,tw-1,th-1],radius=12,fill=255)
                img.paste(im,(x,y),mask)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([x+10,y+10,x+52,y+42],radius=7,fill=(14,14,18))
            d.text((x+17,y+14), f"{i+1:02d}", font=font("arialbd.ttf", 19), fill=accent)
            d.text((x+2, y+th+12), rec["board_label"].split(" · ")[0], font=font("arialbd.ttf", 17), fill=ink)
            d.text((x+2, y+th+35), rec["board_label"].split(" · ")[-1][:26], font=font("arial.ttf", 15), fill=muted)
        # summary cards
        lines = {
            "jay": ["FACE  Angular jaw · thick straight brows · narrow sharp eyes · full lips",
                    "HAIR  Dark, brushed-up or sweat-swept fringe; exposed forehead",
                    "BUILD  Athletic, broad shoulders, strong bare arms",
                    "CROSSOVER  Rock-star swagger, nocturnal cool, dry humour"],
            "sunghoon": ["FACE  Soft oval/tapered jaw · fair skin · straight nose · calm gaze",
                         "HAIR  Dark, comma-parted or sleek wet-look fringe; princely volume",
                         "BUILD  Tall, lean, long neck, refined tailored shoulders",
                         "CROSSOVER  Candy-royal polish, princely poise, subtle steel"],
        }[person["id"]]
        yy = 790
        for j, line in enumerate(lines):
            d.rounded_rectangle([x0+30, yy, x0+col_w-30, yy+110], radius=16, fill=(32,32,39))
            key, val = line.split("  ", 1)
            d.text((x0+52, yy+18), key, font=font("arialbd.ttf", 18), fill=accent)
            # wrap value
            fnt = font("arial.ttf", 25)
            ws = val.split(); cur=""; yline=yy+17
            for w in ws:
                test=(cur+" "+w).strip()
                if d.textlength(test,font=fnt) <= col_w-215:
                    cur=test
                else:
                    d.text((x0+192, yline), cur, font=fnt, fill=ink); cur=w; yline+=32
            d.text((x0+192, yline), cur, font=fnt, fill=ink)
            yy += 125
        d.text((x0+30, 1338), "STRONGEST HERO PICK", font=font("arialbd.ttf", 19), fill=muted)
        hero = "Vogue Korea · Elle Korea · W Korea · airport press" if person["id"]=="jay" else "Elle Korea · Esquire · Dazed · Hince · L'Oréal"
        d.text((x0+30, 1370), hero, font=font("georgiaz.ttf", 31), fill=ink)
        d.text((x0+30, 1420), "Use this folder only. Verify against manifest.json before adding new images.", font=font("arial.ttf", 19), fill=muted)
        d.text((x0+30, 1454), f"character-production/references/{person['id']}/  ·  manifest.json", font=font("arial.ttf", 19), fill=muted)
    # center divider not needed; add bottom strip
    d.line([(70,1540),(W-70,1540)], fill=(58,58,66), width=1)
    d.text((70,1558), "REFERENCE USE ONLY · Third-party editorial/campaign/press images remain © their publishers/photographers · Do not merge identity folders or cross-label faces.", font=font("arial.ttf", 20), fill=muted)
    out = os.path.join(BOARDS, "identity_reference_overview.jpg")
    img.save(out, quality=93, subsampling=0)
    return out

if __name__ == "__main__":
    jm = build_person(JAY)
    sm = build_person(SUNGHOON)
    print("MANIFESTS", len(jm["items"]), len(sm["items"]))
    print("BOARD", make_board(JAY, jm))
    print("BOARD", make_board(SUNGHOON, sm))
    print("OVERVIEW", make_overview(jm, sm))
    for p in (jm, sm):
        for r in p["items"]:
            print(f"{r['id']} | {r['file']} | {r['resolution']['width']}x{r['resolution']['height']} | {r['sha256'][:16]}")
