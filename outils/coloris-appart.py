"""Appartement d'exemple : peint les fenêtres et les volets roulants, vus de la pièce, dans tous les coloris que nous proposons.
Sources : outils/appart/ (photo de Christian Lue, Unsplash ; fenêtres anciennes « avant », fenêtres blanches et volets créés par IA le 28/12/2026).
Le contour de la peinture vient de l'écart entre l'image blanche et la même image en anthracite.
Usage : python3 outils/coloris-appart.py simulateur [dossier de sortie]"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image

D = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else D
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'appart')
SERIE = 'b'  # image refaite : changer SERIE, ici, dans la page et dans coherence.py (cache)
COLORIS = {'7016': '383e42', '9016': 'f1f0ea', '9010': 'f1ece1', '1015': 'e6d2b5', '7039': '6c6960', '7035': 'c5c7c4', '6011': '587f4b', '6005': '0f4336',
           '6021': '89ac76', '5014': '637d96', '3004': '6b1c23', '3005': '59191f', '8014': '49392d', '9005': '0e0e10', 'chene-dore': 'a5682a', 'bois': 'b78a56'}
P = np.array([.299, .587, .114], np.float32)
# Volet roulant : pris dans l'image « volets » (TABLIER), posé derrière la vitre du haut, neuve (NEUVE) ou ancienne (ANCIENNE). Coins : haut gauche, haut droit, bas droit, bas gauche.
TABLIER = [[(148.2, 120.2), (291, 137.5), (292.6, 227.5), (150.5, 215.2)], [(386.8, 150), (539.6, 169.9), (539.6, 249.7), (390, 235.5)], [(616.3, 180.2), (706.4, 192.2), (705.6, 264.8), (618, 256.4)]]
NEUVE = [[(149, 121.6), (291, 139), (294.2, 248), (152.8, 238.3)], [(388.4, 151.4), (536.4, 170.5), (539.6, 266.2), (389.2, 255.7)], [(617.4, 181.4), (704.8, 192.8), (706.4, 279.8), (618, 274.4)]]
ANCIENNE = [[(145.2, 118), (292.6, 135.3), (297.2, 250.5), (149, 240.4)], [(385.2, 148.1), (541.2, 166.3), (544.4, 268.2), (387.6, 257)], [(614.6, 177.8), (708.1, 189.8), (709.8, 281), (615.2, 275.6)]]
BAISSE = .76  # part de la vitre cachée par le volet

def rvb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def lire(n): return np.asarray(Image.open(f'{SRC}/{n}.jpg').convert('RGB').resize((1248, 831), Image.LANCZOS)).astype(np.float32)


def contour(b, a):
    d = np.abs(b - a).max(2); d = np.clip((d - 22) / 50, 0, 1)
    g = cv2.morphologyEx((d > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, z, st, _ = cv2.connectedComponentsWithStats(g)
    garde = cv2.dilate(np.isin(z, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 400]).astype(np.uint8), np.ones((3, 3), np.uint8))
    return (d * garde)[..., None]


def peindre(b, a, m, k):
    c = rvb(COLORIS[k]); clair = float(c @ P) / 255; g = (b @ P)[..., None]
    # la lumière de la pièce est chaude et baisse vers le haut : on garde son relief, pas sa couleur, sinon le blanc devient beige (regard neuf du 28/12)
    chaud = np.maximum(b, 1) / np.maximum(g, 1); jour = np.clip(g / np.percentile(g[m > .9], 78), .3, 1.16) ** .55 * (.12 * chaud + .88)
    if clair > .7: o = c * jour
    else:
        ga = (a @ P)[..., None]; fonce = np.clip(ga / np.median(ga[m > .9]), .4, 1.5) ** .6  # l'image anthracite porte le relief des couleurs foncées
        t = np.clip((clair - .12) / .5, 0, 1); o = c * (t * jour * 1.04 + (1 - t) * fonce) + ((10 + 26 * np.clip(fonce - .8, 0, 1)) if clair < .1 else 0)
    if k in ('chene-dore', 'bois'):
        r = np.random.default_rng(7).normal(0, 1, b.shape[:2]).astype(np.float32); v = cv2.GaussianBlur(r, (0, 0), sigmaX=1.2, sigmaY=9); o = o * (1 + .012 * v / v.std())[..., None]
    return np.clip(o, 0, 255) * m + b * (1 - m)


def poser(fond, v, vitres, garde, marge):
    """Pose chaque tablier peint derrière une vitre ; garde = ce qui reste devant (cadre, joint, poignée) ; marge : le tablier passe derrière le cadre, sans filet clair."""
    for q, d in zip(TABLIER, vitres):
        d = np.float32(d); d = np.float32([d[0], d[1], d[1] + (d[2] - d[1]) * BAISSE, d[0] + (d[3] - d[0]) * BAISSE]); d += np.float32([(-marge, -marge), (marge, -marge), (marge, 0), (-marge, 0)])
        M = cv2.getPerspectiveTransform(np.float32(q) + np.float32([(1.6, 1.6), (-1.6, 1.6), (-1.6, -.6), (1.6, -.6)]), d)  # la texture est prise en retrait de ses bords
        w = cv2.warpPerspective(v, M, (v.shape[1], v.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        z = np.zeros(v.shape[:2], np.uint8); cv2.fillConvexPoly(z, np.round(d * 16).astype(np.int32), 255, cv2.LINE_AA, 4)
        z = z[..., None] / 255 * (1 - garde); fond = fond * (1 - z) + w * z
    return fond


def ecrire(o, f):
    img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); img.save(f'{OUT}/{f}.webp', quality=82, method=4); img.save(f'{OUT}/{f}.avif', quality=60, speed=6)
    img.resize((960, 639), Image.LANCZOS).save(f'{OUT}/{f}-960.avif', quality=58, speed=6)


def volets():
    """Les deux images de volets, sans la poignée qui mordait sur le tablier de droite."""
    L = []
    for n in ('volets', 'volets-7016'):
        v = lire(n).copy()
        for x in range(612, 623): v[232:266, x] = v[233:267, x + 12]
        L.append(v)
    return L


def coloris(k):
    b, a, av = map(lire, ('blanc', 'blanc-7016', 'avant')); vb, va = volets(); m = contour(b, a); f = peindre(b, a, m, k)
    ecrire(f, f'appart-{SERIE}-{k}')
    z = np.zeros(b.shape[:2], np.float32)
    for q in TABLIER: cv2.fillConvexPoly(z, np.round(np.float32(q)).astype(np.int32), 1)
    z = z[..., None]; v = peindre(vb, va, z, k)
    joint = np.clip((70 - (b @ P)[..., None]) / 30, 0, 1); ecrire(poser(f, v, NEUVE, np.maximum(m, joint), 3), f'appart-vr-{SERIE}-{k}')
    ecrire(poser(av, v, ANCIENNE, np.zeros_like(m), .8), f'appart-v-{SERIE}-{k}')


if __name__ == '__main__':
    avant = lire('avant'); ecrire(avant, 'appart')

    with ProcessPoolExecutor(4) as e: list(e.map(coloris, COLORIS))
