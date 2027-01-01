// L'œil de la machine : ce que Gabriel a vu et que nos contrôles ne regardaient pas (01/01/2027).
// 1 textes et mots abandonnés (outils/choix.json), 2 choix d'affichage verrouillés (même fichier), 3 textes décentrés dans leur bouton,
// 4 identifiants en double, 5 élisions cassées, 6 mêmes fichiers communs et même icône sur toutes les pages.
// Usage : node outils/regard.js <url de base>
const {chromium,devices}=require('playwright');const base=(process.argv[2]||'http://localhost:8811/').replace(/\/?$/,'/'),X=require(process.env.CHOIX||'./choix.json');
const PAGES=['','simulateur/','simulateur/tableau-de-bord/','guide-google/','a-propos/','mentions/','espace/','simulateur/affiche/'];
const E={telephone:{...devices['iPhone 13'],deviceScaleFactor:1},ordinateur:{viewport:{width:1366,height:768}}};
let ko=0;const ok=(c,m)=>{if(!c)ko++;console.log((c?'OK   ':'ÉCHEC ')+m)},communs={};
async function page(b,nom,u){const c=await b.newContext({...E[nom],reducedMotion:'reduce'}),p=await c.newPage(),ou=nom+' /'+u;try{const r=await p.goto(base+u,{waitUntil:'load'});if(r.status()!==200)throw Error('répond '+r.status());await p.waitForTimeout(700);
 const etats=[['',null]];if(u==='simulateur/')etats.push([' après Essayer','#go']);if(/tableau-de-bord/.test(u))for(const t of await p.$$eval('.tabs button',e=>e.map(x=>x.dataset.t)))etats.push([' onglet '+t,`.tabs button[data-t=${t}]`]);
 for(const[e,clic]of etats){if(clic){await p.locator(clic).first().evaluate(x=>x.click());if(clic==='#go')await p.waitForFunction(()=>{const e=document.querySelector('#tot');return e&&e.offsetHeight>0&&/\d/.test(e.textContent)},null,{timeout:9000});await p.waitForTimeout(clic==='#go'?1500:350)}
  const f=await p.evaluate(({X,nom,u,e})=>{const o=[],vu=x=>{const r=x.getBoundingClientRect();return r.width>1&&r.height>1&&getComputedStyle(x).visibility!=='hidden'};
   // textContent et non innerText : une question fermée compte aussi
   const d=document.body.cloneNode(true);d.querySelectorAll('script,style').forEach(s=>s.remove());const t=d.textContent.replace(/[\s\u00a0\u202f]+/g,' ').replace(/’/g,"'");
   for(const a of X.abandonnes){const m=t.match(new RegExp(a.mot,'i'));if(m&&!(a.sauf||[]).includes(u))o.push(`${a.id}, abandonné le ${a.date} : « ${t.slice(Math.max(0,m.index-20),m.index+m[0].length+25)} »`)}
   const el=t.match(/(?:^|[ («])(?:[ldnsjmtc]|qu)'(?=[bcdfgjklmnpqrstvwxz][a-zéèê]{2,})[a-zéèê]+/i);if(el)o.push('élision cassée : « '+el[0].trim()+' »');
   const I={};document.querySelectorAll('[id]').forEach(x=>I[x.id]=(I[x.id]||0)+1);const db=Object.keys(I).filter(k=>I[k]>1);if(db.length)o.push('identifiant en double : '+db.join(', '));
   const encre=x=>{const r=document.createRange();r.selectNodeContents(x);return r.getBoundingClientRect()};
   document.querySelectorAll('button,a,.chip,.tag,summary,strong,b').forEach(x=>{if(!vu(x)||x.children.length||!x.textContent.trim())return;const s=getComputedStyle(x),bord=parseFloat(s.borderLeftWidth)>0||s.backgroundColor!=='rgba(0, 0, 0, 0)';if(!bord||s.display==='inline'||s.textAlign!=='center'&&!/center/.test(s.justifyContent))return;const r=x.getBoundingClientRect(),q=encre(x),h=(q.left-r.left)-(r.right-q.right),v=(q.top-r.top)-(r.bottom-q.bottom);if(Math.abs(h)>4||Math.abs(v)>6)o.push(`décentré de ${Math.round(Math.abs(h)/2)} px en largeur, ${Math.round(Math.abs(v)/2)} px en hauteur : « ${x.textContent.trim().slice(0,30)} »`)});
   for(const c of X.affichage){if(c.page!==u||c.ecran&&c.ecran!==nom||c.etat!==undefined&&c.etat!==e)continue;const x=[...document.querySelectorAll(c.sel)].find(vu);if(!x){if(!c.facultatif)o.push(`${c.id} : ${c.sel} introuvable`);continue}const s=getComputedStyle(x);
    for(const[k,v]of Object.entries(c.style||{}))if(!new RegExp(v).test(s[k]))o.push(`${c.id}, ${c.quoi} : ${k} vaut « ${s[k].slice(0,40)} », attendu ${v}`);
    if(c.centre){const z=x.closest(c.centre).getBoundingClientRect(),q=encre(x),m=Math.round(((q.left-z.left)-(z.right-q.right))/2);if(Math.abs(m)>3)o.push(`${c.id}, ${c.quoi} : décalé de ${Math.abs(m)} px ${m<0?'à gauche':'à droite'} du milieu`)}
    if(c.nombre&&document.querySelectorAll(c.sel).length<c.nombre)o.push(`${c.id}, ${c.quoi} : ${document.querySelectorAll(c.sel).length} au lieu de ${c.nombre}`)}
   return o},{X,nom,u,e});
  ok(!f.length,`regard, ${ou}${e}`+(f.length?' → '+f.join(' | '):''))}
 if(nom==='telephone')for(const h of await p.$$eval('script[src],link[rel~=icon],link[rel=stylesheet]',L=>L.map(x=>x.src||x.href))){const z=new URL(h);if(/\/(glissade\.js|polices[\w-]*\.css|favicon[\w-]*\.png)$/.test(z.pathname)){const k=z.pathname.split('/').pop().replace(/-v\d+/,'');(communs[k]=communs[k]||{})[z.pathname.split('/').pop()+z.search]=u||'accueil'}}
}catch(x){ok(false,`regard, ${ou} : ${x.message.split('\n')[0]}`)}await c.close()}
(async()=>{const b=await chromium.launch(),L=Object.keys(E).flatMap(n=>PAGES.map(u=>[n,u]));await Promise.all([0,1,2,3].map(async()=>{let x;while(x=L.shift())await page(b,...x)}));
 // gestes qui cassaient la mise en page sans qu'aucune capture au repos ne le montre (01/01, relecteurs neufs)
 {const nom='telephone',c=await b.newContext({...E[nom],reducedMotion:'reduce'}),p=await c.newPage();try{await p.goto(base+'simulateur/',{waitUntil:'load'});await p.waitForTimeout(500);await p.locator('#go').evaluate(x=>x.click());await p.waitForFunction(()=>{const e=document.querySelector('#tot');return e&&e.offsetHeight>0},null,{timeout:9000});
  await p.locator('#prods button[data-d="1"]').first().evaluate(x=>x.click());await p.waitForTimeout(600);const t=await p.evaluate(()=>{const e=document.querySelector('#toast'),b=document.querySelector('.demob').getBoundingClientRect(),r=e.getBoundingClientRect();return{on:e.classList.contains('on'),haut:Math.round(r.top),bas:Math.round(Math.max(0,b.bottom))}});
  ok(t.on&&t.haut>=t.bas,`regard, message après « + » sous le bandeau du haut (${t.haut} px, bandeau jusqu’à ${t.bas} px)`);
  const n=await p.evaluate(()=>{const L=[...document.querySelectorAll('#prods input[type=checkbox]')].filter(x=>x.checked);L.forEach(x=>x.click());return L.length});await p.waitForTimeout(900);
  const q=await p.evaluate(()=>{const[t,g]=['#cbar span','#cbgo'].map(s=>document.querySelector(s).getBoundingClientRect());return{t:[t.left,t.right,t.top,t.bottom].map(Math.round),g:[g.left,g.right,g.top,g.bottom].map(Math.round)}});
  ok(n>0&&q.g[0]>=q.t[1]-1&&q.g[2]<q.t[3]&&q.g[3]>q.t[2],'regard, barre du bas sans produit : texte à gauche, bouton à droite, même ligne '+JSON.stringify(q))}catch(x){ok(false,'regard, gestes du simulateur : '+x.message.split('\n')[0])}await c.close()}
 // R005 : chaque exemple parle de ce qu'il montre, titre et bouton, et la maison retrouve ses mots
 {const c=await b.newContext({...E.telephone,reducedMotion:'reduce'}),p=await c.newPage();try{await p.goto(base+'simulateur/',{waitUntil:'load'});await p.waitForTimeout(500);for(const[i,h,g]of[[1,/votre portail/,/ce portail/],[2,/vos fenêtres/,/cet appartement/],[0,/votre maison/,/cette maison/]]){await p.locator(`#ex [data-i="${i}"]`).click();await p.waitForTimeout(900);const[t,x]=await p.evaluate(()=>['#st1 h1','#go'].map(s=>document.querySelector(s).textContent));ok(h.test(t)&&g.test(x),`regard, mots de l’exemple ${i+1} : « ${t} », « ${x} »`)}}catch(x){ok(false,'regard, mots des exemples : '+x.message.split('\n')[0])}await c.close()}
 for(const[k,v]of Object.entries(communs))ok(Object.keys(v).length===1,`regard, ${k} : même version partout`+(Object.keys(v).length>1?' → '+JSON.stringify(v):''));await b.close();process.exit(ko?1:0)})();
