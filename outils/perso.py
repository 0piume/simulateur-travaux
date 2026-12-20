#!/usr/bin/env python3
"""Crée une version à son nom :
python3 outils/perso.py <dossier> "NOM ENTREPRISE" "Accroche" [--couleur #23483d] [--police "Playfair Display"] [--logo chemin/logo.png]
--couleur : couleur de marque (boutons principaux et pastille du logo).
--police  : police Google Fonts des titres (nom exact, comme sur fonts.google.com).
--logo    : image du logo, copiée dans le dossier et affichée à la place de l'initiale.
Copie la démo client et le tableau de bord dans /<dossier>/, chemins d'images corrigés.
Les produits, coloris et prix se modifient ensuite à la main dans <dossier>/index.html (tableau A)
et <dossier>/tableau-de-bord/index.html (tableau P)."""
import sys,os,re,shutil,argparse
ap=argparse.ArgumentParser();ap.add_argument('slug');ap.add_argument('nom');ap.add_argument('acc')
ap.add_argument('--couleur');ap.add_argument('--police');ap.add_argument('--logo')
A=ap.parse_args();slug,nom,acc=A.slug,A.nom.upper(),A.acc
if A.couleur and not re.fullmatch(r'#[0-9a-fA-F]{6}',A.couleur):sys.exit('couleur au format #rrggbb')
def style(logo_url,pol=None):
    css=[];head=''
    if A.couleur:css.append(f'.mono,.cta:not(.ral),.btn.dark{{background:{A.couleur}!important;border-color:{A.couleur}!important;color:#fff!important}}')
    if A.police:
        fam=A.police.strip();head+=f'<link rel="stylesheet" href="{pol}">'
        css.append(f'h1,h2,h3,.brand b,.mono,.price strong,.num{{font-family:"{fam}",system-ui,sans-serif!important;font-stretch:100%!important}}')
    if logo_url:css.append(f'.mono{{background:#fff url({logo_url}) center/contain no-repeat!important;color:transparent!important}}')
    return head+(f'<style>{"".join(css)}</style>' if css else '')
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{root}/{slug}/tableau-de-bord',exist_ok=True)
c=open(f'{root}/index.html',encoding='utf-8').read()
c=c.replace('href="polices/','href="../polices/').replace('href="mentions/','href="../mentions/')
for img in ['avant.jpg','apres.jpg','avant2.jpg','apres2.jpg']:
    c=re.sub(r"(['\"(])"+re.escape(img),r"\1../"+img,c)
c=re.sub(r"\{n:'VOTRE ENTREPRISE',m:'[^']*'",lambda m_:f"{{n:{nom!r},m:{acc!r}",c)
c=c.replace('<b id="bn">VOTRE ENTREPRISE</b>',f'<b id="bn">{nom}</b>').replace('<small id="bm">Menuiserie et fermetures</small>',f'<small id="bm">{acc}</small>')
c=c.replace('<i class="mono" id="mono">V</i>',f'<i class="mono" id="mono">{nom[0]}</i>').replace('<title>Votre entreprise ·',f'<title>{nom.title()} ·')
logo=None
if A.logo:
    ext=os.path.splitext(A.logo)[1].lower() or '.png';logo='logo'+ext;shutil.copy(A.logo,f'{root}/{slug}/{logo}')
if A.police:
    import urllib.request
    fam=A.police.strip();d0=f'{root}/{slug}/polices';os.makedirs(d0,exist_ok=True)
    rq=urllib.request.Request('https://fonts.googleapis.com/css2?family='+fam.replace(' ','+')+':wght@400;600;700&display=swap',headers={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'})
    css=urllib.request.urlopen(rq).read().decode();out=[]
    for k,(sub,blk) in enumerate(re.findall(r'/\* ([a-z-]+) \*/\s*(@font-face\s*\{[^}]*\})',css)):
        if sub not in('latin','latin-ext'):continue
        u=re.search(r'url\((https://[^)]+)\)',blk).group(1);fn=f'f{k}.woff2';urllib.request.urlretrieve(u,f'{d0}/{fn}');out.append(blk.replace(u,fn))
    open(f'{d0}/police.css','w').write('\n'.join(out))
c=c.replace('</head>',style(logo,'polices/police.css')+'</head>',1)
open(f'{root}/{slug}/index.html','w',encoding='utf-8').write(c)
d=open(f'{root}/tableau-de-bord/index.html',encoding='utf-8').read()
d=d.replace('href="../polices/','href="../../polices/').replace('href="../mentions/','href="../../mentions/')
d=d.replace('../avant.jpg','../../avant.jpg').replace('../apres.jpg','../../apres.jpg').replace("url(../apres.jpg)","url(../../apres.jpg)")
d=d.replace("const DEF='VOTRE ENTREPRISE';",f"const DEF='VOTRE ENTREPRISE';const OWN={nom!r};").replace("const name=()=>S.n&&S.n!==DEF?S.n:DEF;","const name=()=>S.n&&S.n!==DEF?S.n:OWN;")
d=d.replace('</head>',style('../'+logo if logo else None,'../polices/police.css')+'</head>',1)
open(f'{root}/{slug}/tableau-de-bord/index.html','w',encoding='utf-8').write(d)
print(f'ok : /{slug}/ et /{slug}/tableau-de-bord/')
import subprocess as _sp
_sp.run([sys.executable,os.path.join(root,'outils','guide.py'),slug,acc.lower(),nom],check=True)
