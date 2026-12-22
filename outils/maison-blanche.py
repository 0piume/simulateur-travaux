"""Maison blanche de la démo : cale l'image faite avec Gemini sur la photo d'origine, puis peint les coloris.
Usage : python3 outils/maison-blanche.py <avant.jpg> <apres-gemini.jpg> <dossier de sortie>"""
import sys
import cv2
import numpy as np

AVANT, APRES, OUT = sys.argv[1:4]
L, H = 1248, 832
COLORIS = {'r1': (0x6c, 0x69, 0x60), 'r2': (0x58, 0x7f, 0x4b), 'r3': (0x63, 0x7d, 0x96)}  # RAL 7039, 6011, 5014
VOLETS = [
    [(219, 452), (290, 452), (287, 690), (215, 690)], [(437, 452), (506, 452), (503.5, 690), (435, 690)],
    [(524, 453), (595, 453), (594.5, 615), (524, 613)], [(741, 453), (809.5, 453), (810, 616), (742, 615)],
    [(901, 450.5), (974, 448), (977.5, 614), (904, 614.5)], [(985, 446.5), (1043, 451), (1046, 615.5), (986, 615)]]
CADRES = [[(300.7, 457), (430.5, 457), (428, 690), (297.5, 690)], [(602, 458), (733, 458), (733, 614), (602, 614)]]
VITRES = [
    [(310.7, 468), (360, 468), (358, 690), (308, 690)], [(375, 468), (424, 468), (422, 690), (372, 690)],
    [(610.7, 469), (660, 469), (660, 602), (610.7, 602)], [(674, 469), (723, 469), (723, 602), (674, 602)]]
OUVERTURES = [(208, 440, 514, 700), (516, 440, 822, 640), (890, 436, 1062, 640)]


def pas(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def masque(polys):
    m = np.zeros((H * 8, L * 8), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(np.array(p) * 8).astype(np.int32)], 255)
    return cv2.resize(m, (L, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def caler(avant, apres):
    s = cv2.SIFT_create(6000)
    k1, d1 = s.detectAndCompute(cv2.cvtColor(apres, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = s.detectAndCompute(cv2.cvtColor(avant, cv2.COLOR_BGR2GRAY), None)
    m = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < .7 * b.distance]
    h, _ = cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in m]), np.float32([k2[a.trainIdx].pt for a in m]), cv2.RANSAC, 1.5)
    return cv2.warpPerspective(apres, h, (L, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


B = cv2.resize(cv2.imread(AVANT), (L, H), interpolation=cv2.INTER_AREA)
W = caler(B, cv2.imread(APRES))
# taches de soleil sous la gouttière : en petit, elles font une ligne pointillée qui ressemble à un trucage
g = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY).astype(np.int16)
t = np.zeros((H, L), np.uint8)
t[352:366, 200:1140] = (g - cv2.medianBlur(g.astype(np.uint8), 31).astype(np.int16) > 9)[352:366, 200:1140]
B = cv2.inpaint(B, cv2.dilate(t, np.ones((5, 5), np.uint8)), 4, cv2.INPAINT_TELEA)
# seules les ouvertures changent : mur, toit, haie et ciel restent au pixel près ceux de la photo
z = np.zeros((H, L), np.float32)
for x0, y0, x1, y1 in OUVERTURES:
    z[y0:y1, x0:x1] = 1
z = cv2.GaussianBlur(z, (0, 0), 3)
b = B.astype(np.float32)
haie = cv2.GaussianBlur(pas(b[..., 1] - b[..., 0], 18, 40), (0, 0), .8)
bas = pas(np.repeat(np.arange(H, dtype=np.float32)[:, None], L, 1), 640, 655)
z = (z * (1 - haie * bas))[..., None]
base = W.astype(np.float32) * z + b * (1 - z)

lum = base @ np.array([.114, .587, .299], np.float32)
peint = np.clip(masque(VOLETS) + masque(CADRES) * (1 - masque(VITRES)), 0, 1)
peint *= 1 - pas(lum, 118, 150)  # garde-corps
peint *= 1 - pas(base[..., 2] - base[..., 0], 4, 16)  # haie
ref = np.median(lum[masque([VOLETS[2]]) > .99])


def ecrire(nom, img):
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/{nom}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    cv2.imwrite(f'{OUT}/{nom}.webp', img, [cv2.IMWRITE_WEBP_QUALITY, 84])


ecrire('facade', b)
ecrire('facade-r0', base)
for nom, (r, g, bl) in COLORIS.items():
    c = np.array([bl, g, r], np.float32) * 1.02 * ((lum / ref) ** .9)[..., None]
    ecrire('facade-' + nom, c * peint[..., None] + base * (1 - peint[..., None]))
