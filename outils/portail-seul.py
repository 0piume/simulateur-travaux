"""Maison en pierre sans changer les volets : portail et portillon seuls, dans les 3 autres coloris (fiche du menuisier). À lancer depuis la racine."""
from PIL import Image,ImageChops,ImageFilter
b='simulateur/';A=Image.open(b+'pierre.webp').convert('RGB');P=Image.open(b+'pierre-portail.webp').convert('RGB')
boites=((535,530,592,800),(975,530,1248,800)) # portillon, portail
m=ImageChops.difference(A,P).convert('L').point(lambda v:255 if v>14 else 0)
R0=Image.open(b+'pierre-r0.webp').convert('RGB')
for k in(1,2,3):m=ImageChops.lighter(m,ImageChops.difference(R0,Image.open(f'{b}pierre-r{k}.webp').convert('RGB')).convert('L').point(lambda v:255 if v>12 else 0))
m=m.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(9))
z=Image.new('L',A.size,0);
for q in boites:z.paste(m.crop(q),q[:2])
m=z.filter(ImageFilter.GaussianBlur(1))
for n in(1,2,3):
    o=A.copy();o.paste(Image.open(f'{b}pierre-r{n}.webp').convert('RGB'),(0,0),m);o.save(f'{b}pierre-portail-r{n}.webp',quality=82,method=6)
