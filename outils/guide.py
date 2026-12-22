#!/usr/bin/env python3
"""Fabrique le QR code et l'affiche d'un artisan (il n'y a plus de guide : l'artisan n'a rien à régler).
python3 outils/guide.py [<dossier>] "<produits, ex. volets et portails>" "<NOM ENTREPRISE>" [<ignoré>]
Sans dossier (""), fabrique la version d'exemple dans /simulateur/."""
import sys,os,subprocess,html as _h
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug,prod,nom=sys.argv[1],sys.argv[2],sys.argv[3]
try: import segno
except ImportError:
    subprocess.run([sys.executable,'-m','pip','install','-q','segno'],check=True);import segno
base='https://pratikia.fr/'+(slug or 'simulateur')+'/'
d=f'{root}/{slug or "simulateur"}'
segno.make(base+'?s=qr',error='m').save(f'{d}/qr.png',scale=24,border=2,dark='#13294b')
af=open(f'{root}/outils/modele-affiche.html',encoding='utf-8').read().replace('{{LIEN}}',base.replace('https://','').rstrip('/')).replace('{{NOM}}',_h.escape(nom)).replace('{{PRODUITS_MAJ}}',_h.escape(prod[:1].upper()+prod[1:]))
os.makedirs(f'{d}/affiche',exist_ok=True);open(f'{d}/affiche/index.html','w',encoding='utf-8').write(af)
print('ok :',base+'affiche/')
