#!/usr/bin/env python3
"""Fabrique le QR code et le guide de mise en ligne.
python3 outils/guide.py [<dossier>] "<produits, ex. volets et portails>" "<NOM ENTREPRISE>"
Sans dossier (""), fabrique la version d'exemple à la racine."""
import sys,os,subprocess
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug,prod,nom=sys.argv[1],sys.argv[2],sys.argv[3]
try: import segno
except ImportError:
    subprocess.run([sys.executable,'-m','pip','install','-q','segno'],check=True);import segno
base='https://pratikia.pages.dev/'+(slug or 'simulateur')+'/'
d=f'{root}/{slug or "simulateur"}'
segno.make(base,error='m').save(f'{d}/qr.png',scale=24,border=2,dark='#1d1f21')
t=open(f'{root}/outils/modele-guide.html',encoding='utf-8').read()
up='../../'
t=t.replace('href="../polices/',f'href="{up}polices/').replace('{{LIEN}}',base).replace('{{QR}}','../qr.png').replace('{{PRODUITS}}',prod).replace('{{NOM}}',nom)
os.makedirs(f'{d}/guide',exist_ok=True);open(f'{d}/guide/index.html','w',encoding='utf-8').write(t)
import html as _h
af=open(f'{root}/outils/modele-affiche.html',encoding='utf-8').read().replace('{{NOM}}',_h.escape(nom)).replace('{{PRODUITS}}',_h.escape(prod))
os.makedirs(f'{d}/affiche',exist_ok=True);open(f'{d}/affiche/index.html','w',encoding='utf-8').write(af)
print('ok :',base+'guide/')
