#!/usr/bin/env python3
"""Fabrique le QR code et le guide de mise en ligne.
python3 outils/guide.py [<dossier>] "<produits, ex. volets et portails>" "<NOM ENTREPRISE>" [<numéro des appels manqués, ex. 01 23 45 67 89>]
Sans dossier (""), fabrique la version d'exemple à la racine."""
import sys,os,subprocess
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug,prod,nom=sys.argv[1],sys.argv[2],sys.argv[3]
renvoi=''.join(sys.argv[4].split()) if len(sys.argv)>4 and sys.argv[4].strip() else ''
try: import segno
except ImportError:
    subprocess.run([sys.executable,'-m','pip','install','-q','segno'],check=True);import segno
base='https://pratikia.pages.dev/'+(slug or 'simulateur')+'/'
d=f'{root}/{slug or "simulateur"}'
segno.make(base+'?s=qr',error='m').save(f'{d}/qr.png',scale=24,border=2,dark='#1d1f21')
import html as _h0
t=open(f'{root}/outils/modele-guide.html',encoding='utf-8').read()
up='../../'
t=t.replace('href="../polices/',f'href="{up}polices/').replace('{{LIEN}}',base).replace('{{QR}}','../qr.png').replace('{{PRODUITS}}',_h0.escape(prod)).replace('{{NOM}}',_h0.escape(nom))
if renvoi:
    import re as _re
    bloc=(f'<p style="margin:18px 0 0"><b>b. Les appels que vous ne pouvez pas prendre</b> (sur un chantier, en voiture, téléphone éteint) : '
          f'votre client reçoit tout seul un SMS avec votre lien, et vous recevez son message vocal par SMS. À faire une seule fois : sur votre téléphone, '
          f'ouvrez le clavier d\'appel, tapez ce code et appelez.</p>'
          f'<div class="copy"><code id="renvoi">*004*{renvoi}#</code><button type="button" data-c="renvoi">Copier</button></div>'
          f'<p class="note">Votre téléphone affiche « Renvoi activé ». Vos appels décrochés ne changent pas. Pour l\'arrêter un jour : tapez ##004# et appelez. '
          f'Le renvoi part vers un numéro fixe français, compris dans les forfaits illimités habituels.</p>')
    t=_re.sub(r'<!--REFUS-->.*?<!--/REFUS-->',bloc,t,flags=_re.S)
t=t.replace('<!--REFUS-->','').replace('<!--/REFUS-->','')
os.makedirs(f'{d}/guide',exist_ok=True);open(f'{d}/guide/index.html','w',encoding='utf-8').write(t)
import html as _h, json as _j
sms=f"Bonjour, ici {nom}, suite à votre appel. Voici votre maison avec nos {prod} et un prix indicatif, en 2 minutes sur votre téléphone : {base}?s=tel"
ml=f"Bonjour,\n\nSuite à votre demande, vous pouvez voir votre maison avec nos {prod} et un prix indicatif, en 2 minutes sur votre téléphone :\n{base}?s=mail\n\nÀ bientôt,\n{nom}"
env=open(f'{root}/outils/modele-envoyer.html',encoding='utf-8').read().replace('{{UP}}',up).replace('{{SMS}}',_j.dumps(sms,ensure_ascii=False).replace('</','<\\/')).replace('{{MAIL}}',_j.dumps(ml,ensure_ascii=False).replace('</','<\\/')).replace('{{NOMJS}}',_j.dumps(nom,ensure_ascii=False)[1:-1].replace("'","\\'").replace('</','<\\/'))
os.makedirs(f'{d}/envoyer',exist_ok=True);open(f'{d}/envoyer/index.html','w',encoding='utf-8').write(env)
af=open(f'{root}/outils/modele-affiche.html',encoding='utf-8').read().replace('{{NOM}}',_h.escape(nom)).replace('{{PRODUITS}}',_h.escape(prod))
os.makedirs(f'{d}/affiche',exist_ok=True);open(f'{d}/affiche/index.html','w',encoding='utf-8').write(af)
print('ok :',base+'guide/')
