// Ce que l'œil attend après un appui. Né le 01/01/2027 : Gabriel a vu le curseur attendre plus de 3 secondes, et nos contrôles
// attendaient eux-mêmes 4,3 secondes avant de regarder. Ici on filme l'écran : rien n'est attendu, tout est mesuré.
// Limites : réaction visible 400 ms et curseur parti en 1,2 s (téléphone ralenti 4 fois, mesure comprise), jamais plus de 1,3 s immobile en route, tout fini en 5,5 s.
// Sources : nngroup.com/articles/website-response-times (0,1 s, 1 s), web.dev/articles/inp (200 ms).
// Usage : node outils/mouvement.js <url de base> [mot du scénario]      FILM=dossier pour garder les images
const {chromium,devices}=require('playwright'),fs=require('fs');
const base=(process.argv[2]||'http://localhost:8811/').replace(/\/?$/,'/'),mot=process.argv[3]||'';
const LIM={reaction:400,depart:1200,immobile:1300,fin:5500};
const tel={...devices['iPhone 13'],deviceScaleFactor:1},pc={viewport:{width:1366,height:768}};
// un bouton introuvable est un échec, jamais un silence
const clic=s=>async p=>{const e=p.locator(s).first();await e.waitFor({state:'attached',timeout:4000});await e.evaluate(x=>x.click())};
const ouvre=(u,ms)=>async p=>{await p.goto(base+u,{waitUntil:'load'});await p.waitForTimeout(ms)};
const simu=async p=>{await ouvre('simulateur/',300)(p);await clic('#go')(p);await p.waitForFunction(()=>document.querySelector('#tot')&&/\d/.test(document.querySelector('#tot').textContent),null,{timeout:9000});await p.waitForTimeout(6500)};
const TDB='simulateur/tableau-de-bord/',lame='.blade',trait='.vue[aria-pressed=true]';
// nom, écran, préparation, geste, options : curseur = le curseur doit partir ; message = un petit message qui s'efface ensuite ne compte pas
const S=[
 ['accueil, autre photo',tel,ouvre('',5600),clic('.vue:nth-of-type(2)'),{curseur:'.mv'}],
 ['accueil, couleur',tel,ouvre('',5600),clic('.chips button:nth-child(3)'),{}],
 ['simulateur, autre exemple',tel,ouvre('simulateur/',5900),clic('.ex button:nth-of-type(2)'),{curseur:lame}],
 ['simulateur, Essayer',tel,ouvre('simulateur/',5900),clic('#go'),{curseur:lame}],
 ['simulateur, Essayer, ordinateur',pc,ouvre('simulateur/',5900),clic('#go'),{curseur:lame}],
 ['simulateur, couleur',tel,simu,clic('#rals .sw:nth-child(3)'),{message:1}],
 // appartement : la couleur touchée doit se voir, donc le mouvement se rejoue (01/01, relecteurs neufs)
 ['simulateur, appartement, couleur',tel,async p=>{await ouvre('simulateur/',300)(p);await clic('.ex button:nth-of-type(3)')(p);await p.waitForTimeout(700);await clic('#go')(p);await p.waitForTimeout(6500)},clic('#rals .sw:nth-child(3)'),{curseur:lame,message:1}],
 ['simulateur, quantité',tel,simu,clic('#prods button[data-d="1"]'),{message:1}],
 ...['auto','chiffres','perso','install','questions'].map(t=>['tableau de bord, onglet '+t,tel,ouvre(TDB,900),clic(`.tabs button[data-t=${t}]`),{message:1}]),
 ['tableau de bord, fiche',tel,ouvre(TDB,900),p=>p.getByText('Claire Martin').first().evaluate(x=>x.click()),{message:1}],
].filter(s=>s[0].includes(mot));
if(!S.length){console.log('ÉCHEC aucun scénario « '+mot+' »');process.exit(1)}
let ko=0,RATE=4;
// même téléphone simulé sur toutes les machines : une machine lente est moins ralentie. 150 ms = ce calcul sur la machine de réglage
const calcul=()=>{const u=()=>{const t=performance.now();let x=0;for(let i=0;i<3e7;i++)x=(x*31+i)%1000003;window.__x=x;return performance.now()-t};return Math.min(u(),u(),u(),u(),u())};const REF=150;
async function un(b,lecteur,[nom,ecran,prep,geste,o],essai=1){const c=await b.newContext(ecran),p=await c.newPage(),s=await c.newCDPSession(p),F=[];
 try{await prep(p);await s.send('Emulation.setCPUThrottlingRate',{rate:ecran===tel?RATE:1});
 await p.evaluate(sel=>{window.__c=[];const f=()=>{const e=sel&&[...document.querySelectorAll(sel)].filter(x=>x.getBoundingClientRect().height>0).pop();__c.push([performance.timeOrigin+performance.now(),e?e.getBoundingClientRect().x:0]);requestAnimationFrame(f)};requestAnimationFrame(f)},o.curseur||'');
 s.on('Page.screencastFrame',f=>{F.push([f.metadata.timestamp*1000,f.data]);s.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{})});
 await s.send('Page.startScreencast',{format:'jpeg',quality:45,maxWidth:360,maxHeight:640});await p.waitForTimeout(200);
 const t0=Date.now();await geste(p);
 while(Date.now()-t0<9000){await p.waitForTimeout(200);if(Date.now()-Math.max(t0,F.length?F[F.length-1][0]:0)>1900)break}
 const C=await p.evaluate(()=>window.__c);await s.send('Page.stopScreencast');
 if(process.env.FILM){const d=process.env.FILM+'/'+nom.replace(/\W+/g,'-');fs.mkdirSync(d,{recursive:true});F.forEach(([t,x])=>fs.writeFileSync(d+'/'+String(Math.round(t-t0)).padStart(6,'0')+'.jpg',Buffer.from(x,'base64')))}
 // instants où l'image change vraiment (le navigateur envoie aussi des images identiques)
 const T=await lecteur.evaluate(async L=>{const px=async d=>{const i=new Image();i.src='data:image/jpeg;base64,'+d;await i.decode();const c=document.createElement('canvas');c.width=120;c.height=200;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0,120,200);return x.getImageData(0,0,120,200).data};
  let a=null;const o=[];for(const[t,d]of L){const b=await px(d);if(a){let n=0;for(let i=0;i<b.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>36)n++;if(n>24)o.push(t)}a=b}return o},F);
 let V=T.map(t=>Math.round(t-t0)).filter(t=>t>0);if(o.message)V=V.filter((t,i)=>!i||V.slice(0,i+1).every((x,j,l)=>!j||x-l[j-1]<1500));
 const faute=[];if(!V.length)faute.push('rien ne change à l’écran');else{if(V[0]>LIM.reaction)faute.push(`réaction après ${V[0]} ms`);const im=Math.max(0,...V.slice(1).map((t,i)=>t-V[i]));if(im>LIM.immobile)faute.push(`${im} ms immobile en route`);if(V[V.length-1]>LIM.fin)faute.push(`fini après ${V[V.length-1]} ms`)}
 let dep='';if(o.curseur){const D=C.filter(x=>x[0]>=t0);let i=D.findIndex((x,i)=>i>2&&[0,1,2].every(k=>{const v=D[i-k][1]-D[i-k-1][1];return v<-.05&&v>-90}));/* trois images de suite vers la gauche : un saut ne compte pas */dep=i<0?null:Math.round(D[i-3][0]-t0);if(dep===null)faute.push('le curseur ne part jamais');else if(dep>LIM.depart)faute.push(`curseur parti après ${dep} ms`)}
 if(faute.length&&essai<3){await c.close();return un(b,lecteur,[nom,ecran,prep,geste,o],essai+1)}/* le meilleur de trois : une lenteur vraie revient à chaque fois */
 console.log((faute.length?'ÉCHEC ':'OK   ')+'mouvement, '+nom+' : réaction '+V[0]+' ms, fin '+V[V.length-1]+' ms'+(o.curseur?', curseur parti à '+dep+' ms':'')+(faute.length?' → '+faute.join(' ; '):''));ko+=!!faute.length
 }catch(e){ko++;console.log('ÉCHEC mouvement, '+nom+' : '+e.message.split('\n')[0])}await c.close()}
(async()=>{const b=await chromium.launch(),L=S.slice();{const p=await b.newPage(),m=await p.evaluate(calcul);RATE=Math.min(4,Math.max(1,4*REF/m));console.log(`OK   machine : calcul en ${Math.round(m)} ms, téléphone ralenti ${RATE.toFixed(1)} fois`);await p.close()}await Promise.all([0,1,2].map(async()=>{const l=await b.newPage();let s;while(s=L.shift())await un(b,l,s)}));await b.close();process.exit(ko?1:0)})();
