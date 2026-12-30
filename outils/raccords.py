# Faux raccords : la photo « après » doit être la même que celle d’aujourd’hui, au même format, et changer seulement aux mêmes endroits que les autres coloris.
# À lancer après toute nouvelle image : python3 outils/raccords.py
import numpy as np,glob,re
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
import os,sys
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','simulateur','');mal=0
def f(p):
    n=p.split('/')[-1];b=re.match('facade|pierre|appart',n).group(0)
    a=np.asarray(Image.open(D+b+'.webp').convert('RGB')).astype(int);c=np.asarray(Image.open(p).convert('RGB')).astype(int)
    if a.shape!=c.shape:return n,'TAILLE',c.shape
    d=np.abs(a-c).max(2);m=d>40;ys,xs=np.where(m)
    # zones modifiées : 8x8 blocs
    B=m[:m.shape[0]//16*16,:m.shape[1]//16*16].reshape(m.shape[0]//16,16,-1,16).mean((1,3))>.15
    return n,round(m.mean()*100,1),B
fs=[p for p in glob.glob(D+'*.webp') if re.search(r'(facade-(v2|d|e)|pierre-(v3|d|f)|appart-(b|v-b|vr-b))-',p) and 'vignette' not in p]
with ProcessPoolExecutor() as e:R=list(e.map(f,fs))
G={}
for n,p,B in R:
    if p=='TAILLE':print('ÉCHEC format différent',n);mal=1;continue
    k=re.match(r'(facade-v2|facade-d|facade-e|pierre-v3|pierre-d|pierre-f|appart-vr-b|appart-v-b|appart-b)',n).group(0);G.setdefault(k,[]).append((n,p,B))
for k,L in G.items():
    U=np.sum([b for _,_,b in L],0);print(k,len(L),'part modifiée %',min(p for _,p,_ in L),max(p for _,p,_ in L))
    for n,p,b in L:
        seul=(b&(U<=1)).sum()
        if seul>8 and len(L)>2:print('ÉCHEC zone changée que les autres coloris ne touchent pas :',n,seul);mal=1
sys.exit(mal)
