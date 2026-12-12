const E={outExpo:x=>x>=1?1:1-Math.pow(2,-10*x),outBack:x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},
 inOut:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,spring:x=>x>=1?1:1-Math.exp(-6*x)*Math.cos(12*x)};
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), prog=(t,s,d)=>clamp((t-s)/d), lerp=(a,b,p)=>a+(b-a)*p;
const noise=(t,s=1)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
function character(id,o={}){const c=o.color||'#FFB020',b=o.belly||'#FFE3A3';
 const acc={antenna:`<line x1="0" y1="-205" x2="0" y2="-265" stroke="#222" stroke-width="8"/><circle id="${id}-bulb" cx="0" cy="-272" r="16" fill="#FF4D2E"/>`,
  hat:`<rect x="-95" y="-235" width="190" height="22" rx="8" fill="#222"/><rect x="-60" y="-320" width="120" height="95" rx="10" fill="#222"/>`,
  glasses:`<g stroke="#222" stroke-width="9" fill="rgba(255,255,255,.25)"><circle cx="-48" cy="-95" r="38"/><circle cx="48" cy="-95" r="38"/><line x1="-10" y1="-95" x2="10" y2="-95"/></g>`,
  tie:`<path d="M0 -10 L-22 5 L0 110 L22 5 Z" fill="#E0344B"/>`}[o.accessory]||'';
 return `<g id="${id}"><g id="${id}-root"><ellipse id="${id}-shadow" cx="0" cy="185" rx="150" ry="22" fill="rgba(0,0,0,.28)"/>
 <g id="${id}-body"><path id="${id}-armL" fill="none" stroke="${c}" stroke-width="30" stroke-linecap="round"/>
 <path id="${id}-armR" fill="none" stroke="${c}" stroke-width="30" stroke-linecap="round"/>
 <rect x="-160" y="-210" width="320" height="390" rx="160" fill="${c}"/><ellipse cx="0" cy="70" rx="105" ry="85" fill="${b}"/>
 <g id="${id}-face"><g id="${id}-eyeL" transform="translate(-48,-95)"><ellipse rx="30" ry="36" fill="#fff"/><circle id="${id}-pupL" r="15" fill="#1A1A1A"/></g>
 <g id="${id}-eyeR" transform="translate(48,-95)"><ellipse rx="30" ry="36" fill="#fff"/><circle id="${id}-pupR" r="15" fill="#1A1A1A"/></g>
 <path id="${id}-browL" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round" fill="none"/><path id="${id}-browR" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round" fill="none"/>
 <path id="${id}-mouth" fill="#3A1410" stroke="#1A1A1A" stroke-width="8" stroke-linejoin="round"/></g>${acc}</g></g></g>`;}
function pose(id,t,s){const $=k=>document.getElementById(`${id}-${k}`);
 const bob=Math.sin(t*2*Math.PI*.8)*6, hop=s.jump?Math.sin(clamp(s.jump)*Math.PI):0;
 const sq=1+(s.jump?Math.sin(clamp(s.jump)*Math.PI*2)*.08:Math.sin(t*5)*.012), sc=s.scale||1, fx=s.flip?-1:1;
 $('root').setAttribute('transform',`translate(${s.x},${s.y-hop*120}) scale(${sc*fx/sq},${sc*sq})`);
 $('body').setAttribute('transform',`translate(0,${bob}) rotate(${noise(t,id.length)*2.5+(s.tilt||0)})`);
 $('shadow').setAttribute('rx',150*(1-hop*.4));
 const ph=(t+id.length*.37)%2.7, blink=ph<.12?Math.abs(Math.cos(ph/.12*Math.PI)):1, em=s.emotion||'neutral', eyeY=em==='shock'?1.25:em==='smug'?.55:1;
 ['eyeL','eyeR'].forEach((e,i)=>$(e).setAttribute('transform',`translate(${i?48:-48},-95) scale(1,${blink*eyeY})`));
 const [lx,ly]=s.look||[noise(t*.5,3)*.4,0];
 ['pupL','pupR'].forEach(p=>{$(p).setAttribute('cx',lx*12);$(p).setAttribute('cy',ly*12);$(p).setAttribute('r',em==='shock'?10:15)});
 const br={happy:[-8,0],shock:[-22,0],sad:[-6,14],smug:[-4,-10],angry:[4,-18],neutral:[0,0]}[em];
 $('browL').setAttribute('d',`M-75 ${-148+br[0]-br[1]/2} L-22 ${-148+br[0]+br[1]/2}`);
 $('browR').setAttribute('d',`M22 ${-148+br[0]+br[1]/2} L75 ${-148+br[0]-br[1]/2}`);
 const open=clamp((s.talk||0)*(.55+.45*Math.abs(Math.sin(t*22)))), w=em==='shock'?30:55;
 const cv={happy:28,smug:14,sad:-22,angry:-10,shock:0,neutral:6}[em], oh=em==='shock'?45:open*50;
 $('mouth').setAttribute('d',`M${-w} -20 Q0 ${-20+cv} ${w} -20 Q0 ${-20+cv+oh+6} ${-w} -20 Z`);
 const arm=(k,m)=>{const sx=k*150,tb={down:[sx+k*40,110],up:[sx+k*70,-190],shrug:[sx+k*95,-60],
  wave:[sx+k*(80+Math.sin(t*14)*25),-170],point:[sx+k*190,-40]}[m||'down'];return `M${sx} 0 Q${sx+k*60} ${tb[1]/2+30} ${tb[0]} ${tb[1]}`};
 $('armL').setAttribute('d',arm(-1,s.armL)); $('armR').setAttribute('d',arm(1,s.armR));
 const bulb=$('bulb'); if(bulb) bulb.setAttribute('opacity',.5+.5*Math.abs(Math.sin(t*4)));}
function kinetic(el,text,t,t0,o={}){const ws=text.split(' '),st=o.stagger||.07,hl=o.highlight||[];
 el.innerHTML=ws.map((w,i)=>{const p=prog(t,t0+i*st,.35),y=(1-E.outBack(p))*60,sc=lerp(1.35,1,E.outExpo(p));
  return `<span style="display:inline-block;margin-right:.22em;opacity:${clamp(p*3)};transform:translateY(${y}px) scale(${sc});color:${hl.includes(i)?(o.accent||'#FFD43B'):'inherit'}">${w}</span>`}).join('');}
function captions(el,ws,t,t0,t1,acc='#FFD43B'){if(t<t0||t>t1){el.innerHTML='';return}
 const per=(t1-t0)/ws.length,i=Math.min(ws.length-1,Math.floor((t-t0)/per)),g=Math.floor(i/3)*3,pop=E.outBack(prog(t,t0+i*per,.15));
 el.innerHTML=ws.slice(g,g+3).map((w,j)=>`<span style="display:inline-block;margin:0 .1em;${g+j===i?`color:${acc};transform:scale(${lerp(.9,1.06,pop)})`:''}">${w}</span>`).join(' ');}
function camera(el,t,dur,o={}){const push=lerp(1,1+(o.push??.05),E.inOut(clamp(t/dur)));
 const sh=o.shakeAt!=null&&t>=o.shakeAt?Math.max(0,1-(t-o.shakeAt)/.25):0;
 el.style.transform=`translate(${noise(t*40,1)*18*sh}px,${noise(t*40,7)*18*sh}px) scale(${push})`;}
