import numpy as np,sys
from PIL import Image,ImageFilter
R='/home/user/simulateur-travaux/simulateur/'
A=np.asarray(Image.open(R+'apres.jpg').convert('RGB')).astype(np.float32)
G=np.asarray(Image.open(R+'apres-r2.jpg').convert('RGB')).astype(np.float32)
d=np.abs(G-A).sum(2)
m0=Image.fromarray(((d>45)*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
lum=A@np.array([.299,.587,.114])
mk0=np.asarray(m0)>127
med=np.median(lum[mk0])
mx=A.max(2);mn=A.min(2);sat=(mx-mn)/(mx+1)
clo=np.asarray(m0.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11)))>127
dil=np.asarray(Image.fromarray((clo*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>127
halo=dil&~mk0&(lum<med*1.9)&(sat<0.30)
mk=mk0|halo
m=Image.fromarray((mk*255).astype(np.uint8))
a=np.asarray(m.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[...,None]/255
tgt=np.array([int(sys.argv[1][i:i+2],16) for i in (1,3,5)],np.float32)
# shading: soft, keeps relief but removes deep dark streaks
r=np.clip(lum/med,0.2,3.0)
loc=np.asarray(Image.fromarray(np.clip(lum,0,255).astype(np.uint8)).filter(ImageFilter.BoxBlur(7))).astype(np.float32)
rr=np.clip((lum+1)/(loc+1),0.5,2.0)
sh=np.clip(rr**0.6*np.clip(loc/med,0.8,1.2)**0.5,0.75,1.25)[...,None]
new=np.clip(tgt*sh,0,255)
out=A*(1-a)+new*a
Image.fromarray(out.astype(np.uint8)).save(sys.argv[2],quality=90)
print('med',round(med,1),'halo px',int(halo.sum()))
