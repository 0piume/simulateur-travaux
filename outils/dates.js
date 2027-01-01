// Démo du tableau de bord à des dates piégées (dimanche, jours fériés, nuit) : rien d'envoyé un jour fermé, rien dans le futur.
// Usage : node outils/dates.js http://localhost:8811/
const{chromium}=require('playwright');const base=process.argv[2]||'http://localhost:8811/';let ko=0;
const MM=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'],FER=['2026-12-25','2027-01-01','2027-03-29','2027-05-01','2027-05-06','2027-05-08','2027-05-17'];
(async()=>{const b=await chromium.launch();await Promise.all(['2026-12-26T10:00','2026-12-27T10:00','2026-12-28T10:00','2027-01-05T22:00','2027-03-29T10:00','2027-05-02T10:00','2027-05-17T10:00'].map(async j=>{
  const p=await b.newPage();await p.clock.setFixedTime(new Date(j));await p.goto(base+'simulateur/tableau-de-bord/');await p.waitForTimeout(500);const now=new Date(j),ferme=d=>d.getDay()===0||FER.includes(`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`);
  for(let i=0;i<6;i++){const v=await p.locator('.lead').nth(i).evaluate(e=>e.closest('.vol').dataset.v);await p.click(`#tri [data-v=${v}]`);await p.waitForTimeout(500);await p.locator('.lead').nth(i).click();await p.waitForTimeout(250);
    const S=await p.$$eval('#sH li',L=>L.map(l=>[!!l.querySelector('.done'),l.children[1].textContent,l.querySelector('small').textContent]));
    for(const[fait,quoi,quand]of S){if(!fait||!/SMS|e-|suivi/.test(quoi))continue;const m=quand.match(/(\d+)(?:er)? (\S+?)(?:,|$)/);let d=now;if(m&&MM.includes(m[2])){d=new Date(now.getFullYear(),MM.indexOf(m[2]),+m[1],12);if(d-now>100*864e5)d.setFullYear(d.getFullYear()-1)}else if(/Hier/.test(quand))d=new Date(now-864e5);
      if(!m&&!/Hier|instant/.test(quand)||/à vous/.test(quoi)&&!m)continue;const mal=ferme(d)||d-now>864e5/2||(d===now&&/instant/.test(quand)&&(now.getHours()<8||now.getHours()>=20));if(mal){ko++;console.log(`KO   ${j} : « ${quoi} » ${quand}`)}}
    await p.evaluate(()=>document.getElementById('close').click());await p.waitForTimeout(600)}}));
await b.close();console.log(ko?ko+' ÉCHEC(S)':'\nTout est bon.');process.exit(ko?1:0)})();
