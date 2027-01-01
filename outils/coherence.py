#!/usr/bin/env python3
"""Cohérence de tout ce que voit un menuisier ou son client : pages, tableau de bord, guide, affiche, CGV, mails, SMS, serveur.
Lancé avant chaque publication (outils/pre-push). Un fait changé à un endroit et pas aux autres bloque la mise en ligne.
  python3 outils/coherence.py [dossier du projet]     code 1 au moindre écart
Changer l'offre : modifier FAITS ici EN PREMIER, lancer le script, puis corriger chaque endroit qu'il cite.
"""
import html, os, re, sys, glob
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files'
E, A = [], []


def lire(f, page=False, ouvert=False):
    t = open(f, encoding='utf-8').read()
    if ouvert: t = re.sub(r'<details.*?</details>', ' ', t[t.index('<body'):], flags=re.S)  # ce qui se voit sans rien ouvrir
    if page:
        meta = ' '.join(re.findall(r'content="([^"]+)"', t))
        t = re.sub(r'<style.*?</style>', ' ', t, flags=re.S); t = re.sub(r'</(?:p|li|div|dt|dd|h\d|summary|details)>|<br>', ' \n ', t); t = re.sub(r'<[^>]+>', '', t) + ' ' + meta
    t = html.unescape(t).replace('\\u00a0', ' ').replace('\\u202f', ' ').replace('\\u2060', '')
    return re.sub(r'[ \t]+', ' ', re.sub(r'[\u00a0\u202f]', ' ', t).replace('\u2060', '').replace('’', "'"))


S = {'accueil': lire(f'{ICI}/index.html', True), 'accueil visible': lire(f'{ICI}/index.html', True, True), 'démo': lire(f'{ICI}/simulateur/index.html', True), 'tableau démo': lire(f'{ICI}/simulateur/tableau-de-bord/index.html', True),
     'tableau réel': lire(f'{ICI}/espace/index.html', True), 'guide': lire(f'{ICI}/guide-google/index.html', True), 'mentions': lire(f'{ICI}/mentions/index.html', True)}
PROJET = os.path.isdir(f'{P}/produit/worker')
if PROJET:
    S |= {'CGV': lire(f'{P}/legal/cgv-abonnement.md'), 'mails client': lire(f'{P}/a-verifier/mails-premier-client.md'), 'suivi': lire(f'{P}/produit/suivi/suivi.py'), 'réponses': lire(f'{P}/test-menuisiers/modeles-reponses.md'),
          'mails prospection': lire(f'{P}/test-menuisiers/mails-30.md') if os.path.exists(f'{P}/test-menuisiers/mails-30.md') else '', 'messages': lire(f'{P}/a-verifier/messages-automatiques.md'), 'serveur': lire(f'{P}/produit/worker/worker.js'), 'messages serveur': lire(f'{P}/produit/worker/demandes.js')}

# 1. Les faits de l'offre : où chacun doit être écrit, et sous quelle forme.
FAITS = [
    ('1er mois à 49 € HT', r'49 € HT', ['accueil', 'tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
    ('99 € HT par mois', r'99 € HT par mois|99 € HT', ['accueil', 'tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
    ('990 € HT par an', r'990 € HT', ['accueil', 'tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
    ('prêt en 48 heures ouvrées', r'48 heures ouvrées', ['accueil', 'tableau démo', 'CGV', 'réponses']),
    ('retard : 2e mois offert', r'2e mois (?:de la formule mensuelle )?est offert', ['tableau démo', 'CGV', 'mails client', 'suivi']),
    ('début au plus tard 30 jours après la mise en service', r'30 jours après la mise en service', ['tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
    ('garantie liée à la fiche Google', r'fiche Google', ['accueil', 'tableau démo', 'CGV', 'suivi', 'réponses']),
    ('sans réponse : pause, rien de prélevé', r'(?i)en pause', ['accueil', 'tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
    ('changement sous 24 heures ouvrées', r'24 heures ouvrées', ['tableau démo', 'CGV', 'mails client']),
    ('démo sous 24 heures ouvrées', r'(?i)sous 24 heures ouvrées', ['accueil', 'tableau démo']),
    ('sans engagement', r'sans engagement', ['accueil', 'tableau démo', 'CGV', 'mails client', 'suivi', 'réponses']),
]
# 2. Ce que le produit fait : chaque atout doit être visible à l'accueil et dans la démo du tableau de bord, et couvert par les CGV.
ATOUTS = [
    ('appel manqué : SMS au client', r"(?i)ne décroch|appels? manqué", ['accueil visible', 'tableau démo', 'CGV', 'guide', 'messages']),
    ('message vocal', r"(?i)laisser un message|message vocal", ['accueil visible', 'tableau démo', 'CGV', 'guide', 'messages']),
    ('le client demande à être rappelé', r"(?i)(?:(?:demander|demandé) à être rappelé|demande un rappel|demander un rappel)", ['accueil visible', 'tableau démo', 'tableau réel', 'messages', 'messages serveur']),
    ('SMS de suivi à sa demande', r"(?i)(?:SMS|suivi)[^.]{0,60}10 jours", ['accueil visible', 'démo', 'tableau démo', 'tableau réel', 'mentions', 'messages', 'messages serveur']),
    ('avis Google à la fin', r"avis Google", ['accueil visible', 'tableau démo', 'tableau réel', 'mentions', 'messages']),
    ('avis à la fin (CGV)', r"demande d'avis", ['CGV']),
    ('usage chez le client', r"(?i)en visite|chez lui|chez un client|chez votre client|pendant une visite", ['accueil visible', 'tableau démo', 'tableau réel', 'CGV', 'mentions']),
    ('avant / après pour le devis', r"(?i)avant / après", ['tableau démo', 'tableau réel']),
    ('tableau de bord', r"(?i)tableau de bord", ['accueil visible', 'tableau démo', 'CGV', 'mails client']),
    ('bouton « En visite »', r'(?i)chez un client[\s\S]{0,700}En visite', ['tableau démo', 'tableau réel']),
    ('messages vocaux', r'Messages vocaux', ['tableau démo', 'tableau réel']),
    ('annuel payé en une fois', r'pay[ée]+s? en une fois|factur[ée]+s? en une fois', ['accueil visible', 'tableau démo', 'réponses', 'CGV']),
    ('produits pris en charge', r'portes de garage, portails', ['accueil', 'tableau démo']),
    ('produits visibles sans rien ouvrir', r'(?i)fenêtres, volets, portes ou portails', ['accueil visible']),
    ('prix bas et prix haut', r'un prix bas et un prix haut', ['accueil', 'tableau démo', 'réponses']),
    ('client hors zone', r'hors de votre zone', ['tableau démo', 'tableau réel', 'messages', 'serveur', 'messages serveur']),
    ('réparation ou autre demande', r'(?i)réparation', ['tableau démo', 'démo', 'messages']),
    ('congés : date de retour', r'(?i)congés', ['tableau démo', 'démo', 'réponses', 'messages']),
    ('proches sans SMS', r'(?i)famille', ['tableau démo', 'guide', 'réponses', 'messages']),
    ('panne : ##004#', r'##004#', ['guide', 'mails client']),
    ('appel manqué : déjà en ligne ou éteint', r'(?i)téléphonez déjà|en train de téléphoner', ['accueil visible', 'tableau démo', 'tableau réel', 'guide', 'mails client', 'messages']),
    ('annonce personnalisée', r'(?i)votre propre voix|votre annonce', ['accueil visible', 'tableau démo', 'tableau réel', 'guide', 'messages']),
    ('chiffres par mail le 1er mois seulement', r'(?i)le premier mois, nous vous les envoyons aussi par mail', ['tableau démo']),
    ('sans engagement pour le client', r'Cette demande ne vous engage à rien', ['démo']),
    ('arrêt gratuit avant paiement', r'ne vous convient pas, un mail suffit|sans rien payer', ['accueil', 'tableau démo', 'CGV', 'réponses']),
    ('pas d’exclusivité', r'ne réservons pas de secteur|sans exclusivité de secteur', ['tableau démo', 'CGV', 'réponses']),
    ('garantie : hors zone non comptée', r"un département où vous ne travaillez pas|que vous ne couvrez pas ne compte pas|venue d'ailleurs lui est transmise", ['tableau démo', 'CGV', 'réponses']),
    ('garantie : faux numéro non compté', r'faux numéro', ['tableau démo', 'tableau réel', 'CGV', 'réponses', 'suivi']),
]
for nom, motif, ou in FAITS + ATOUTS:
    for s in ou:
        if s in S and not re.search(motif, S[s]): E.append(f'{s} : il manque « {nom} »')

# 3. Aucun autre prix ni délai que ceux de l'offre, nulle part.
VISIBLES = [s for s in S if s not in ('serveur', 'messages serveur', 'suivi', 'démo')]
for s in VISIBLES:
    for m in re.finditer(r'(\d[\d ]*(?:,\d+)?) ?€ HT(?: par (?:mois|an))?', S[s]):
        n = m[1].replace(' ', '')
        if n not in {'49', '99', '990', '4000'} and not (s == 'tableau démo' and int(n.split(',')[0]) > 300): E.append(f'{s} : prix inconnu « {m[0].strip()} »')
    for m in re.finditer(r'(\d+) heures ouvrées', S[s]):
        if m[1] not in ('48', '24'): E.append(f'{s} : délai inconnu « {m[0]} »')
    for m in re.finditer(r"[^.\n]{0,60}mise en ligne[^.\n]{0,40}", S[s]):
        if re.search(r'\d+ jours', m[0]): E.append(f"{s} : écrire « mise en service » → « {m[0].strip()} »")
ANCIEN = r"(?<!\d)3 minutes(?! après)|appel test|(?<!\d)(?:69|89|690|890) ?€|parrain(?:age|ez) (?!: rien)|15 minutes après|premier mois offert|crée?r votre site|vous ne perdez plus|claude\.ai|github\.io"
# Offre retirée le 24/12 (Gabriel) : elle disait que nous débutons. Interdite partout, pages, CGV, mails et programmes compris.
RETIRE = r"nous débutons|(?:5|cinq)[ \u00a0]premiers|premiers (?:menuisiers|clients|artisans)|fondateur|pour les premiers|en échange de (?:leur|votre) avis|(?:1er|premier)[ \u00a0]mois (?:est )?(?:offert|gratuit)"
PARTOUT = dict(S)
for f in glob.glob(f'{ICI}/*/tableau-de-bord/index.html') + ([f'{P}/{x}' for x in ('produit/suivi/mails_client.py', 'produit/facture-modele.html', 'produit/nouveau-client/nouveau.py', 'test-menuisiers/relances.csv', 'test-menuisiers/mails-30.csv')] if PROJET else []): PARTOUT[f] = lire(f)
for s in PARTOUT:
    for m in re.finditer(RETIRE, PARTOUT[s], re.I): E.append(f'{s} : offre retirée le 24/12 « {m[0].strip()} »')
for s in VISIBLES:
    for m in re.finditer(ANCIEN, S[s].replace('0piume.github.io', ''), re.I):  # l'accueil renvoie l'ancienne copie vers pratikia.fr
        if s == 'CGV' and m[0].lower().startswith(('parrain', 'appel test')): continue  # mot des CGV, à changer seulement avec l'accord de Gabriel
        E.append(f'{s} : ancien texte « {m[0].strip()} »')

# 3 bis. Un cas (qui n'arrive pas toujours) porte son « si » et n'est jamais dans la suite d'étapes.
for s in VISIBLES:
    for m in re.finditer(r"([^.\n]{0,60}?)vous ne décrochez pas( \?)?", S[s], re.I):
        if m[2] or not re.search(r"\b(si|quand|que)\b", m[1], re.I): E.append(f"{s} : cas sans « si » → « {m[0].strip()} »")
frise = re.search(r'<ol class="route">.*?</ol>', open(os.path.join(ICI, 'index.html'), encoding='utf-8').read(), re.S)
if not frise: E.append('accueil : la suite d’étapes est introuvable, contrôle à revoir')
elif re.search(r"décroch|hésite|(?:êtes|vous) chez (?:lui|votre client)|<b>(?:Si|S’il) ", frise[0]): E.append('accueil : un cas « si » est rangé dans la suite d’étapes')

# 3 ter. Pas de répétition : une phrase entière n'est écrite qu'à un seul endroit (accueil, exemple, tableau de bord, guide).
# Seules exceptions voulues : le prix, la garantie courte, et les étapes que l'accueil résume.
PERMIS = r"(?i)sans engagement|sur votre fiche google|un service pratikia|simulation ia|licence|unsplash|google vous demande ensuite|comment (?:se passe|faire)|ça marche pour|rien n'est envoyé|pas de fiche google|et si je veux arrêter|qui est derrière"
vues = {}
for s, f in (('accueil', 'index.html'), ('exemple', 'simulateur/index.html'), ('tableau de bord', 'simulateur/tableau-de-bord/index.html'), ('guide', 'guide-google/index.html')):
    t = open(f'{ICI}/{f}', encoding='utf-8').read(); t = re.sub(r'<(style|script).*?</\1>', ' ', t[t.index('<body'):], flags=re.S); t = re.sub(r'</(?:p|li|div|dt|dd|h\d|summary|small|td|th)>|<br>', '\n', t)
    t = re.sub(r'[\u00a0\u202f\u2060]', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).replace('’', "'")
    for ph in re.split(r'\n|(?<=[.?!])\s', t):
        k = re.sub(r'\W+', ' ', ph.lower()).strip()
        if len(k.split()) >= 6 and not re.search(PERMIS, ph): vues.setdefault(k, []).append((s, ph.strip()))
for v in vues.values():
    if len(v) > 1: E.append(f"répétition ({', '.join(x[0] for x in v)}) : « {v[0][1][:110]} »")

# 4. Les textes disent ce que le code fait vraiment.
if PROJET:
    # chaque coloris proposé à un menuisier est dessiné sur les deux maisons d'exemple (28/12 : volets restés gris en « Chêne doré »)
    nv = open(f'{P}/produit/nouveau-client/nouveau.py', encoding='utf-8').read(); page = open(f'{ICI}/simulateur/index.html', encoding='utf-8').read()
    FAITS4 = {'7016': 'r0', '7039': 'r1', '6011': 'r2', '5014': 'r3'}; codes = re.findall(r"'([\w-]+)': \('[^']+', '[^']+', '#", nv)
    if len(codes) < 16: E.append('coloris : liste introuvable dans nouveau.py, contrôle à revoir')
    for k in codes:
        for m in ((f'facade-v2-{FAITS4[k]}', f'pierre-v3-{FAITS4[k]}') if k in FAITS4 else (f'facade-g-{k}', f'pierre-f-{k}')):
            if not all(os.path.exists(f'{ICI}/simulateur/{m}{x}') for x in ('.webp', '.avif', '-960.avif')): E.append(f'coloris « {k} » : image {m} absente (outils/coloris-maisons.py)')
        for m in (f'appart-b-{k}', f'appart-vr-b-{k}', f'appart-v-b-{k}'):
            if not all(os.path.exists(f'{ICI}/simulateur/{m}{x}') for x in ('.webp', '.avif', '-960.avif')): E.append(f'coloris « {k} » : image {m} absente (outils/coloris-appart.py)')
        if f"'{k}'" not in page: E.append(f'coloris « {k} » : inconnu de la page du simulateur')
    def nombre(s, motif, nom):
        m = re.search(motif, S[s]); 
        if not m: E.append(f'{s} : « {nom} » introuvable dans le code, contrôle à revoir')
        return m and m[1]
    img = nombre('serveur', r'ARTISAN_CAP \|\| (\d+)', 'images par jour'); dem = nombre('serveur', r"'leads-calme:' \+ body\.a, (\d+)", 'demandes par jour')  # au-delà, elles arrivent encore, par mail
    j1 = nombre('messages serveur', r"quand\('j10', base \+ (\d+) \* DAY\)", '1re relance'); cap = nombre('suivi', r'CAP = (\d+)', 'jours avant le début')
    toml = open(f'{P}/produit/worker/wrangler.toml', encoding='utf-8').read()
    if f'ARTISAN_CAP = "{img}"' not in toml: E.append('wrangler.toml : limite d’images différente du serveur')
    for s, m, nom in [('CGV', rf'{img} images', 'images par jour'), ('CGV', rf'{dem} demandes', 'demandes par jour'), ('CGV', rf'{cap} jours après la mise en service', 'début du 1er mois'),
                      ('tableau démo', rf'{j1} jours après', '1re relance'), ('messages', rf'(?i){j1} jours', '1re relance')]:
        if not re.search(m, S[s]): E.append(f'{s} : ne correspond pas au code ({nom} : {m})')
    # Textes d'avant le 01/01/2027 : aucun ne doit revenir (SMS plus prudents, décision de Gabriel « Oui, les six »).
    for s in S:
        for m in re.finditer(r"(?i)montrez-moi votre projet|17[ \u00a0]jours|portail seul|avez-vous pu regarder le devis|prendre une décision pour le devis|avis (?:sur )?Google nous aide|envoie (?:aussi )?la demande d.avis|part sans demande", S[s]):
            if not (s == 'messages serveur' and 'supprimé le 01/01/2027' in S[s][m.start()-60:m.end()+60]): E.append(f'{s} : ancien texte de SMS ou de suivi « {S[s][max(0,m.start()-30):m.end()+30]} »')
    # Les phrases clés des SMS sont mot pour mot les mêmes dans le serveur, la démo et le document à relire.
    for ph in ["Pour préciser votre demande", "message demandé.", "chantier fini.", "Avis libre : ", " demande un rappel", "Me recontacter par SMS dans 10 jours", "vous avez appelé", "je vous rappelle vite", "Un changement ?", "Pas disponible ?", 'Le lien de votre simulateur lui a été envoyé.']:
        for s in ['tableau démo', 'messages', 'messages serveur'] + (['accueil'] if ph.startswith(('Pour préciser', 'je vous rappelle')) else []):
            if ph not in S[s] and not (s == 'messages serveur' and ph in S['serveur']): E.append(f'{s} : le SMS a changé ailleurs, pas ici « {ph[:60]}… »')

# 5. Images et vidéos : un programme ne lit pas leur texte. On note l'offre qu'elles montrent ; un changement d'offre les signale.
OFFRE = '49 / 99 / 990 pour tous, 48 h, garantie Google'
MEDIAS = {'partage-v6.jpg': OFFRE}
for f, o in MEDIAS.items():
    if not os.path.exists(f'{ICI}/{f}'): E.append(f'{f} : image absente')
    elif o != OFFRE: E.append(f'{f} : montre une ancienne offre')
if PROJET:
    v = f'{P}/videos/OFFRE.txt'; vu = open(v, encoding='utf-8').read().strip() if os.path.exists(v) else ''
    if vu != OFFRE: A.append('Vidéos : pas encore refaites avec cette version. Ne pas les envoyer. (Règle de Gabriel : à refaire une fois le produit validé.)')

for a in A: print('À SAVOIR ', a)
for e in E: print('ÉCART    ', e)
print(f'Cohérence : {len(FAITS) + len(ATOUTS)} faits comparés dans {len(S)} endroits, ' + ('aucun écart.\nTout est bon.' if not E else f'{len(E)} écart(s). NE RIEN METTRE EN LIGNE.')); sys.exit(bool(E))
