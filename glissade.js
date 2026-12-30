// Le même mouvement avant / après partout : accueil, exemple, photo du client, tableau de bord.
// La photo d'aujourd'hui, le curseur part de tout à droite, va tout à gauche (photo entière après travaux), puis revient au milieu.
// Une seule courbe, animée par la carte graphique (transform), donc sans à-coups. Changer une durée ici la change partout.
{const E=[900,2700,3700,4800],doux=x=>(1-Math.cos(Math.PI*x))/2,pos=t=>t<E[0]?100:t<E[1]?100-100*doux((t-E[0])/(E[1]-E[0])):t<E[2]?0:t<E[3]?50*doux((t-E[2])/(E[3]-E[2])):50;
window.GLISSADE=E[3];
// zone reçoit « vide » (rien de simulé à l'écran) ou « plein » (la simulation seule), pour effacer l'étiquette de trop
window.glissade=(zone,[fenetre,image,lame],fini)=>{const N=160,A=[[fenetre,1],[image,-1],[lame,1]].map(([e,k])=>e.animate(Array.from({length:N+1},(_,i)=>({transform:`translate3d(${k*pos(i/N*E[3])}%,0,0)`})),{duration:E[3],easing:'linear',fill:'forwards'}));
 const cl=(p,v)=>{zone.classList.toggle('plein',p);zone.classList.toggle('vide',v)},T=[[E[0]+650,0,0],[E[1]-450,1,0],[E[2]+450,0,0]].map(([t,p,v])=>setTimeout(cl,t,!!p,!!v));cl(false,true);let mort=false;
 const cancel=()=>{if(mort)return;mort=true;T.forEach(clearTimeout);A.forEach(a=>a.cancel());cl(false,false)};A[0].onfinish=()=>{cancel();fini()};
 return{cancel,ou:()=>pos(A[0].currentTime||0)}}}
