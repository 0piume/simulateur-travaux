// Page « avant / après » à joindre au devis : un PDF d'une page A4, fait dans le navigateur (rien n'est envoyé).
// Utilisé par le tableau de bord réel (espace/) et par la démo (simulateur/tableau-de-bord/).
window.pageDevis=async({n,nom,cp,projet,coloris,avant,apres,note})=>{
  const W=1240,H=1754,M=90,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  const img=u=>new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ko(new Error('image'));i.src=u});
  const [a,b]=await Promise.all([img(avant),apres&&img(apres)]);if(document.fonts)await document.fonts.ready;
  const T=(t,y,f,col,max=W-2*M,lh=44)=>{x.font=f+' "Instrument Sans",system-ui,sans-serif';while(String(t).split(' ').some(m=>x.measureText(m).width>max)&&parseInt(f.split(' ')[1])>12){f=f.replace(/ (\d+)px/,(z,s)=>` ${s-2}px`);x.font=f+' "Instrument Sans",system-ui,sans-serif'}x.fillStyle=col;let l='';for(const m of String(t).split(' ')){const e=l?l+' '+m:m;if(l&&x.measureText(e).width>max){x.fillText(l,M,y);y+=lh;l=m}else l=e}x.fillText(l,M,y);return y+lh};
  x.fillStyle='#fff';x.fillRect(0,0,W,H);x.textBaseline='top';
  let y=T(n,76,'700 44px','#13294b',W-2*M,54);y=T(`Votre projet, ${nom}`,y+4,'600 34px','#13294b',W-2*M,44);
  y=T(`${projet}.${coloris?` Coloris ${coloris}.`:''}`,y+6,'400 26px','#4a566b',W-2*M,36)+14;
  // deux photos l'une sous l'autre, entières, dans la place qui reste
  const bas=H-150,h=(bas-y-2*50)/2;
  for(const [t,i] of [['Aujourd’hui',a],...(b?[['Après, image simulée par IA',b]]:[])]){T(t,y,'600 26px','#13294b');y+=42;const k=Math.min((W-2*M)/i.naturalWidth,(h-42)/i.naturalHeight),w=i.naturalWidth*k,g=i.naturalHeight*k;x.drawImage(i,M+(W-2*M-w)/2,y,w,g);y+=g+34}
  T(note||'Image simulée par IA, non contractuelle. Les dimensions, les teintes et le prix sont ceux du devis.',H-110,'400 22px','#4a566b',W-2*M,30);
  const j=Uint8Array.from(atob(c.toDataURL('image/jpeg',.9).split(',')[1]),s=>s.charCodeAt(0));
  // PDF minimal : une page, une image
  const te=new TextEncoder(),P=[],off=[];let len=0;const add=v=>{const u=typeof v==='string'?te.encode(v):v;P.push(u);len+=u.length},obj=(i,...v)=>{off[i]=len;add(`${i} 0 obj\n`);v.forEach(add);add('\nendobj\n')};
  const s='q 595 0 0 842 0 0 cm /I Do Q';add('%PDF-1.4\n');
  obj(1,'<</Type/Catalog/Pages 2 0 R>>');obj(2,'<</Type/Pages/Kids[3 0 R]/Count 1>>');
  obj(3,'<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</XObject<</I 4 0 R>>>>/Contents 5 0 R>>');
  obj(4,`<</Type/XObject/Subtype/Image/Width ${W}/Height ${H}/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ${j.length}>>\nstream\n`,j,'\nendstream');
  obj(5,`<</Length ${s.length}>>\nstream\n${s}\nendstream`);
  const d=len;add('xref\n0 6\n0000000000 65535 f \n'+[1,2,3,4,5].map(i=>String(off[i]).padStart(10,'0')+' 00000 n \n').join('')+`trailer\n<</Size 6/Root 1 0 R>>\nstartxref\n${d}\n%%EOF`);
  const nf='avant-apres-'+(nom.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^A-Za-z0-9]+/g,'-').replace(/^-|-$/g,'').toLowerCase()||'projet')+'.pdf';
  return new File(P,nf,{type:'application/pdf'});
};
// sur téléphone : feuille de partage (Mail, Fichiers, impression) ; sinon : téléchargement
window.donnerPage=async f=>{
  if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[f]}))try{await navigator.share({files:[f]});return 'partage'}catch(e){if(e.name==='AbortError')return 'annule'}
  const u=URL.createObjectURL(f),l=document.createElement('a');l.href=u;l.download=f.name;document.body.append(l);l.click();l.remove();setTimeout(()=>URL.revokeObjectURL(u),30000);return 'telecharge'};

// curseur avant / après : un élément .ba qui contient l'image d'avant, .af (l'image d'après) et .mv (la barre)
window.curseur=ba=>{let oeil=null,d=false,att=false,px=0,py=0,v=50,g=null;
  const met=x=>{if(oeil)oeil.disconnect();oeil=null;if(g)g.cancel();g=null;v=Math.max(0,Math.min(100,x));ba.style.setProperty('--cut',v+'%');ba.setAttribute('aria-valuenow',Math.round(v));ba.classList.toggle('plein',v<14);ba.classList.toggle('vide',v>86)},mv=e=>{const r=ba.getBoundingClientRect();met((e.clientX-r.left)/r.width*100)};
  for(const [k,x] of Object.entries({role:'slider',tabindex:0,'aria-label':'Comparer avant et après','aria-valuemin':0,'aria-valuemax':100,'aria-valuenow':50}))ba.setAttribute(k,x);
  ba.addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey)return;const s={ArrowLeft:v-5,ArrowDown:v-5,ArrowRight:v+5,ArrowUp:v+5,Home:0,End:100}[e.key];if(s!==undefined){e.preventDefault();met(s)}});
  // au doigt : horizontal, on compare ; vertical, la page défile
  ba.addEventListener('pointerdown',e=>{if(e.button)return;if(e.pointerType==='mouse'){d=true;ba.setPointerCapture(e.pointerId);mv(e)}else{att=true;px=e.clientX;py=e.clientY}});
  ba.addEventListener('pointermove',e=>{if(att&&!d){const dx=Math.abs(e.clientX-px),dy=Math.abs(e.clientY-py);if(dy>8&&dy>dx){att=false;return}if(dx>6&&dx>dy){d=true;try{ba.setPointerCapture(e.pointerId)}catch(x){}}}if(d)mv(e)});
  ba.addEventListener('pointerup',e=>{if(att&&!d&&Math.abs(e.clientX-px)<8&&Math.abs(e.clientY-py)<8)mv(e);d=att=false});ba.addEventListener('pointercancel',()=>{d=att=false});ba.addEventListener('lostpointercapture',e=>{if(e.target===ba)d=att=false});
  // à l'ouverture d'une fiche : le même mouvement que chez le client
  met.joue=()=>{if(oeil)oeil.disconnect();oeil=null;if(d||!window.glissade||matchMedia('(prefers-reduced-motion:reduce)').matches)return met(50);met(100);const go=()=>g=glissade(ba,[ba.querySelector('.af'),ba.querySelector('.af img'),ba.querySelector('.mv')],()=>{g=null;met(50)});
   // seulement quand la photo est vraiment à l'écran : sinon le mouvement se joue sans témoin
   oeil=new IntersectionObserver(E=>{if(E.some(e=>e.intersectionRatio>=.55)){oeil.disconnect();oeil=null;if(!d)go()}},{threshold:[.55]});oeil.observe(ba)};
  return met};
// Pastille qui glisse sous le choix actif (onglets, filtres), et entrée douce du contenu. Seulement transform et opacity : pas d'à-coups.
{const calme=matchMedia('(prefers-reduced-motion:reduce)'),C='cubic-bezier(.3,.7,.2,1)';
document.head.insertAdjacentHTML('beforeend','<style>.gli{position:relative}.gli>button{position:relative;z-index:1;transition:color .2s}.gli>button[aria-current],.gli>button[aria-pressed=true]{background:transparent!important}.gl{position:absolute;left:0;top:0;border-radius:99px;background:var(--ink);transform-origin:0 0;pointer-events:none}</style>');
window.pastille=(z,actif)=>{const g=document.createElement('i');g.className='gl';g.setAttribute('aria-hidden','true');z.prepend(g);z.classList.add('gli');let av='';
 const poser=anime=>{const b=z.querySelector(actif);if(!b||!b.offsetWidth){g.style.width=0;av='';return}const x=b.offsetLeft,y=b.offsetTop,w=b.offsetWidth,h=b.offsetHeight,c=[x,y,w,h].join();if(c===av)return;
  const r=g.getBoundingClientRect(),o=z.getBoundingClientRect(),X=r.left-o.left+z.scrollLeft-z.clientLeft,Y=r.top-o.top-z.clientTop;g.getAnimations().forEach(a=>a.cancel());
  Object.assign(g.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px'});if(anime&&av&&!calme.matches)g.animate([{transform:`translate(${X-x}px,${Y-y}px) scale(${r.width/w},${r.height/h})`},{transform:'none'}],{duration:300,easing:C});av=c};
 new MutationObserver(()=>poser(1)).observe(z,{subtree:true,attributes:true,attributeFilter:['aria-current','aria-pressed']});
 const ro=new ResizeObserver(()=>poser(0));ro.observe(z);z.querySelectorAll('button').forEach(b=>ro.observe(b));poser(0)};
window.entree=e=>{if(e&&!calme.matches)e.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:240,easing:C})}}
