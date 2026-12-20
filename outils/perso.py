#!/usr/bin/env python3
"""Crée une version à son nom : python3 outils/perso.py <dossier> "NOM ENTREPRISE" "Accroche"
Copie la démo client et le tableau de bord dans /<dossier>/, chemins d'images corrigés.
Les produits, coloris et prix se modifient ensuite à la main dans <dossier>/index.html (tableau A)
et <dossier>/tableau-de-bord/index.html (tableau P)."""
import sys,os,re
slug,nom,acc=sys.argv[1],sys.argv[2].upper(),sys.argv[3]
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{root}/{slug}/tableau-de-bord',exist_ok=True)
c=open(f'{root}/index.html',encoding='utf-8').read()
for img in ['avant.jpg','apres.jpg','avant2.jpg','apres2.jpg']:
    c=re.sub(r"(['\"(])"+re.escape(img),r"\1../"+img,c)
c=c.replace("{n:'VOTRE ENTREPRISE',m:'Menuiserie et fermetures'",f"{{n:{nom!r},m:{acc!r}")
c=c.replace('<b id="bn">VOTRE ENTREPRISE</b>',f'<b id="bn">{nom}</b>').replace('<small id="bm">Menuiserie et fermetures</small>',f'<small id="bm">{acc}</small>')
c=c.replace('<i class="mono" id="mono">V</i>',f'<i class="mono" id="mono">{nom[0]}</i>').replace('<title>Votre entreprise ·',f'<title>{nom.title()} ·')
open(f'{root}/{slug}/index.html','w',encoding='utf-8').write(c)
d=open(f'{root}/tableau-de-bord/index.html',encoding='utf-8').read()
d=d.replace('../avant.jpg','../../avant.jpg').replace('../apres.jpg','../../apres.jpg').replace("url(../apres.jpg)","url(../../apres.jpg)")
d=d.replace("const DEF='VOTRE ENTREPRISE';",f"const DEF='VOTRE ENTREPRISE';const OWN={nom!r};").replace("const name=()=>S.n&&S.n!==DEF?S.n:DEF;","const name=()=>S.n&&S.n!==DEF?S.n:OWN;")
open(f'{root}/{slug}/tableau-de-bord/index.html','w',encoding='utf-8').write(d)
print(f'ok : /{slug}/ et /{slug}/tableau-de-bord/')
