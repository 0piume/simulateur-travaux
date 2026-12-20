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
base='https://0piume.github.io/simulateur-travaux/'+(slug+'/' if slug else '')
d=f'{root}/{slug}' if slug else root
segno.make(base,error='m').save(f'{d}/qr.png',scale=24,border=2,dark='#1d1f21')
t=open(f'{root}/guide/modele.html',encoding='utf-8').read()
up='../../' if slug else '../'
t=t.replace('href="../polices/',f'href="{up}polices/').replace('{{LIEN}}',base).replace('{{QR}}','../qr.png').replace('{{PRODUITS}}',prod).replace('{{NOM}}',nom.title())
os.makedirs(f'{d}/guide',exist_ok=True);open(f'{d}/guide/index.html','w',encoding='utf-8').write(t)
print('ok :',base+'guide/')
