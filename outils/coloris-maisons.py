"""Maisons d'exemple : peint les volets, fenêtres et portails dans tous les coloris que nous proposons (liste COLORIS de nouveau.py).
Le contour de la peinture est retrouvé en comparant l'image anthracite et les trois coloris déjà faits (maison-blanche.py, maison-pierre.py).
Usage : python3 outils/coloris-maisons.py simulateur [dossier de sortie]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image

D = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else D
FAITS = {'r1': '6c6960', 'r2': '587f4b', 'r3': '637d96'}
SERIE = {'facade': 'g', 'pierre': 'f'}  # une image refaite change de lettre
COLORIS = {'9016': 'f1f0ea', '9010': 'f1ece1', '1015': 'e6d2b5', '7035': 'c5c7c4', '6005': '0f4336', '6021': '89ac76',
           '3004': '6b1c23', '3005': '59191f', '8014': '49392d', '9005': '0e0e10', 'chene-dore': 'a5682a', 'bois': 'b78a56'}
P = np.array([.299, .587, .114], np.float32)


def rvb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def lire(n): return np.asarray(Image.open(f'{D}/{n}.webp').convert('RGB')).astype(np.float32)


# Maison en pierre : volets dégagés, portail et portillon, contours relevés à la main ; les jours et la poignée ne sont jamais peints.
VOLETS = [[(607, 438.5), (619.7, 437), (620, 485), (607, 487.5)], [(643.7, 432), (656.7, 430), (657.5, 478), (644, 480)],
          [(679.3, 374.5), (697.7, 372), (698.5, 471), (681.7, 474.5)], [(735.3, 362), (753.5, 357), (757, 457), (737.7, 460)],
          [(783.3, 400), (801, 397), (802, 454), (784.3, 458.5)], [(836.7, 389), (856.7, 386), (859.5, 443), (837.7, 445.5)]]
BAS = [[(607, 533), (624.7, 531), (626, 602), (607.3, 602)], [(667.7, 527), (688.3, 525), (689, 598), (668.3, 590)],
       [(753, 517), (777.3, 513.5), (781.5, 615), (755, 600)], [(838.7, 506), (867.3, 503), (872, 627), (845, 627)]]
PORTAIL = [(979.5, 556), (993, 557), (997, 561), (1168, 553), (1190, 550), (1248, 548.5), (1248, 789), (992, 757.5)]
PORTILLON = [(545.5, 584), (588, 581), (588, 606), (582, 640), (579.5, 652), (570.5, 664), (571, 668), (574, 671), (574, 707), (549, 707.5)]
# Maison blanche, teintes claires : près des volets, le fond vient de la photo d'origine (volets gris clair), jamais de l'image anthracite, dont le bord sombre ferait un liseré autour des feuilles (31/12).
CLAIRS = [(205, 430, 294, 705), (430, 430, 516, 705), (520, 430, 602, 645), (732, 430, 824, 645), (878, 430, 1068, 650)]
OUVERTS = [(213, 293, 640), (433, 509, 640), (521, 598, 612), (738, 814, 612)]  # volets ouverts : la serrure et les crochets de l'image foncée y laissaient une tache
z = lambda L, dx, dy: [(x / 5 + dx, y / 5 + dy) for x, y in L]
JOURS = [z([(xa, a), (xb, c), (xb, d), (xa, b)], 968, 535) for xa, a, b, xb, c, d in (
    (150, 172, 190, 1000, 140, 158), (152, 262, 280, 1005, 246, 262), (155, 352, 370, 1015, 345, 362), (163, 444, 461, 1025, 443, 461), (165, 532, 551, 1035, 542, 562), (170, 625, 666, 1042, 648, 692),
    (1130, 132, 152, 1401, 122, 142), (1140, 236, 256, 1401, 230, 250), (1145, 340, 355, 1401, 338, 354), (1160, 443, 461, 1401, 445, 463), (1168, 548, 570, 1401, 553, 576), (1178, 652, 700, 1401, 655, 706))]
JOURS += [z([(118, a), (242, a), (242, b), (118, b)], 530, 570) for a, b in ((93, 109), (150, 165), (206, 224), (262, 277), (320, 334), (378, 401))]
POIGNEE = z([(1120, 588), (1135, 588), (1140, 605), (1200, 608), (1200, 618), (1145, 622), (1145, 685), (1122, 685), (1118, 638), (1092, 632), (1092, 622), (1118, 610)], 968, 535)


def nuance(nom, lum, ref):
    """Ombre et lumière de la photo, telles que les anciens programmes les ont peintes."""
    if nom == 'facade': return 1.02 * (np.maximum(lum, 1) / ref) ** .9
    return .92 * np.clip((lum + 14) / (ref + 14), .2, 1.7) ** .8


def forme(polys, taille):
    m = np.zeros((taille[0] * 8, taille[1] * 8), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.round(np.array(p) * 8).astype(np.int32)], 255)
    return cv2.resize(m, taille[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def flou(x, m, sx, sy):
    """Flou limité à la peinture : le mur et le ciel ne bavent pas dedans."""
    g = lambda v: cv2.GaussianBlur(v, (0, 0), sigmaX=sx, sigmaY=sy)
    return g(x * m) / np.maximum(g(m), 1e-3)


def maison(nom, suite):
    d0 = lire(nom); a = lire(nom + suite + '-r0'); lum = (a @ P).astype(np.float32); F = {k: lire(nom + suite + '-' + k) for k in FAITS}
    change = np.max([np.abs(v - a).max(2) for v in F.values()], 0)
    sur = cv2.erode((change > 30).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ref = np.median(lum[sur]); num = den = 0
    for k, h in FAITS.items():
        c = rvb(h) * nuance(nom, lum, ref)[..., None] - a
        num = num + ((F[k] - a) * c).sum(2); den = den + (c * c).sum(2)
    m = np.clip(num / np.maximum(den, 1), 0, 1).astype(np.float32)
    if nom == 'facade':
        m[cv2.dilate((change > 12).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0] = 0  # bruit de compression
        m = cv2.max(m, cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) * (lum < 60))  # petits trous noirs au bord des cadres
    else:
        t = np.clip((change - 10) / 18, 0, 1); m = m * t * t * (3 - 2 * t)
        main = forme(VOLETS + [PORTAIL, PORTILLON], m.shape); loin = cv2.dilate(main, np.ones((9, 9), np.uint8))
        # volets du bas : tout le panneau est peint, sauf les branches claires devant
        bas = forme(BAS, m.shape); libre = 1 - np.clip((lum - 95) / 30, 0, 1); chaud = 1 - np.clip((cv2.medianBlur(a.astype(np.uint8), 3).astype(np.float32) @ np.array([1, 0, -1], np.float32) - 8) / 14, 0, 1)
        m = np.where(cv2.dilate(bas, np.ones((5, 5), np.uint8)) > 0, bas * libre * chaud, m)
        n_, zones, st, _ = cv2.connectedComponentsWithStats((m < .6).astype(np.uint8)); m = np.where((st[zones, cv2.CC_STAT_AREA] < 14) & (bas > .9), np.maximum(m, .95), m)  # points isolés : ce ne sont pas des branches
        m = np.where(loin > 0, main, m) * (1 - forme(JOURS + [POIGNEE], m.shape))
    m = np.clip((m - .06) / .88, 0, 1).astype(np.float32); plein = (m > .9).astype(np.float32)
    # le relief (rainures, barres, lames) se lit autour de la lumière moyenne du panneau ; le grain de la photo, invisible sur du gris foncé, serait grossi sur du clair
    l = np.maximum(lum, 8); net = flou(l, plein, .5, 2.2) if nom == 'facade' else cv2.bilateralFilter(l, 5, 9, 2)
    barres = flou(l, plein, 6, .5) / np.maximum(flou(l, plein, 6, 9), 1); fond = flou(l, plein, 9, 9)
    relief = np.clip(net / np.maximum(fond, 1), .55, 1.35) * (np.clip(barres, .7, 1.2) if nom == 'facade' else 1); large = fond / ref
    if nom == 'pierre': lierre = forme(BAS[3:], m.shape) > 0; relief = np.where(lierre, np.clip(relief, .9, 1.04), relief)  # l'ombre du lierre, tachetée, salirait un volet clair
    fin = relief if nom == 'facade' else np.where(forme(VOLETS + BAS, m.shape) > .5, np.clip(net / np.maximum(flou(l, plein, 2.5, 2.5), 1), .84, 1.04), relief)  # volets clairs : les lames restent, les grandes taches d'ombre s'en vont
    g = np.random.default_rng(7).normal(0, 1, lum.shape).astype(np.float32); v = cv2.GaussianBlur(g, (0, 0), sigmaX=.8, sigmaY=22); w = cv2.GaussianBlur(g, (0, 0), sigmaX=22, sigmaY=.8)
    v /= v.std(); w /= w.std()  # veines du bois : dans le sens des lames
    if nom == 'pierre': v[:, 1002:1168] = w[:, 1002:1168]; v[:, 1202:] = w[:, 1202:]; v[:, 552:580] = w[:, 552:580]
    # volets du bas, derrière la grille : sur du clair, les branches font des trous et les barreaux disparaissent. Panneau plein, barreaux redessinés à leur place
    plat = forme(BAS[3:], m.shape); grille = np.zeros(m.shape, np.float32)
    if nom == 'pierre':
        G = np.zeros((m.shape[0] * 8, m.shape[1] * 8), np.uint8)
        for x in (759.5, 765.5, 771.5, 777.5, 842, 849.5, 857.5, 865.5): cv2.rectangle(G, (round(x * 8 - 5), 572 * 8), (round(x * 8 + 5), 640 * 8), 255, -1)
        cv2.rectangle(G, (750 * 8, round(580.6 * 8)), (875 * 8, round(582.2 * 8)), 255, -1)
        grille = cv2.resize(G, m.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * np.minimum(forme(BAS[2:], m.shape), np.maximum(m, plat)) * .85
    if nom == 'pierre': fin = np.where(plat > .5, cv2.GaussianBlur(fin, (0, 0), 5), fin); relief = np.where(plat > .5, cv2.GaussianBlur(relief, (0, 0), 5), relief)  # sans les taches des branches
    porte = cv2.dilate(forme([PORTILLON], m.shape), np.ones((5, 5), np.uint8))[..., None]
    pres = np.zeros(m.shape, np.float32)
    if nom == 'facade':
        for x0, y0, x1, y1 in CLAIRS: pres[y0:y1, x0:x1] = 1
    for k, h in {**COLORIS, **({} if nom == 'facade' else FAITS)}.items():
        c = rvb(h); clair = float(c @ P) / 255; bois = k in ('chene-dore', 'bois'); t = m
        if clair > .45 or bois:
            n = np.clip(large ** .4, .8 if nom == 'facade' else .93, 1.03) * np.clip(fin if clair > .6 else relief, .55 if nom == 'facade' else .72, 1.08) ** (.8 if clair > .6 else 1); t = np.clip(m * 1.3, 0, 1)
            if nom == 'pierre': t = np.maximum(t, plat)
            elif clair > .6: n = np.where(pres > 0, np.clip(n, .93, 1.04), np.clip(.93 + .3 * (n - .93), .87, 1))  # la serrure et les ombres de l'image foncée ne tachent pas le clair
            if nom == 'facade' and clair > .6:
                for x0, x1, y1 in OUVERTS:  # chaque lame garde sa lumière, de haut en bas ; les taches s'en vont
                    v0 = np.pad(n[454:y1, x0:x1], ((45, 45), (0, 0)), 'reflect'); n[454:y1, x0:x1] = np.median(np.lib.stride_tricks.sliding_window_view(v0, 91, axis=0), -1)
                g_ = np.float32([(900.5, 450.5), (974.5, 449), (977.5, 614.5), (904.5, 614.5)]); d_ = np.float32([(1042.5, 450.5), (984.5, 447.5), (987, 615), (1046.5, 615)])  # volets entrouverts : la feuille de droite, floue dans la photo, reprend les lames de la gauche, en miroir
                v0 = np.pad(n[480:586, 899:979], ((30, 30), (0, 0)), 'reflect'); n[480:586, 899:979] = np.median(np.lib.stride_tricks.sliding_window_view(v0, 61, axis=0), -1)
                mir = cv2.warpPerspective(n.astype(np.float32), cv2.getPerspectiveTransform(g_, d_), n.shape[::-1], flags=cv2.INTER_LINEAR); q_ = forme([[tuple(p) for p in d_]], n.shape); n = n * (1 - q_) + mir * q_
            if clair > .85: n = n * .96
        elif clair < .08: n = 1.1 * large ** .7 * relief ** 1.7
        else: n = nuance(nom, lum, ref) * (.9 if clair < .2 else 1) + (.12 if clair < .2 else 0)
        if bois: n = n * (1 + .03 * v)
        if k == 'chene-dore': c = c * np.array([.97, 1, 1.12], np.float32)
        o = c * n[..., None] + (13 if clair < .08 else 0)
        fond_ = np.where((pres > 0)[..., None], d0, a) if nom == 'facade' and clair > .6 else a
        o = o * t[..., None] + fond_ * (1 - t[..., None]); f = f'{OUT}/{nom}-{SERIE[nom]}-{k}'
        if nom == 'pierre' and (clair > .45 or bois): o = o * (1 - grille[..., None]) + np.array([58, 53, 44], np.float32) * grille[..., None]
        if k in FAITS: o = o * porte + F[k] * (1 - porte); f = f'{OUT}/{nom}-v3-{k}'  # coloris déjà faits : seul le portillon est repris (bord droit, jours ouverts)
        img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))  # image refaite : changer SERIE, ici, dans la page et dans coherence.py (cache)
        img.save(f + '.webp', quality=82, method=4); img.save(f + '.avif', quality=60, speed=6)
        img.resize((960, round(960 * img.height / img.width)), Image.LANCZOS).save(f + '-960.avif', quality=58, speed=6)


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as e: list(e.map(maison, *zip(*[(n, '-v2') for n in ('facade', 'pierre') if len(sys.argv) < 4 or n in sys.argv[3:]])))
