// Contrôle automatique de tout le parcours. OBLIGATOIRE avant chaque mise en ligne et chaque envoi.
// Usage : node outils/verifier.js <url de base> [nom-court]
//   ex.  node outils/verifier.js http://localhost:8811/
//        node outils/verifier.js https://pratikia.pages.dev/ duval
// Sortie : liste des contrôles, code 1 au moindre problème (ne rien envoyer dans ce cas).
const {chromium}=require('playwright');
const base0=(process.argv[2]||'http://localhost:8811/').replace(/\/?$/,'/');
const slug=process.argv[3]||'simulateur'; /* la démo est dans /simulateur/ */const base=base0+(slug?slug.replace(/\/?$/,'/'):'');
const host=new URL(base0).host;
const INTERDIT=[/claude\.ai/i,/un mois offert/i,/5 entreprises/i,/lorem/i,/undefined/,/NaN/,/\[object /];
let ko=0;const ok=(c,m)=>{console.log((c?'OK   ':'ÉCHEC ')+m);if(!c)ko++};

async function page(b,w,url,fn,nomAttendu=true){
  const pc=w>=1000;const c=await b.newContext({viewport:{width:w,height:pc?768:800},hasTouch:!pc,permissions:['clipboard-read','clipboard-write']});const p=await c.newPage();
  const err=[];p.on('pageerror',e=>err.push('JS: '+e.message));p.on('dialog',d=>{err.push('fenêtre: '+d.message());d.dismiss()});
  p.on('request',r=>{const u=new URL(r.url());if(/^https?:/.test(u.protocol)&&u.host!==host)err.push('appel extérieur: '+u.host)});
  p.on('response',r=>{if(r.status()>=400)err.push(r.status()+' '+r.url())});
  const res=await p.goto(url+(url.includes('?')?'&':'?')+'v='+Date.now());ok(res&&res.status()===200,`${w}px ${url} répond 200`);
  await p.waitForTimeout(600);
  const txt=await p.evaluate(()=>document.body.innerText);for(const r of INTERDIT)ok(!r.test(txt),`${w}px ${url} sans « ${r.source} »`);
  if(slug&&nomAttendu){const nm=process.env.NOM;if(nm)ok((txt+await p.content()).toUpperCase().includes(nm.toUpperCase()),`${w}px ${url} affiche « ${nm} »`)}
  const ov=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(ov<=1,`${w}px ${url} pas de débordement horizontal (${ov}px)`);
  try{await fn(p)}catch(e){ok(false,`${w}px ${url} : ${e.message.split('\n')[0]}`)}
  ok(err.length===0,`${w}px ${url} sans erreur${err.length?' : '+[...new Set(err)].slice(0,5).join(' | '):''}`);await c.close()}

async function glisser(p,sel,prop){const e=await p.$(sel);await e.scrollIntoViewIfNeeded();const r=await e.boundingBox();
  await p.mouse.move(r.x+r.width/2,r.y+r.height/2);await p.mouse.down();await p.mouse.move(r.x+r.width*.2,r.y+r.height/2,{steps:6});await p.mouse.up();
  const v=parseFloat(await p.evaluate(([s,pr])=>getComputedStyle(document.querySelector(s)).getPropertyValue(pr),[sel,prop]));
  ok(Math.abs(v-20)<3,`comparateur ${sel} se déplace au doigt (${v}%)`)}
async function visible(p,sel,nom,minH=40){const e=await p.$(sel);const r=e&&await e.boundingBox();
  ok(!!r&&r.height>=minH&&r.y>=0,`${nom} visible et assez grand (${r?Math.round(r.height):0}px)`)}

(async()=>{const b=await chromium.launch();
for(const w of [360,390,1366]){ // téléphone et ordinateur
  // 1. Simulateur client
  await page(b,w,base,async p=>{
    await p.click('#go');await p.waitForTimeout(4300);
    await glisser(p,'#stage','--cut');
    const t0=await p.textContent('#tot');const plus=await p.$$('#prods button[data-d="1"]');await plus[0].click();await p.waitForTimeout(700);
    ok(t0!==await p.textContent('#tot'),'le prix change avec les quantités');
    const sw=await p.$$('#rals .sw');if(sw[1]){await sw[1].click();ok(await sw[1].getAttribute('aria-pressed')==='true','choix du coloris')}
    await p.fill('#nom','Test Contrôle');await p.fill('#tel','0600000000');await p.fill('#mail','test@exemple.fr');await p.fill('#cp','75011');await p.check('#rg');
    await p.click('#f [type=submit]');await p.waitForTimeout(1200);ok(await p.isVisible('.done'),'la demande s\'envoie (« C\'est noté »)');
    await p.click('#seePro');await p.waitForURL(/tableau-de-bord/,{timeout:5000});ok(true,'« Voir ce que reçoit l\'artisan » ouvre le tableau de bord');
  });
  // 2. Tableau de bord
  await page(b,w,base+'tableau-de-bord/',async p=>{
    for(const t of await p.$$('[role=tab]')){const n=(await t.innerText()).split('\n')[0];await t.click();await p.waitForTimeout(250);
      const sel=await t.getAttribute('aria-selected');const id=await t.getAttribute('data-t');
      const vis=await p.evaluate(i=>{const e=document.getElementById(i);return !!e&&e.offsetHeight>0},id);ok(sel==='true'&&vis,`onglet « ${n} » s'ouvre`)}
    await p.click('[role=tab][data-t=demandes]');await p.waitForTimeout(250);
    await p.getByText('Claire Martin').first().click();await p.waitForTimeout(800);
    await visible(p,'#close','bouton Retour de la fiche');await glisser(p,'#ba','--cut');
    await p.click('#close');await p.waitForTimeout(700);ok(await p.evaluate(()=>!document.querySelector('.sheet.open')),'Retour ferme la fiche');
  });
  // 3. Guide
  await page(b,w,base+'guide/',async p=>{
    const bt=await p.$$('[data-c]');ok(bt.length>=3,`guide : ${bt.length} boutons Copier`);
    const vrai=base.replace('http://localhost:8811/','https://pratikia.pages.dev/');
    await p.click('button[data-c=lgoogle]');await p.waitForTimeout(200);const c=await p.evaluate(()=>navigator.clipboard.readText().catch(()=>''));ok(c===vrai+'?s=google','Copier copie bien le lien Google : '+c);
    const lien=await p.textContent('#lgoogle');ok(lien.trim()===vrai+'?s=google','le lien du guide est le bon : '+lien.trim());
    const tx=await p.evaluate(()=>[...document.querySelectorAll('textarea')].map(t=>t.value).join('\n'));
    ok(tx.includes(vrai+'?s=tel')&&tx.includes(vrai+'?s=mail')&&!/\{\{|undefined/.test(tx),'messages à copier : liens par canal, rien de vide');
    ok((await p.$$eval('a[href="../envoyer/"]',a=>a.length))>0,'guide : lien vers « Envoyer mon lien »');
    const qr=await p.$('img[src*="qr.png"]');ok(!!qr&&await qr.evaluate(i=>i.complete&&i.naturalWidth>0),'QR code affiché');
  });
  await page(b,w,base+'envoyer/',async p=>{
    const vrai=base.replace('http://localhost:8811/','https://pratikia.pages.dev/');const t=await p.textContent('#t');
    ok(t.includes(vrai+'?s=tel')&&!/\{\{|undefined/.test(t),'Envoyer mon lien : message avec le bon lien');
    const nm=process.env.NOM;if(nm)ok(t.toUpperCase().includes(nm.toUpperCase()),'Envoyer mon lien : nom « '+nm+' »');
    await p.click('#sms');ok((await p.textContent('#e')).includes('10 chiffres'),'Envoyer mon lien : numéro vide refusé');
    await p.fill('#n','06 12 34 56 78');
    ok((await p.getAttribute('#mail','href')).includes(encodeURIComponent(vrai+'?s=mail')),'Envoyer mon lien : mail avec le bon lien');
  });
  await page(b,w,base0,async p=>{ok(await p.isVisible('a[href="simulateur/"]'),'accueil Pratikia : lien vers la démo');ok((await p.textContent('body')).includes('Pratikia'),'accueil Pratikia : nom affiché')},false);
  await page(b,w,base0+'mentions/',async p=>{ok((await p.textContent('body')).includes('Hébergeur')||(await p.textContent('body')).includes('hébergeur'),'mentions légales complètes')},false);
}
await b.close();console.log(ko?`\n${ko} PROBLÈME(S) : NE RIEN METTRE EN LIGNE NI ENVOYER.`:'\nTout est bon.');process.exit(ko?1:0)})();
