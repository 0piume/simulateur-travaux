#!/usr/bin/env python3
"""Fabrique le QR code et l'affiche d'un artisan (il n'y a plus de guide : l'artisan n'a rien à régler).
python3 outils/guide.py [<dossier>] "<produits, ex. volets et portails>" "<NOM ENTREPRISE>" [<couleur>] [<logo>]
Sans dossier (""), fabrique la version d'exemple dans /simulateur/."""
import sys,os,subprocess,html as _h
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug,prod,nom=sys.argv[1],sys.argv[2],sys.argv[3]
coul,logo=(sys.argv[4:]+['',''])[:2]  # couleur de marque et fichier du logo, donnés par perso.py
try: import segno
except ImportError:
    subprocess.run([sys.executable,'-m','pip','install','-q','segno'],check=True);import segno
base='https://pratikia.fr/'+(slug or 'simulateur')+'/'
d=f'{root}/{slug or "simulateur"}'
segno.make(base+'?s=qr',error='m').save(f'{d}/qr.png',scale=24,border=2,dark='#13294b')
af=open(f'{root}/outils/modele-affiche.html',encoding='utf-8').read().replace('{{LIEN}}',base.replace('https://','').rstrip('/')).replace('{{NOM}}',_h.escape(nom)).replace('{{COULEUR}}',f' style="background:{coul}"' if coul else '').replace('{{LOGO}}',f'<img src="../{logo}" alt="">' if logo else '').replace('{{LONG}}',' class="long"' if len(prod)>32 else '').replace('{{PRODUITS_MAJ}}',_h.escape(', '.join(x if i==0 or x[1:2].isupper() else x[:1].lower()+x[1:] for i,x in enumerate((prod[:1].upper()+prod[1:]).split(', ')))))
os.makedirs(f'{d}/affiche',exist_ok=True);open(f'{d}/affiche/index.html','w',encoding='utf-8').write(af)
print('ok :',base+'affiche/')
