shots.sort((a,b)=>a.s-b.s);shots.forEach((s,i)=>s.e=shots[i+1]?.s??TD.dur);
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d',{willReadFrequently:false});document.body.append(cv);
const caps=[];for(const l of TD.lines){const w=l.text.split(' ');const pz=x=>/[.,?!]$/.test(x);const tot=w.reduce((a,x)=>a+x.length+2+(pz(x)?5:0)+(/\d/.test(x)?9:0),0);let q=l.start;const ws=w.map(x=>{const d=(x.length+2+(/\d/.test(x)?9:0))/tot*(l.end-l.start),z=pz(x)?5/tot*(l.end-l.start):0;const o={x:x.replace(/[.,]$/,'').toUpperCase(),s:q,e:q+d,brk:pz(x)};q+=d+z;return o});
 let g=[];const push=()=>{if(g.length)caps.push({w:g,s:g[0].s,col:WHO[l.id]||'#ffe03a'});g=[]};for(const x of ws){if(g.length&&(g.length>=3||(g.map(a=>a.x).join(' ')+x.x).length>15))push();g.push(x);if(x.brk)push()}push()}
caps.forEach((k,i)=>k.e=Math.min(caps[i+1]?.s??TD.dur,k.w.at(-1).e+.6));
const out=(s,x,y,px,f,lw=.2)=>{c.font=`${px}px Lilita`;c.lineJoin='round';c.lineWidth=px*lw;c.strokeStyle='#17101f';c.strokeText(s,x,y);c.fillStyle=f;c.fillText(s,x,y)};
const au=METER.v.map(([k,v,o])=>[k?S(k,o):0,v]);
const bubble=(s,x,y,k,rot=0)=>{if(k<=0)return;c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);c.font='64px Lilita';const w=c.measureText(s).width+70;c.fillStyle='#fff';c.strokeStyle='#17101f';c.lineWidth=9;c.beginPath();c.roundRect(-w/2,-55,w,110,48);c.stroke();c.fill();c.fillStyle='#17101f';c.textAlign='center';c.textBaseline='middle';c.fillText(s,0,4);c.restore()};
const card=(x,l,s,col,k)=>{if(k<=0)return;c.save();c.translate(x,1350);c.scale(k,k);c.fillStyle=col;c.strokeStyle='#17101f';c.lineWidth=12;c.beginPath();c.roundRect(-225,-150,450,300,44);c.stroke();c.fill();c.textAlign='center';out(l,0,-58,130,'#fff',.16);s.forEach((q,i)=>out(q,0,(s.length>1?38:62)+i*62,58,'#fff',.16));c.restore()};
window.frame=(i)=>{const t=i/30;const s=shots.findLast(x=>t>=x.s-1e-6);const u=t-s.s;s.f(u,cl(u/(s.e-s.s)),t);draw();c.drawImage(R.domElement,0,0);
 const fol=t>=S('follow',-.15),vo=t>=S('vote1',-.1)&&!fol;
 if(!fol){let g=c.createRadialGradient(W/2,H/2,H*.32,W/2,H/2,H*.64);g.addColorStop(0,'rgba(15,5,30,0)');g.addColorStop(1,'rgba(15,5,30,.42)');c.fillStyle=g;c.fillRect(0,0,W,H)}
 c.textBaseline='middle';BUB.forEach(([k,o,x,y,s,r,d=1.6])=>{const q=t-S(k,o);if(q>0&&q<d)bubble(s,x,y,back(q*6)*cl((d-q)*8),r)});
 if(!fol){let k=au.findLastIndex(a=>t>=a[0]);const v=au[k][1],pv=au[Math.max(0,k-1)][1],q=t-au[k][0];const n=Math.round(lerp(pv,v,ease(q/.4)));const pop=1+.28*Math.exp(-q*6)*(k>0);
 c.save();c.translate(W/2,262);c.scale(pop,pop);c.textAlign='center';const str=METER.n+': '+n+'%';c.font='76px Lilita';const bw=c.measureText(str).width+80;c.fillStyle='rgba(23,16,31,.76)';c.beginPath();c.roundRect(-bw/2,-62,bw,118,59);c.fill();const hi=METER.good?100-n:n;out(str,0,0,76,hi>=75?'#ff5252':hi>=35?'#ffc13a':'#7dff8a');c.restore()}
 if(vo){card(285,'A',VOTE[0],'#f47a3a',back((t-S('voteA'))*5)*(t>S('voteA')));card(795,'B',VOTE[1],'#2fa35c',back((t-S('voteB'))*5)*(t>S('voteB')))}
 if(fol){const q=t-S('follow',-.15);c.textAlign='center';const k=back(q*4);c.save();c.translate(W/2,1330);c.scale(k,k);out('FOLLOW',0,0,210,'#fff',.16);c.restore();if(q>.35){out('for daily history stories',W/2,1475,70,'#fff0d6',.16)}if(q>.6){const z=1+.04*Math.sin(t*7);c.save();c.translate(W/2,1600);c.scale(z,z);c.fillStyle='#fff';c.beginPath();c.roundRect(-250,-56,500,112,56);c.fill();c.fillStyle='#f0651f';c.font='66px Lilita';c.fillText('@rookretells',0,3);c.restore()}return cv.toDataURL('image/jpeg',.92)}
 const cp=caps.find(a=>t>=a.s&&t<a.e);if(cp){const px=116;c.font=px+'px Lilita';c.textAlign='left';const sp=30;let ws=cp.w.map(a=>c.measureText(a.x).width),tw=ws.reduce((a,b)=>a+b,0)+sp*(ws.length-1);const sc=Math.min(1,900/tw)*(.8+.2*back((t-cp.s)*9));c.save();c.translate(W/2,vo?430:1330);c.scale(sc,sc);let x=-tw/2;cp.w.forEach((a,j)=>{const on=t>=a.s&&(j==cp.w.length-1||t<cp.w[j+1].s);out(a.x,x,0,px,on?cp.col:'#fff',.22);x+=ws[j]+sp});c.restore()}
 return cv.toDataURL('image/jpeg',.92)};
window.shotTimes=shots.map(s=>[s.s,s.e]);window.ready=1;
window.X={R,scene,cam,T:THREE};
