"""Maison blanche : rapproche la teinte des deux battants du volet entrouvert, à droite (Gabriel, 28/12 : « les 2 ne sont pas de la même couleur »).
Le battant de droite, plus à l'ombre, semblait peint d'un autre gris. Il reste un peu plus sombre, comme sur la photo.
Usage : python3 outils/volet-droit.py simulateur  (lit facade-r0 à r3, écrit facade-v2-r0 à r3 ; lancer ensuite coloris-maisons.py)"""
import sys
import cv2
import numpy as np
from PIL import Image

D = sys.argv[1]
AUTRES = [[(219, 452), (290, 452), (287, 690), (215, 690)], [(437, 452), (506, 452), (503.5, 690), (435, 690)], [(524, 453), (595, 453), (594.5, 615), (524, 613)], [(741, 453), (809.5, 453), (810, 616), (742, 615)]]
BATTANTS = [([(900, 450), (975, 447.5), (978.5, 615), (903, 615.5)], 1.03), ([(984, 446), (1043.5, 450.5), (1046.5, 616), (985, 616)], .95)]


def forme(polys, taille):
    m = np.zeros((taille[0] * 8, taille[1] * 8), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.round(np.array(p) * 8).astype(np.int32)], 255)
    return cv2.resize(m, taille[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255


for r in ('r0', 'r1', 'r2', 'r3'):
    a = np.asarray(Image.open(f'{D}/facade-{r}.webp').convert('RGB')).astype(np.float32); t = a.shape[:2]
    dans = lambda P: np.median(a[cv2.erode((forme(P, t) > .99).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0], 0)
    cible = dans(AUTRES); o = a.copy()
    for p, k in BATTANTS:
        m = forme([p], t)[..., None]; m = m * (a.max(2) < 200)[..., None]  # jamais le mur
        o = o * (1 - m) + np.clip(a * (cible * k / dans([p])), 0, 255) * m
    img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); f = f'{D}/facade-v2-{r}'
    img.save(f + '.jpg', quality=90); img.save(f + '.webp', quality=86, method=4); img.save(f + '.avif', quality=62, speed=5)
    img.resize((960, 640), Image.LANCZOS).save(f + '-960.avif', quality=60, speed=5)
