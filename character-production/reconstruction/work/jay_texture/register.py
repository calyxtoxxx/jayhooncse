"""Register approved Flow closeup to the approved full-front image in a canonical mesh-XY orthographic space.
Outputs affine mapping template pixel -> closeup pixel plus visual QC overlays."""
import cv2, numpy as np, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"F:\jayhooncse"
FRONT = os.path.join(ROOT, r"character-production\flow-output\selected\jay_front_approved.jpg")
CLOSE = os.path.join(ROOT, r"character-production\flow-output\selected\jay_closeup_approved.jpg")
# front matte bbox / mesh bbox used by project_texture.py
FX0, FY0, FX1, FY1 = 239, 170, 1269, 2640
CX3, CY3, HX, HY = 0.0, -0.0020403, 0.4547381, 0.9980513
# canonical template crop in approved-front pixel coordinates
TX0, TY0, TX1, TY1 = 650, 230, 890, 570
S = 4.0
front = cv2.imread(FRONT, cv2.IMREAD_COLOR)
close = cv2.imread(CLOSE, cv2.IMREAD_COLOR)
W = int((TX1 - TX0) * S); H = int((TY1 - TY0) * S)
# template: front crop scaled by S
Mfront = np.array([[S, 0, -TX0 * S], [0, S, -TY0 * S]], np.float64)
template = cv2.warpAffine(front, Mfront, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# initial affine template -> closeup from landmarks
sx, sy = 4.098 / S, 3.478 / S
# close = A0 * front + b0 ; template u = (fx-TX0)*S
A0 = np.array([[sx, 0, 628 + 4.098 * (TX0 - 714) - 0.0], [0, sy, 805 + 3.478 * (TY0 - 390)]], np.float64)
print("init", A0)
# multi-scale ECC on grayscale blurred
tg = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
cg = cv2.cvtColor(close, cv2.COLOR_BGR2GRAY)
# normalize local contrast: CLAHE
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
# ECC finds warp template->input. It operates on input resampled to template size.
warp = A0.copy()
# downsample for coarse pass
for ds, iters in [(0.5, 80), (1.0, 150)]:
    tm = cv2.resize(tg, None, fx=ds, fy=ds, interpolation=cv2.INTER_AREA)
    w = warp.astype(np.float32).copy(); w[:, 2] *= ds
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, iters, 1e-6)
    try:
        cc, w = cv2.findTransformECC(tm, cg, w, cv2.MOTION_AFFINE, crit, None, 5)
    except cv2.error as e:
        print("ECC failed at", ds, str(e)[:200]); cc = None
    if cc is not None:
        w[:, 2] /= ds; warp = w
        print("ds", ds, "cc", cc, "warp\n", warp)
# warp closeup to template space
R33 = np.vstack([warp, [0, 0, 1]])
Rinv = np.linalg.inv(R33)[:2]
close_in_tpl = cv2.warpAffine(close, Rinv, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(30, 20, 30))
# overlay side by side and 50/50 blend
cv2.imwrite(os.path.join(HERE, "reg_template.png"), template)
cv2.imwrite(os.path.join(HERE, "reg_closeup_in_template.png"), close_in_tpl)
blend = cv2.addWeighted(template, 0.5, close_in_tpl, 0.5, 0)
cv2.imwrite(os.path.join(HERE, "reg_blend.png"), blend)
# checker
chk = template.copy(); yy, xx = np.mgrid[0:H, 0:W]; m = ((xx // 60 + yy // 60) % 2) == 0; chk[m] = close_in_tpl[m]
cv2.imwrite(os.path.join(HERE, "reg_checker.png"), chk)
# also save full-front->closeup affine (pixel coords) and template->closeup
A_front_to_close = (np.vstack([warp, [0, 0, 1]]) @ np.vstack([Mfront, [0, 0, 1]]))[:2]
out = {"template_bbox": [TX0, TY0, TX1, TY1], "template_scale": S, "template_size": [W, H],
       "warp_template_to_closeup": warp.tolist(), "affine_front_to_closeup": A_front_to_close.tolist(),
       "front_bbox": [FX0, FY0, FX1, FY1], "center": [CX3, CY3], "half": [HX, HY]}
json.dump(out, open(os.path.join(HERE, "registration.json"), "w"), indent=2)
print(json.dumps(out, indent=2))


