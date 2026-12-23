const all=[],mk=o=>{const g=new Guy(o);all.push(g);scene.add(g.g);return g};
const SKN=[0xf0b48c,0xf3c6a4,0xe9a986,0xd99467,0xf0b48c,0xe8b896],HCO=[0x5b3018,0x2b1c14,0xd9a441,0x3a2417,0xa8482a,0x17121c];
const GOLD=mat(0xffc93c,.3,{metalness:.45}),glow=(c,k=1.5)=>mat(c,.4,{emissive:c,emissiveIntensity:k});
const sets={},PROPS=[];const prop=()=>{const g=new THREE.Group();scene.add(g);PROPS.push(g);return g};
const santahat=(h,m)=>{const g=new THREE.Group();h.add(g);g.position.set(0,.36,-.06);g.rotation.x=-.12;const t=mesh(new THREE.TorusGeometry(.47,.12,12,36),0xffffff,g);t.rotation.x=Math.PI/2;const c=mesh(new THREE.ConeGeometry(.47,.8,30),0xd9202f,g,0,.38,0);c.rotation.z=-.12;ball(g,0xffffff,.13,.14,.82,0)};
const cone3=(p,c,r,h,x,y,z,n=16)=>mesh(new THREE.ConeGeometry(r,h,n),c,p,x,y,z);
const tree=(p,x,y,z,s=1,lit=1)=>{const g=new THREE.Group();p.add(g);g.position.set(x,y,z);g.scale.setScalar(s);cyl(g,0x6b4a2a,.1,.4,0,.2,0);for(let i=0;i<3;i++)cone3(g,0x1f7a45,.75-i*.18,.9,0,.75+i*.5,0,20);if(lit){for(let i=0;i<16;i++){const q=i/16,a=i*2.4,r=.72*(1-q*.82);ball(g,glow([0xffd76a,0xff5d5d,0x6fd0ff,0xffb84a][i%4],1.8),.055,Math.cos(a)*r,.42+q*1.45,Math.sin(a)*r)}ball(g,glow(0xffe27a,2),.12,0,2.32,0)}return g};
const garland=(p,z,y,n=20,w=9)=>{for(let i=0;i<n;i++){const u=i/(n-1),x=(u-.5)*w,d=-(Math.sin(u*Math.PI*4)**2)*.4;ball(p,0x1f7a45,.17,x,y+d,z,1.5,.9,.8);if(i%2)ball(p,glow([0xff5d5d,0xffd24a,0x5fc4ff,0x7cf28a][(i>>1)%4],1.8),.085,x,y+d-.05,z+.16)}};
const cup=(p,x,y,z,s=1,c=0xb9bec9)=>{const g=new THREE.Group();p.add(g);g.position.set(x,y,z);g.scale.setScalar(s);cyl(g,mat(c,.35,{metalness:.35}),.1,.22,0,.11,0);cyl(g,0xfff0c4,.085,.02,0,.222,0);const h=mesh(new THREE.TorusGeometry(.065,.018,8,16),mat(c,.35,{metalness:.35}),g,.11,.11,0);return g};
const FL=new THREE.InstancedMesh(new THREE.SphereGeometry(.035,6,5),new THREE.MeshBasicMaterial({color:0xffffff}),260);FL.frustumCulled=false;scene.add(FL);PROPS.push(FL,conf,spot,pool);
const snow=(t,z=0,v=.9)=>{FL.visible=true;for(let i=0;i<260;i++){D.position.set((rnd(i)-.5)*11+Math.sin(t+i)*.3,7-((t*v*(.7+rnd(i+9)*.6)+rnd(i+50)*7.5)%7.5),(rnd(i+90)-.62)*9+Math.min(z,0));D.rotation.set(0,0,0);const s=.6+rnd(i+7)*.9;D.scale.setScalar(s);D.updateMatrix();FL.setMatrixAt(i,D.matrix)}D.scale.setScalar(1);FL.instanceMatrix.needsUpdate=true};
const light=(k=2.6,h=1.5,col=0xfff0d8,r=1.6,rc=0x88aaff,x=3,y=7,z=6)=>{key.intensity=k;key.color.setHex(col);hemi.intensity=h;rim.intensity=r;rim.color.setHex(rc);key.position.set(x,y,z);rim.position.set(-4,5,-5)};
const use=(n,bg,...g)=>{for(const k in sets)sets[k].visible=k==n;for(const a of all)a.g.visible=g.includes(a);for(const o of PROPS)o.visible=false;scene.background=new THREE.Color(bg)};
const inHand=(o,g,a,dx=0,dy=0,dz=0)=>{o.visible=true;g.g.updateMatrixWorld(true);o.position.copy(g.arms[a].hand.getWorldPosition(V())).add(V(dx,dy,dz))};
const dance=(g,t,i=0)=>{const b=Math.abs(Math.sin(t*6.6+i*.4)),up=i%3;g.pose({y:b*.13,jump:up==1?b*.13:0,L:up==1?[-.5,1.85+.1*b,.1]:[-.4,1.2+.25*b,.4],R:up==0?[.45,1.75+.15*b,.15]:[.4,1.35-.2*b,.42],open:.25+.3*b,browY:.7,lid:.1,hz:Math.sin(t*6.6+i)*.12,tilt:Math.sin(t*3.3+i)*.07})};
const idle=(g,t,i=0)=>g.pose({mouth:'flat',lid:.15+blink(t,i),browY:.2,hz:Math.sin(t*1.3+i)*.05,L:[-.5,.75,.15],R:[.5,.75,.15]});
const shock=(g,t,i=0)=>g.pose({mouth:'flat',open:i%2?.35:.12,lid:0,wide:1.15,browY:1.1,L:[-.5,.8,.2],R:[.5,.8,.2]});
const sing=(g,t,i=0)=>g.pose({mouth:'smile',open:.35+.35*Math.abs(Math.sin(t*2.4+i*.6)),lid:.35,browY:.7,hz:Math.sin(t*1.6+i*.3)*.13,tilt:Math.sin(t*1.6+i*.3)*.05,L:[-.3,1.0,.42],R:[.3,1.0,.42]});
const crew=(gs,pos,f,t)=>gs.slice(0,pos.length).forEach((g,i)=>{g.g.visible=true;const p=pos[i];g.at(p[0],p[3]||0,p[1],p[2]||0);f(g,t,i)});
const L=Object.fromEntries(TD.lines.map(l=>[l.id,l]));
const env=t=>{const f=Math.round(t*30);const e=(TD.env[f]||0)*.6+(TD.env[f-1]||0)*.2+(TD.env[f+1]||0)*.2;return cl((e-.02)*5.2)};
const blink=(t,s=0)=>{const q=(t+s)%2.7;return q<.13?1:0};
const shots=[];const cut=(s,f)=>shots.push({s,f});const S=(k,o=0)=>L[k].start+o;
// Rook, in 3D
const rook=mk({skin:0xfff0d6,top:0x1a1620,leg:0x1a1620,shoe:0x1a1620,hair:0x1a1620,hairF:santahat,w:.42,sleeve:.055,legR:.06});
rook.eyes.forEach(e=>e.br.visible=false);
{const b=cone3(rook.body,0xf47a3a,.3,.42,0,1.32,.1,3);b.rotation.set(Math.PI,0,0);b.scale.z=.5;const r=mesh(new THREE.TorusGeometry(.17,.07,8,22),0xf47a3a,rook.body,0,1.44,0);r.rotation.x=Math.PI/2}
{const g=sets.outro=new THREE.Group();scene.add(g);const m=new THREE.MeshBasicMaterial({color:0xff9a4d});const ry=sets.outro.ry=new THREE.Group();g.add(ry);ry.position.set(0,1.7,-3);for(let i=0;i<14;i++){const a=i/14*Math.PI*2,s=new THREE.Shape();s.moveTo(0,0);s.lineTo(Math.cos(a)*12,Math.sin(a)*12);s.lineTo(Math.cos(a+.224)*12,Math.sin(a+.224)*12);const o=new THREE.Mesh(new THREE.ShapeGeometry(s),m);ry.add(o)}}
const outro=()=>cut(S('follow',-.15),(u,p,t)=>{use('outro',0xf47a3a,rook);sets.outro.ry.rotation.z=t*.25;light(2.7,1.7,0xffffff,1.5,0xffe0a0);snow(t,.5);rook.at(0,.55,0).pose({L:[-.5,.8,.15],R:[.62,1.72+.05*Math.sin(t*11),.2+.0],mouth:'smile',open:.35+env(t)*.4,browY:.7,lid:blink(t),hz:.08*Math.sin(t*5),y:.04*Math.abs(Math.sin(t*6)),tilt:.05*Math.sin(t*5)});rook.arms[1].hand.position.x+=.1*Math.sin(t*11);C(0,1.75,lerp(6.4,5.9,ease(p*2)),0,1.35,0,38)});
