// Contrôle automatique de tout le parcours. OBLIGATOIRE avant chaque mise en ligne et chaque envoi.
// Usage : node outils/verifier.js <url de base> [nom-court]
//   ex.  node outils/verifier.js http://localhost:8811/
//        node outils/verifier.js https://pratikia.fr/ duval
// Sortie : liste des contrôles, code 1 au moindre problème (ne rien envoyer dans ce cas).
const {chromium}=require('playwright');const _details=require('./details.js'),details=(p,n)=>_details(p,n,ok);
const base0=(process.argv[2]||'http://localhost:8811/').replace(/\/?$/,'/');
const slug=process.argv[3]||'simulateur'; /* la démo est dans /simulateur/ */const base=base0+(slug?slug.replace(/\/?$/,'/'):'');
const host=new URL(base0).host;
const INTERDIT=[/(?<![\d,.])(?<!\d[\s\u00a0\u202f])[68]90?[\s\u00a0\u202f]?€/,/claude\.ai/i,/un mois offert/i,/premier mois offert/i,/premier mois payant/i,/mois offert[\s\u00a0]*(?:\.|<)/i,/5 entreprises/i,/lorem/i,/IA signalée/i,/créée par IA/i,/15 minutes après/i,/s’il l’a accepté/i,/Facultatif : à la fin du chantier/i,/undefined/,/NaN/,/\[object /];
let ko=0;const ok=(c,m)=>{console.log((c?'OK   ':'ÉCHEC ')+m);if(!c)ko++};


// Voile sombre : un élément positionné, semi-transparent, qui couvre une grande partie de l'écran (bug de l'étiquette étirée du 21/12).
const voiles=async p=>p.evaluate(()=>{const o=[],vw=innerWidth,vh=innerHeight;for(const e of document.querySelectorAll('body *')){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)continue;if(c.position!=='absolute'&&c.position!=='fixed')continue;const m=c.backgroundColor.match(/rgba\(([^)]+)\)/);if(!m)continue;const a=+m[1].split(',')[3];const r=e.getBoundingClientRect();const ar=Math.max(0,Math.min(r.right,vw)-Math.max(r.left,0))*Math.max(0,Math.min(r.bottom,vh)-Math.max(r.top,0));if(a>.04&&a<.97&&ar>vw*vh*.08)o.push(e.tagName+'.'+e.className)}return o});
async function page(b,w,url,fn,nomAttendu=true){
  const pc=w>=1000;const c=await b.newContext({viewport:{width:w,height:pc?768:800},hasTouch:!pc,permissions:['clipboard-read','clipboard-write']});const p=await c.newPage();
  const err=[];p.on('pageerror',e=>err.push('JS: '+e.message));p.on('dialog',d=>{err.push('fenêtre: '+d.message());d.dismiss()});
  p.on('request',r=>{const u=new URL(r.url());if(/^https?:/.test(u.protocol)&&u.host!==host)err.push('appel extérieur: '+u.host)});
  p.on('response',r=>{if(r.status()>=400)err.push(r.status()+' '+r.url())});
  const res=await p.goto(url+(url.includes('?')?'&':'?')+'v='+Date.now());ok(res&&res.status()===200,`${w}px ${url} répond 200`);
  await p.waitForTimeout(600);
  // la vraie police des titres est utilisée, pas celle de secours (23/12 : une feuille mal déclarée la faisait disparaître sans aucune erreur)
  ok(await p.evaluate(()=>![...document.querySelectorAll('h1')].some(h=>/^"?Archivo/.test(getComputedStyle(h).fontFamily))||[...document.fonts].some(f=>/Archivo/.test(f.family)&&f.status==='loaded')),`${w}px ${url} police des titres chargée`);
  const txt=await p.evaluate(()=>document.body.innerText);for(const r of INTERDIT)ok(!r.test(txt),`${w}px ${url} sans « ${r.source} »`);
  if(slug&&nomAttendu){const nm=process.env.NOM;if(nm)ok((txt+await p.content()).toUpperCase().includes(nm.toUpperCase()),`${w}px ${url} affiche « ${nm} »`)}
  const ov=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(ov<=1,`${w}px ${url} pas de débordement horizontal (${ov}px)`);
  await details(p,`${w}px ${url}`);for(const s of await p.$$('details:not([open]) > summary'))if(await s.isVisible())await s.click();await details(p,`${w}px ${url} questions ouvertes`);
  if(/tableau-de-bord/.test(url))for(const t of await p.$$('.tabs button')){await t.click();await p.waitForTimeout(150);await p.evaluate(()=>document.querySelectorAll('section:not([hidden]) details').forEach(d=>d.open=true));await details(p,`${w}px onglet ${await t.getAttribute('data-t')}`)}
  if(/tableau-de-bord/.test(url)){await p.click('.tabs button');await p.waitForTimeout(150)}
  await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=false));
  try{await fn(p)}catch(e){ok(false,`${w}px ${url} : ${e.message.split('\n')[0]}`)}
  ok(err.length===0,`${w}px ${url} sans erreur${err.length?' : '+[...new Set(err)].slice(0,5).join(' | '):''}`);await c.close()}

async function glisser(p,sel,prop){const e=await p.$(sel);await e.scrollIntoViewIfNeeded();const r=await e.boundingBox();
  await p.mouse.move(r.x+r.width/2,r.y+r.height/2);await p.mouse.down();await p.mouse.move(r.x+r.width*.2,r.y+r.height/2,{steps:6});await p.mouse.up();
  const v=parseFloat(await p.evaluate(([s,pr])=>getComputedStyle(document.querySelector(s)).getPropertyValue(pr),[sel,prop]));
  ok(Math.abs(v-20)<3,`comparateur ${sel} se déplace au doigt (${v}%)`)}
async function visible(p,sel,nom,minH=40){const e=await p.$(sel);const r=e&&await e.boundingBox();
  ok(!!r&&r.height>=minH&&r.y>=0,`${nom} visible et assez grand (${r?Math.round(r.height):0}px)`)}

(async()=>{const b=await chromium.launch();
// le bouton d'essai se voit sans défiler, petits écrans et téléphone couché compris
if((process.env.LARGEURS||'390').includes('390'))for(const[w,h]of[[320,568],[360,640],[375,553],[390,664],[393,659],[412,660],[412,732],[568,320],[667,375],[844,390]]){const p=await b.newPage({viewport:{width:w,height:h}});await p.goto(base);await p.waitForTimeout(400);const y=await p.$eval('#go',e=>e.getBoundingClientRect().bottom);ok(y<=h,`${w}x${h} bouton d'essai visible sans défiler (${Math.round(y)})`);await p.goto(new URL('/',base).href);await p.waitForTimeout(300);const z=await p.$eval('.btns .btn',e=>e.getBoundingClientRect().bottom);ok(z<=h,`${w}x${h} accueil, bouton visible sans défiler (${Math.round(z)})`);await p.close()}
for(const w of (process.env.LARGEURS||'360,390,1366').split(',').map(Number)){ // téléphone et ordinateur
  // 1. Simulateur client
  await page(b,w,base,async p=>{
    await p.click('#go');await p.waitForTimeout(4300);
    await details(p,`${w}px simulateur après l’image`);await glisser(p,'#stage','--cut');
    const t0=await p.textContent('#tot');const plus=await p.$$('#prods button[data-d="1"]');await plus[0].click();await p.waitForTimeout(700);
    ok(t0!==await p.textContent('#tot'),'le prix change avec les quantités');
    const sw=await p.$$('#rals .sw');if(sw[1]){await sw[1].click();ok(await sw[1].getAttribute('aria-pressed')==='true','choix du coloris')}
    await p.fill('#nom','Test Contrôle');await p.fill('#tel','0600000000');await p.fill('#mail','test@exemple.fr');await p.fill('#cp','75011');await p.check('#rg');
    await p.click('#f [type=submit]');await p.waitForTimeout(1200);ok(await p.isVisible('.done'),'la demande s\'envoie (« C\'est noté »)');
    await p.click('#seePro');await p.waitForURL(/tableau-de-bord/,{timeout:5000});ok(true,'« Voir ce que reçoit l\'artisan » ouvre le tableau de bord');
  });
  // 2. Tableau de bord
  await page(b,w,base+'tableau-de-bord/',async p=>{
    for(const t of await p.$$('.tabs button')){const n=(await t.innerText()).split('\n')[0];await t.click();await p.waitForTimeout(250);
      const sel=String(await t.getAttribute('aria-current')==='page');const id=await t.getAttribute('data-t');
      const vis=await p.evaluate(i=>{const e=document.getElementById(i);return !!e&&e.offsetHeight>0},id);ok(sel==='true'&&vis,`onglet « ${n} » s'ouvre`)}
    await p.click('.tabs button[data-t=demandes]');await p.waitForTimeout(250);
    await p.getByText('Claire Martin').first().click();await p.waitForTimeout(800);
    const vrais=(require('fs').readFileSync(__dirname+'/../espace/index.html','utf8').match(/const LAB=\{([^}]+)\}/)[1].match(/'([^']+)'/g)||[]).map(x=>x.slice(1,-1));
    const etats=await p.$$eval('#seg button',e=>e.map(x=>x.dataset.s));ok(JSON.stringify(etats)===JSON.stringify(vrais),'fiche : mêmes étapes dans la démo et dans le vrai tableau de bord');
    const faux=[];for(const s of etats.filter(x=>!['Nouvelle','Sans suite'].includes(x))){await p.click(`#seg [data-s="${s}"]`);const d=/Fait|Aujourd|^Le /.test(await p.$$eval('#sH li',l=>l.find(x=>/votre devis/.test(x.textContent)).querySelector('small').textContent)),v=!['Rappelé','Visite prévue'].includes(s);if(d!==v)faux.push(s)}ok(!faux.length,'fiche : le devis n’est noté « Fait » qu’une fois envoyé'+(faux.length?' : '+faux:''));
    await visible(p,'#close','bouton Retour de la fiche');await details(p,`${w}px fiche`);await p.evaluate(()=>document.getElementById('toast').classList.remove('on')); /* le bouton « Annuler » reste 8 s et peut couvrir le milieu de la photo */await glisser(p,'#ba','--cut');
    await p.click('#close');await p.waitForTimeout(700);ok(await p.evaluate(()=>!document.querySelector('.sheet.open')),'Retour ferme la fiche');
  });
  // curseur (31/12) : tout à gauche, puis au milieu, sur les trois exemples et après « Voir »
  await page(b,w,base,async p=>{for(let i=0;i<3;i++){if(i)await p.locator('.ex button').nth(i).click();for(const k of [0,1]){if(k){if(i<2)break;await p.click('#go')}const r=await p.evaluate(d=>new Promise(ok=>{let m=100;const t=Date.now(),f=()=>{const c=parseFloat(document.getElementById('stage').getAttribute('aria-valuenow'));const x=new DOMMatrix(getComputedStyle(document.querySelector('.tagb')).transform),o=getComputedStyle(document.querySelector('.tagb')).opacity;m=Math.min(m,+o);Date.now()-t<d?requestAnimationFrame(f):ok([m,c])};f()}),k?8500:5500);ok(r[0]<.2&&r[1]===50,`curseur, exemple ${i+1}${k?' après « Voir »':''} : photo entière, puis milieu (${r})`)}}});
  // accueil (31/12) : chaque photo part de tout à droite, va tout à gauche, finit au milieu, puis la suivante arrive
  await page(b,w,base0,async p=>{await p.evaluate(()=>scrollTo(0,0));await p.reload();await p.evaluate(()=>scrollTo(0,0));const r=await p.evaluate(()=>new Promise(ok=>{const L=[],t=Date.now(),f=()=>{const x=document.querySelector('.dia.on:not([data-vu])')||document.querySelector('.dia.on'),E=[...document.querySelectorAll('.dia.on')],k=[...document.querySelectorAll('.vue')].findIndex(v=>v.getAttribute('aria-pressed')==='true'),c=E.length===1?new DOMMatrix(getComputedStyle(E[0].querySelector('.mv')).transform).m41/E[0].clientWidth*100:null;if(c!==null)L.push([k,Math.round(c)]);Date.now()-t<15500?setTimeout(f,60):ok(L)};f()}));for(const k of [0,1]){const c=r.filter(x=>x[0]===k).map(x=>x[1]),z=c.indexOf(0);ok(c[0]>95&&z>0&&c.slice(z).every(x=>x<=50)&&c[c.length-1]===50,`accueil, photo ${k+1} : droite, gauche, milieu`)}ok(r.some(x=>x[0]===1),'accueil : la photo suivante arrive seule');const im=await p.$eval('#ba',e=>e.clientWidth/e.clientHeight);ok(Math.abs(im-1.5)<.02,'accueil : photo entière, pas coupée')},false);
  // messages : le filtre montre seulement ce qu'il dit, et la pastille est sous le bon bouton
  await page(b,w,base+'tableau-de-bord/',async p=>{await p.click('.tabs [data-t=auto]');for(const [f,x] of [['artisan','.msg.artisan'],['client','.msg.client'],['hor','#hor'],['','.msg']]){await p.click(`#fil [data-f="${f}"]`);await p.waitForTimeout(450);ok(await p.evaluate(([f,x])=>{const v=e=>e.offsetHeight>0,M=[...document.querySelectorAll('.msg,#hor')].filter(v),g=document.querySelector('#fil .gl').getBoundingClientRect(),b=document.querySelector(`#fil [data-f="${f}"]`).getBoundingClientRect();return M.length>0&&(f===''||M.every(e=>e.matches(x)))&&Math.abs(g.left-b.left)<1.5&&Math.abs(g.width-b.width)<1.5},[f,x]),`messages, filtre « ${f||'tout'} »`)}});
  // 3. Mise en place guidée (choix du 21/12 : guidé seul, aucune demande d'accès)
  await page(b,w,base+'tableau-de-bord/',async p=>{
    await p.click('.tabs button[data-t=install]');await p.waitForTimeout(300);const t=await p.textContent('#install');
    ok(!/Accorder|acceptez mon accès|accès gestionnaire/i.test(t)&&!!(await p.$('#install a[href="../../guide-google/"]')),'mise en place : guide Google, aucune demande d\'accès');
    const qr=await p.$('#install a[href="../qr.png"]');ok(!!qr,'mise en place : QR code téléchargeable');
  });
  await page(b,w,base0,async p=>{ok(await p.isVisible('a[href="simulateur/"]'),'accueil Pratikia : lien vers la démo');ok((await p.textContent('body')).includes('Pratikia'),'accueil Pratikia : nom affiché');
      const tg=await p.$$eval('.ba .tag',e=>e.map(x=>x.getBoundingClientRect().bottom-document.getElementById('ba').getBoundingClientRect().top));ok(tg.length===2&&tg.every(y=>y<45)&&!(await p.$('.ba .chips')),'photo d’accueil : étiquettes en haut, rien posé sur la maison');await p.waitForTimeout(3600);const sm=await p.evaluate(()=>{const s=document.getElementById('sms').getBoundingClientRect(),b=document.getElementById('ba').getBoundingClientRect(),t=[...document.querySelectorAll('.ba .tag')].map(e=>e.getBoundingClientRect());return{vu:getComputedStyle(document.getElementById('sms')).opacity==='1',dehors:s.top>=b.bottom,ciel:s.bottom-b.top<b.height*.24&&t.every(x=>x.right<s.left||x.left>s.right),bouton:document.querySelector('.hero .btn.dark').getBoundingClientRect().bottom+scrollY}});ok(sm.vu&&(sm.dehors||sm.ciel),'accueil : le SMS arrive, jamais sur la maison');ok(sm.bouton<=(p.viewportSize().width<700?690:760),'accueil : le bouton de la démo se voit sans défiler ('+Math.round(sm.bouton)+' px)')},false);
  await page(b,w,base0+'guide-google/',async p=>{const t=await p.textContent('body');ok(/Vous ne donnez d.accès à personne/.test(t)&&t.includes('##004#')&&t.includes('*004*')&&!t.includes('##61#')&&t.includes('votre-entreprise')&&!/pratikia\.fr\/simulateur/.test(t),'guide Google : sans accès, lien exemple, retour arrière')},false);
  await page(b,w,base0,async p=>{const n=await p.$$eval('summary',S=>S.filter(s=>[...s.childNodes].filter(x=>x.textContent.trim()).length>1).map(s=>s.textContent));ok(!n.length,'titres des questions en un seul morceau '+n.join(' | '))},false);
  await page(b,w,base0+'espace/',async p=>{const t=await p.textContent('body');const m=await p.getAttribute('meta[name=robots]','content');ok(t.includes('Ouvrez le lien de votre tableau de bord')&&/noindex/.test(m||'')&&!t.includes('undefined'),'tableau de bord réel : privé sans lien, noindex')},false);
  for(const u of ['', 'simulateur/', 'simulateur/tableau-de-bord/', 'guide-google/'])await page(b,w,base0+u,async p=>{const v=await voiles(p);ok(!v.length,'pas de voile sombre sur '+(u||'l’accueil')+(v.length?' : '+v.join(', '):''))},false);
  await page(b,w,base0,async p=>{const r=await p.$$eval('.ba .tag',t=>t.map(e=>e.getBoundingClientRect().height));ok(r.length===2&&r.every(h=>h>0&&h<50),'accueil : étiquettes de la photo à leur taille (pas de voile sombre)')},false);
  await page(b,w,base0,async p=>{ok(!/acceptez mon accès|Accorder l.accès/i.test(await p.textContent('body')),'accueil : aucune demande d\'accès')},false);
  await page(b,w,base0+'mentions/',async p=>{ok((await p.textContent('body')).includes('Hébergeur')||(await p.textContent('body')).includes('hébergeur'),'mentions légales complètes')},false);
}
await b.close();console.log(ko?`\n${ko} PROBLÈME(S) : NE RIEN METTRE EN LIGNE NI ENVOYER.`:'\nTout est bon.');process.exit(ko?1:0)})();
