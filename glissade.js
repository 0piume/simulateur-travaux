// Le même mouvement avant / après partout : accueil, exemple, photo du client, tableau de bord.
// La photo d'aujourd'hui, le curseur part de tout à droite, va tout à gauche (photo entière après travaux), puis revient au milieu.
// Une seule courbe, animée par la carte graphique (transform), donc sans à-coups. Changer une durée ici la change partout.
// attente (facultatif) : temps d'arrêt sur la photo d'aujourd'hui avant de partir, 900 ms par défaut.
// depart (facultatif) : la glissade commence là où se trouve déjà le curseur, sans saut ni attente, à la même vitesse.
{const E0=[900,2700,3700,4800],doux=x=>(1-Math.cos(Math.PI*x))/2,poser=(k,x)=>({transform:`translate3d(${k*x}%,0,0)`});
window.GLISSADE=E0[3];
// trajet court d'un point à un autre : départ et arrivée ralentis, même vitesse que la glissade (900 ms pour une demi-photo)
window.trajet=([fenetre,image,lame],de,vers,fini)=>{const A=[[fenetre,1],[image,-1],[lame,1]].map(([e,k])=>e.animate([poser(k,de),poser(k,vers)],{duration:500+8*Math.abs(vers-de),easing:'cubic-bezier(.37,0,.63,1)'}));A[0].onfinish=fini;
 return{cancel:()=>A.forEach(a=>a.cancel()),ou:()=>de+(vers-de)*(A[0].effect.getComputedTiming().progress??1)}};
// zone reçoit « vide » (rien de simulé à l'écran) ou « plein » (la simulation seule), pour effacer l'étiquette de trop
window.glissade=(zone,[fenetre,image,lame],fini,depart=100,attente=E0[0])=>{const a=depart<100?0:attente,b=a+Math.max(700,18*depart),E=[a,b,b+1000,b+2100],pos=t=>t<E[0]?depart:t<E[1]?depart-depart*doux((t-E[0])/(E[1]-E[0])):t<E[2]?0:t<E[3]?50*doux((t-E[2])/(E[3]-E[2])):50;
 const N=160,A=[[fenetre,1],[image,-1],[lame,1]].map(([e,k])=>e.animate(Array.from({length:N+1},(_,i)=>poser(k,pos(i/N*E[3]))),{duration:E[3],easing:'linear',fill:'forwards'}));
 const cl=(p,v)=>{zone.classList.toggle('plein',p);zone.classList.toggle('vide',v)},T=[...(depart>86?[[E[0]+650,0,0]]:[]),[E[1]-450,1,0],[E[2]+450,0,0]].map(([t,p,v])=>setTimeout(cl,t,!!p,!!v));cl(false,depart>86);let mort=false;
 const cancel=()=>{if(mort)return;mort=true;T.forEach(clearTimeout);A.forEach(a=>a.cancel());cl(false,false)};A[0].onfinish=()=>{cancel();fini()};
 return{cancel,ou:()=>pos(A[0].currentTime||0)}}}
