"""Maison en pierre de la démo : peint volets, portail et portillon dans les autres coloris, à partir de l'image anthracite.
Usage : python3 outils/maison-pierre.py simulateur"""
import sys
import cv2
import numpy as np

D = sys.argv[1]
COLORIS = {'r1': (0x6c, 0x69, 0x60), 'r2': (0x58, 0x7f, 0x4b), 'r3': (0x63, 0x7d, 0x96)}  # RAL 7039, 6011, 5014
ZONES = [
    [(607, 438.5), (619.7, 437), (620, 485), (607, 487.5)], [(643.7, 432), (656.7, 430), (657.5, 478), (644, 480)],
    [(679.3, 374.5), (697.7, 372), (698.5, 471), (681.7, 474.5)], [(735.3, 362), (753.5, 357), (757, 457), (737.7, 460)],
    [(783.3, 400), (801, 397), (802, 454), (784.3, 458.5)], [(836.7, 389), (856.7, 386), (859.5, 443), (837.7, 445.5)],
    [(607, 533), (624.7, 531), (626, 602), (607.3, 602)], [(667.7, 527), (688.3, 525), (689, 598), (668.3, 590)],
    [(753, 517), (777.3, 513.5), (781.5, 615), (755, 600)], [(838.7, 506), (867.3, 503), (872, 627), (845, 627)],
    [(545, 583), (589, 580), (586, 610), (581, 650), (571, 680), (571.5, 707), (550, 707)],
    [(979.5, 556), (993, 557), (997, 561), (1168, 553), (1190, 550), (1248, 548.5), (1248, 789), (992, 757.5)]]


def pas(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


A = cv2.imread(f'{D}/pierre-r0.jpg')
h, w = A.shape[:2]
m = np.zeros((h * 8, w * 8), np.uint8)
for p in ZONES:
    cv2.fillPoly(m, [np.round(np.array(p) * 8).astype(np.int32)], 255)
m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
a = A.astype(np.float32)
doux = cv2.medianBlur(A, 3).astype(np.float32)
P = np.array([.114, .587, .299], np.float32)
lum = a @ P
m *= pas(doux[..., 0] - doux[..., 2], -7, 0) * (1 - pas(doux @ P, 95, 130))
ref = np.median(lum[m > .99])
# ombre du toit adoucie, sinon la couleur disparaît
rel = np.clip((lum + 14) / (ref + 14), .2, 1.7) ** .8
print('ref', ref)
for nom, (r, g, b) in COLORIS.items():
    o = np.array([b, g, r], np.float32) * .92 * rel[..., None]
    o = np.clip(o * m[..., None] + a * (1 - m[..., None]), 0, 255).astype(np.uint8)
    cv2.imwrite(f'{D}/pierre-{nom}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 90])
    cv2.imwrite(f'{D}/pierre-{nom}.webp', o, [cv2.IMWRITE_WEBP_QUALITY, 80])
