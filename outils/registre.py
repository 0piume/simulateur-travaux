"""Le registre des défauts vus par Gabriel ne se perd plus : chaque ligne a un contrôle qui existe vraiment, ou une question pour l'œil.
Lit produit/registre.csv dans le dossier du projet. Absent (autre machine) : dit qu'il n'a pas été lu, sans bloquer."""
import csv,os,sys
R=os.environ.get('REGISTRE','/mnt/project-files/produit/registre.csv');ici=os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(R):print('ATTENTION registre non lu :',R);sys.exit(0)
ko=0;L=list(csv.DictReader(open(R,encoding='utf-8'),delimiter=';'));vus=set()
for l in L:
    i=l['id'];c=(l['controle'] or '').strip();faute=''
    if i in vus:faute='numéro en double'
    vus.add(i)
    if l.get('etat') not in('corrigé','ouvert','écarté'):faute='état manquant (corrigé, ouvert ou écarté)'
    if c and c!='objet disparu':
        for x in c.split(' + '):
            f,_,mot=x.partition(' : ');p=os.path.join(ici,f)
            if not os.path.exists(p) or mot not in open(p,encoding='utf-8').read():faute=f'contrôle introuvable : {x}'
    elif not c and (l['oeil'] or '') not in set('12345678'):faute='ni contrôle, ni question pour l’œil'
    if faute:ko+=1;print('ÉCHEC registre,',i,':',faute)
n=sum(bool(l['controle']) and l['controle']!='objet disparu' for l in L)
print(f"OK   registre : {len(L)} défauts, {n} avec contrôle, {sum(not l['controle'] for l in L)} pour l'œil, {sum(l['etat']=='ouvert' for l in L)} ouverts");sys.exit(ko>0)
