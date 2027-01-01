#!/usr/bin/env python3
"""Crée une version à son nom :
python3 outils/perso.py <dossier> "NOM ENTREPRISE" "Accroche" [--couleur #23483d] [--police "Playfair Display"] [--logo chemin/logo.png]
--couleur : couleur de marque (boutons principaux et pastille du logo).
--police  : police Google Fonts des titres (nom exact, comme sur fonts.google.com).
--tel     : téléphone public, écrit dans la page avec le nom : il reste affiché et appelable si le serveur ne répond pas. À donner avec --api.
--logo    : image du logo, copiée dans le dossier et affichée à la place de l'initiale.
--api     : adresse du serveur (ex. https://api.pratikia.fr). La page devient la version en service : vraie photo, vraie demande,
            bandeau et espace de démo retirés. Les produits viennent alors du serveur (artisans.js).
Copie la démo client et le tableau de bord dans /<dossier>/, chemins d'images corrigés.
Les produits, coloris et prix se modifient ensuite à la main dans <dossier>/index.html (tableau A)
et <dossier>/tableau-de-bord/index.html (tableau P)."""
import html as _h,sys,os,re,shutil,argparse,json
ap=argparse.ArgumentParser();ap.add_argument('slug');ap.add_argument('nom');ap.add_argument('acc')
ap.add_argument('--couleur');ap.add_argument('--produits',required=True,help='ce qu\'il pose, au pluriel, pour le guide et l\'affiche');ap.add_argument('--police');ap.add_argument('--tel',default='',help='téléphone public, ex. "01 30 00 00 00"');ap.add_argument('--logo');ap.add_argument('--forme',choices=['carre','rond'],help='forme des boutons, si l\'artisan le demande');ap.add_argument('--api',help='adresse du serveur : la page devient la version en service (vraie photo, vraie demande). Sans --api : démo.')
A=ap.parse_args();slug,nom,acc=A.slug,' '.join(A.nom.split()),A.acc  # nom gardé tel que l'artisan l'écrit
if A.couleur and not re.fullmatch(r'#[0-9a-fA-F]{6}',A.couleur):sys.exit('couleur au format #rrggbb')
tel=' '.join(A.tel.split())
if tel and not re.fullmatch(r'(?:0\d(?: ?\d\d){4}|\+\d[\d ]{7,18})',tel):sys.exit('--tel au format "01 30 00 00 00"')
if re.fullmatch(r'0\d{9}',tel):tel=' '.join(re.findall('..',tel))
def style(logo_url,pol=None):
    css=[];head=''
    if A.couleur:css.append(f'.mono,.cta:not(.ral),.btn.dark{{background:{A.couleur}!important;border-color:{A.couleur}!important;color:#fff!important}}')
    if A.police:
        fam=A.police.strip();head+=f'<link rel="stylesheet" href="{pol}">'
        css.append(f'h1,h2,h3,.brand b,.mono,.price strong,.num{{font-family:"{fam}",system-ui,sans-serif!important;font-stretch:100%!important}}')
    if logo_url:css.append(f'.mono{{background:#fff url({logo_url}) center/contain no-repeat!important;color:transparent!important}}')
    if A.forme:r={'carre':'2px','rond':'99px'}[A.forme];css.append(f'.btn,.cta{{border-radius:{r}!important}}')
    return head+(f'<style>{"".join(css)}</style>' if css else '')
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{root}/{slug}/tableau-de-bord',exist_ok=True)
c=open(f'{root}/simulateur/index.html',encoding='utf-8').read()
# toute image du dossier simulateur, quel que soit son nom : une liste écrite à la main avait oublié les nouvelles (28/12)
c=re.sub(r"(['\"(])((?:(?:facade|pierre|appart)[\w-]*|avant2|apres2)\.(?:webp|jpg|avif))",r"\1../simulateur/\2",c)
c=re.sub(r"\{n:'VOTRE ENTREPRISE',m:'[^']*'",lambda m_:f"{{n:{nom!r},m:{acc!r}",c)
c=c.replace('<b id="bn">VOTRE ENTREPRISE</b>',f'<b id="bn">{_h.escape(nom)}</b>').replace('<small id="bm">Menuiserie et fermetures</small>',f'<small id="bm">{acc}</small>')
c=c.replace('<i class="mono" id="mono">V</i>',f'<i class="mono" id="mono">{nom[0].upper()}</i>').replace('<title>Votre entreprise ·',f'<title>{_h.escape(nom)} ·').replace('<meta property="og:title" content="Votre entreprise ·',f'<meta property="og:title" content="{_h.escape(nom)} ·')
c=c.replace('content="https://pratikia.fr/simulateur/"',f'content="https://pratikia.fr/{slug}/"')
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
c=c.replace('<head>','<head>'+'<meta name="robots" content="noindex">',1)
if A.api:
    if not re.fullmatch(r'https://[a-z0-9.-]+',A.api):sys.exit('--api au format https://serveur')
    js=lambda x:json.dumps(x,ensure_ascii=False).replace('<','\\u003c')
    c=c.replace('<script>\n{\nconst $=i=>',f'<script>window.SIMU={{api:{A.api!r},a:{slug!r},n:{js(nom)},tel:{js(tel)}}}</script>\n<script>\n{{\nconst $=i=>',1)
    if 'window.SIMU=' not in c:sys.exit('injection de window.SIMU impossible : la page a changé')
    # ce qui n'existe que dans l'exemple ne s'affiche jamais, même un instant : la page sautait quand le script le retirait (31/12)
    for motif in (r'<p class="demob">.*?</p>\n',r'\s*<button class="pill" id="openPro".*?</button>'):
        c,n=re.subn(motif,'',c,count=1,flags=re.S)
        if n!=1:sys.exit('retrait du bandeau d\'exemple impossible : la page a changé')
    if '<div id="st1">' not in c:sys.exit('place réservée impossible : la page a changé')
    c=c.replace('<div id="st1">','<div id="st1" class="attente">',1)
    # le nom et le numéro ne dépendent ni du serveur ni du script
    if tel:
        motif='      <p class="tips" id="conseil"'
        if motif not in c:sys.exit('place du téléphone introuvable : la page a changé')
        c=c.replace(motif,f'      <p class="tips" id="secours">Une question\u00a0? {_h.escape(nom)}\u00a0: <a href="tel:{re.sub(chr(32),"",tel)}" style="color:inherit;white-space:nowrap;display:inline-block;padding:12px 0">{tel.replace(" ",chr(160))}</a></p>\n'+motif,1)
    else:print('ATTENTION : sans --tel, aucun numéro ne reste affiché si le serveur ne répond pas.',file=sys.stderr)
    # page sans script (bloqué ou en panne) : le nom et le numéro, et aucun bouton mort
    motif='      <div class="acts">\n        <button class="cta" id="go"'
    if c.count(motif)!=1:sys.exit('place du message sans script introuvable : la page a changé')
    ou=f'appelez {_h.escape(nom)} au\u00a0<a href="tel:{re.sub(chr(32),"",tel)}" style="color:inherit;white-space:nowrap;display:inline-block;padding:12px 0">{tel.replace(" ",chr(160))}</a>' if tel else f'contactez {_h.escape(nom)} directement'
    c=c.replace(motif,f'      <noscript><style>#st1 .lead,#secours,#st1 .acts{{display:none}}</style><p>Le simulateur ne peut pas s’ouvrir sur ce navigateur. Pour votre projet, {ou}.</p></noscript>\n'+motif,1)
    c=c.replace('</head>',f'<link rel="preconnect" href="{A.api}" crossorigin><style>.demo1,.demo2,#openPro,#seePro,#ex{{display:none!important}}</style></head>',1)
# un mot par chose : « exemple » = page publique, « démo » = la sienne, gratuite, « simulateur » = celle en service
def mots(x):
    for o,n in (('Dans cet exemple','Dans cette démo'),('Cet exemple commence','Cette démo commence'),('C’est un exemple :','C’est une démo :'),('C’est un exemple\u00a0:','C’est une démo\u00a0:'),('>Exemple<','>Démo<'),('>Exemple.','>Démo.'),('>Exemple ·','>Démo ·'),('>Exemple :','>Démo :'),('>Exemple\u00a0:','>Démo\u00a0:'),('(Exemple','(Démo'),("'Exemple, client","'Démo, client"),('· Exemple<','· Démo<'),('(exemple)','(démo)')):x=x.replace(o,n)
    return x
c=c.replace('href="maison-','href="/simulateur/maison-')  # icônes : une seule copie
c=mots(c)
open(f'{root}/{slug}/index.html','w',encoding='utf-8').write(c)
d=open(f'{root}/simulateur/tableau-de-bord/index.html',encoding='utf-8').read()
d=re.sub(r"\.\./(?=(?:facade|pierre|appart)[\w-]*\.(?:webp|jpg))",'../../simulateur/',d)
d=d.replace("src='../'+(","src='../../simulateur/'+(")
if re.search(r"['\"(]\.\./(facade|pierre|appart)[\w-]*\.(webp|jpg)",d):sys.exit('tableau de bord : une image reste en ../ (chemin cassé)')
d=d.replace("const DEF='VOTRE ENTREPRISE';",f"const DEF='VOTRE ENTREPRISE';const OWN={nom!r};").replace("const name=()=>S.n&&S.n!==DEF?S.n:DEF;","const name=()=>OWN;")
d=d.replace('</head>',style('../'+logo if logo else None,'../polices/police.css')+'</head>',1)
d=d.replace('<head>','<head>'+'<meta name="robots" content="noindex">',1)
d=mots(d)
open(f'{root}/{slug}/tableau-de-bord/index.html','w',encoding='utf-8').write(d)
print(f'ok : /{slug}/ et /{slug}/tableau-de-bord/')
import subprocess as _sp
_sp.run([sys.executable,os.path.join(root,'outils','guide.py'),slug,A.produits,nom,A.couleur or '',logo or ''],check=True)
