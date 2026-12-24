import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {FXAAShader} from 'three/examples/jsm/shaders/FXAAShader.js';
import TD from './timing.json';
const W=1080,H=1920,V=(x,y,z)=>new THREE.Vector3(x,y,z);
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
R.setPixelRatio(1);R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.15;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(38,W/H,.1,80);
const hemi=new THREE.HemisphereLight(0xffffff,0x554466,1.5);scene.add(hemi);
const key=new THREE.DirectionalLight(0xfff0d8,2.6);key.castShadow=true;key.shadow.mapSize.set(1536,1536);
Object.assign(key.shadow.camera,{left:-6,right:6,top:7,bottom:-4,near:.5,far:30});key.shadow.bias=-.0006;key.shadow.normalBias=.03;key.shadow.radius=4;
scene.add(key,key.target);
const rim=new THREE.DirectionalLight(0x88aaff,1.6);scene.add(rim,rim.target);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t;
const ease=t=>{t=cl(t);return t*t*(3-2*t)},back=t=>{t=cl(t);const c=1.9;return 1+(c+1)*(t-1)**3+c*(t-1)**2};
const rnd=s=>{const x=Math.sin(s*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const mc={};const mat=(c,r=.55,o={})=>{const k=c+'_'+r+JSON.stringify(o);return mc[k]??=new THREE.MeshStandardMaterial({color:c,roughness:r,...o})};
const mesh=(g,m,p,x=0,y=0,z=0)=>{const o=new THREE.Mesh(g,typeof m=='number'?mat(m):m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p&&p.add(o);return o};
const SPH=new THREE.SphereGeometry(1,28,20),SPS=new THREE.SphereGeometry(1,16,11),CYL=new THREE.CylinderGeometry(1,1,1,24);
const ball=(p,c,r,x,y,z,sx=1,sy=1,sz=1)=>{const o=mesh(r<.16?SPS:SPH,c,p,x,y,z);if(r<.09)o.castShadow=false;o.scale.set(r*sx,r*sy,r*sz);return o};
const box=(p,c,w,h,d,x,y,z,r=.05)=>mesh(new RoundedBoxGeometry(w,h,d,3,Math.min(r,w/2.01,h/2.01,d/2.01)),c,p,x,y,z);
const cyl=(p,c,r,h,x,y,z)=>{const o=mesh(CYL,c,p,x,y,z);o.scale.set(r,h,r);return o};
const UP=V(0,1,0);
class Limb{ // two-bone, unit-length pieces
 constructor(p,m,r,l){this.l=l;this.r=r;this.a=mesh(CYL,m,p);this.b=mesh(CYL,m,p);this.j=ball(p,m,r,0,0,0);this.s=ball(p,m,r,0,0,0)}
 set(S,T,bend){const d=T.clone().sub(S);let L=Math.min(d.length(),this.l*1.98);d.normalize();const E=S.clone().addScaledVector(d,L);
  const h=Math.sqrt(Math.max(0,this.l*this.l-L*L/4));const n=bend.clone().addScaledVector(d,-bend.dot(d)).normalize();
  const K=S.clone().addScaledVector(d,L/2).addScaledVector(n,h);
  for(const[o,A,B]of[[this.a,S,K],[this.b,K,E]]){const q=B.clone().sub(A);o.position.copy(A).addScaledVector(q,.5);o.scale.set(this.r,q.length(),this.r);o.quaternion.setFromUnitVectors(UP,q.normalize())}
  this.j.position.copy(K);this.s.position.copy(S);return[E,d]}
}
class Guy{
 constructor(o){this.o=o={skin:0xe8a878,top:0x3a7,leg:0x334,shoe:0x222222,hair:0x4a2a18,w:1,h:1,sleeve:.115,legR:.14,...o};
  const g=this.g=new THREE.Group();const S=mat(o.skin,.5),b=this.body=new THREE.Group();g.add(b);
  const w=o.w;this.torso=ball(b,o.top,.42,0,1.02,0,w,1.12,.8*Math.min(w,1.15));this.hipm=ball(b,o.leg,.35,0,.72,0,w*.98,.62,.82);
  if(o.tux){ // lapels + shirt + bow
   const sh=ball(b,0xffffff,.42,0,1.07,.045,w*.46,1.0,.8*Math.min(w,1.15));sh.castShadow=false;
   ball(b,0x1b1b2a,.05,0,1.36,.335*Math.min(w,1.12),1,1,.8);for(const s of[-1,1]){const t=ball(b,0x1b1b2a,.085,s*.1,1.36,.32*Math.min(w,1.12),1,.72,.6);t.rotation.z=s*.25;
    const lp=ball(b,o.lapel,.3,s*.2*w,1.14,.25*Math.min(w,1.15),.3,.95,.36);lp.rotation.z=s*-.3}
   for(let i=0;i<2;i++)ball(b,0x1b1b2a,.025,0,1.12-i*.14,.385*Math.min(w,1.13))}
  if(o.stripe){const t=mesh(new THREE.TorusGeometry(.4,.045,10,40),o.stripe,b,0,1.04,0);t.rotation.x=Math.PI/2;t.scale.set(w*1.03,.83*w,1)}
  this.hd=new THREE.Group();b.add(this.hd);this.hd.position.set(0,1.42,0);const h=new THREE.Group();this.hd.add(h);h.position.y=.43;this.h=h;
  cyl(this.hd,S,.13,.2,0,-.0,0);
  ball(h,S,.55,0,0,0,1,.96,.94);for(const s of[-1,1])ball(h,S,.13,s*.54,-.04,0,.6,1,.8);ball(h,mat(new THREE.Color(o.skin).multiplyScalar(.9).getHex(),.5),.085,0,-.08,.53,1,.85,.9);
  this.eyes=[-1,1].map(s=>{const e=new THREE.Group();e.position.set(s*.2,.07,.43);h.add(e);const wh=ball(e,mat(0xffffff,.25),.155,0,0,0,1,1.15,.6);const p=ball(e,mat(0x15101a,.15),.075,0,0,.075,1,1.1,.5);const gl=ball(e,mat(0xffffff,.2,{emissive:0xffffff,emissiveIntensity:.8}),.02,.025,.03,.115);
   const lid=mesh(new THREE.SphereGeometry(.172,24,12,0,Math.PI*2,0,Math.PI/2),mat(o.skin,.5,{side:THREE.DoubleSide}),e);lid.scale.set(1,1.12,.68);const br=mesh(new THREE.CapsuleGeometry(.032,.17,4,10),o.hair,h);br.position.set(s*.2,.32,.5);
   if(o.lash)for(const k of[0,1]){const q=mesh(new THREE.CapsuleGeometry(.012,.06,3,6),0x15101a,e,s*(.13+.025*k),.11-.05*k,.05);q.rotation.z=-s*(.7+.4*k)}
   return{e,p,gl,lid,br,s}});
  this.m=ball(h,mat(0x5a1420,.6),.12,0,-.27,.47,1,1,.4);this.tg=ball(h,mat(0xf0707a,.6),.07,0,-.31,.485,1,.6,.5);this.teeth=box(h,0xffffff,.17,.045,.04,0,-.2,.5,.02);
  const arc=(up)=>{const t=mesh(new THREE.TorusGeometry(.13,.022,8,20,Math.PI*.8),0x5a1420,h,0,0,.485);t.rotation.z=up?Math.PI*1.1:Math.PI*.1;t.rotation.x=up?.25:.3;return t};this.sm=arc(1);this.fr=arc(0);this.fl=mesh(new THREE.CapsuleGeometry(.02,.16,4,8),0x5a1420,h,0,-.27,.5);this.fl.rotation.z=Math.PI/2;
  o.hairF&&o.hairF(h,mat(o.hair,.75),this);
  const am=mat(o.bare?o.skin:o.top),lm=mat(o.leg);
  this.arms=[-1,1].map(s=>({s,l:new Limb(b,am,o.sleeve,.33),hand:ball(b,S,.115,0,0,0),cuff:ball(b,am,o.sleeve*1.18,0,0,0)}));
  this.legs=[-1,1].map(s=>({s,l:new Limb(g,lm,o.legR,.33),shoe:ball(g,o.shoe,.15,0,0,0,1,.68,1.5)}));
  g.scale.setScalar(o.h);this.o=o;this.pose({})}
 pose(p){const o=this.o;p={y:0,lean:0,tilt:0,hx:0,hy:0,hz:0,L:[-.55,.62,.12],R:[.55,.62,.12],lx:0,ly:0,lid:.12,brow:0,browY:0,mouth:'smile',open:0,wide:1,walk:null,squash:0,pup:1,...p};this.p=p;
  const w=p.walk;let bob=0,fL=[-.17,.1,.05],fR=[.17,.1,.05];
  if(w!=null){const f=a=>[0,.1+Math.max(0,Math.cos(a))*.17,Math.sin(a)*.3];const a=f(w),c=f(w+Math.PI);fL[1]=a[1];fL[2]=a[2];fR[1]=c[1];fR[2]=c[2];bob=Math.abs(Math.cos(w))*.05}
  if(p.sit){fL=[-.2,.12,.5];fR=[.2,.12,.5]}
  const by=p.y+bob;this.body.position.y=by-p.squash*.1;this.body.rotation.set(p.lean,0,p.tilt);this.body.scale.set(1+p.squash*.08,1-p.squash*.1,1+p.squash*.08);
  this.hd.rotation.set(p.hx,p.hy,p.hz);
  for(const a of this.arms){const T=a.s<0?p.L:p.R;const S=V(a.s*.37*Math.min(o.w,1.3),1.27,0);const[E,d]=a.l.set(S,V(...T),V(a.s*.9,-.5,-.55));
   const bag=o.baggy;if(bag){a.cuff.position.copy(E).addScaledVector(d,.02);a.cuff.scale.set(o.sleeve*1.15,o.sleeve*1.15,o.sleeve*1.15);a.hand.position.copy(E).addScaledVector(d,.1);a.hand.scale.setScalar(.085)}
   else{a.cuff.position.copy(E);a.hand.position.copy(E).addScaledVector(d,.07)}a.H=a.hand.position}
  for(const l of this.legs){const f=l.s<0?fL:fR;const lift=p.jump||0;l.l.set(V(l.s*.17*Math.min(o.w,1.25),.68+by*(p.sit?1:1),0),V(f[0]*(o.baggy?1.2:1),f[1]+lift,f[2]),V(0,0,1));l.shoe.position.set(f[0]*(o.baggy?1.2:1),f[1]-.0+lift,f[2]+.07)}
  for(const e of this.eyes){e.p.position.set(p.lx*.07,p.ly*.075,.075);const k=p.pup;e.p.scale.set(.075*k,.083*k,.038);e.gl.position.set(p.lx*.07+.025,p.ly*.075+.03,.115);e.e.scale.set(p.wide,p.wide,1);
   e.lid.rotation.x=p.lid<.4?lerp(-1.6,-.2,p.lid/.4):lerp(-.2,1.05,cl((p.lid-.4)/.6));e.br.position.z=.52-.04*p.browY;e.br.position.y=.3+p.browY*.09+(p.wide-1)*.15;e.br.rotation.z=Math.PI/2+e.s*(p.brow*.5-.08)}
  const op=p.open;this.m.visible=this.tg.visible=this.teeth.visible=op>.08;this.m.scale.set(.1+.05*op*(p.mouth=='smile'?1.4:.6),.03+.12*op,.05);this.m.position.y=-.27;this.tg.position.y=-.27-.07*op;this.tg.scale.set(.065,.03*op+.01,.035);this.teeth.position.y=-.27+.085*op;this.teeth.scale.set(.7+.4*op,op>.35?1:.01,1);
  const sh=op<=.08;this.sm.visible=sh&&p.mouth=='smile';this.fr.visible=sh&&p.mouth=='frown';this.fl.visible=sh&&p.mouth=='flat';this.sm.position.y=-.2;this.fr.position.y=-.36;
  return this}
 at(x,y,z,r=0){this.g.position.set(x,y,z);this.g.rotation.set(0,r,0);return this}
}
// hair
const curls=(h,m)=>{for(let i=0;i<26;i++){const a=i*2.4,q=i/26,y=.62-q*.5,r=Math.sqrt(Math.max(0,.36-(y-.05)**2))*.95;const x=Math.cos(a)*r,z=Math.sin(a)*r-.08;if(z>.18&&y<.5)continue;ball(h,m,.17,x,y-.08,z)}for(let i=0;i<5;i++)ball(h,m,.13,-.28+i*.14,.52+Math.sin(i*2)*.03,.26)};
const bun=(h,m)=>{const c=mesh(new THREE.SphereGeometry(.59,28,16,0,Math.PI*2,0,Math.PI*.5),m,h,0,.05,-.05);c.rotation.x=-.72;ball(h,m,.56,0,.02,-.12,1.02,1,.9);ball(h,m,.24,0,.66,-.2);const t=mesh(new THREE.TorusGeometry(.17,.045,8,20),0xff5d8f,h,0,.53,-.17);t.rotation.x=Math.PI/2-.2;for(const s of[-1,1]){const k=ball(h,m,.1,s*.47,.02,.22,.6,2.4,.7);k.rotation.z=s*.12;ball(h,mat(0xffd24a,.25,{metalness:.6}),.05,s*.6,-.2,.02)}};
const buzz=(h,m)=>{const c=mesh(new THREE.SphereGeometry(.57,28,16,0,Math.PI*2,0,Math.PI*.42),m,h,0,.01,-.03);c.rotation.x=-.2;const t=mesh(new THREE.TorusGeometry(.545,.055,10,40),0xff7a1a,h,0,.3,-.03);t.rotation.x=Math.PI/2-.2;t.scale.set(.94,.92,1.3);0&&(t.rotation.x=0);};
const swoop=(h,m)=>{const c=mesh(new THREE.SphereGeometry(.585,28,16,0,Math.PI*2,0,Math.PI*.5),m,h,0,.04,-.05);c.rotation.x=-.7;for(let i=0;i<5;i++){const q=ball(h,m,.17,-.3+i*.15,.53+i*.02,.2,1.1,.7,1);q.rotation.z=.4}};
const longh=(h,m)=>{swoop(h,m);for(const s of[-1,1])ball(h,m,.22,s*.44,-.3,-.12,.8,2.1,1);ball(h,m,.45,0,-.3,-.25,1,1.3,.6)};
const afro=(h,m)=>{ball(h,m,.68,0,.24,-.16,1.05,.95,.95)};
const phones=(h,m)=>{swoop(h,m);const t=mesh(new THREE.TorusGeometry(.62,.05,10,30,Math.PI),0x222233,h,0,.05,0);for(const s of[-1,1]){const e=cyl(h,0x19e3ff,.2,.14,s*.62,0,0);e.rotation.z=Math.PI/2}const g=box(h,mat(0x111118,.1),.82,.24,.1,0,.08,.55,.08);};
const topper=(h,m)=>{const c=mesh(new THREE.SphereGeometry(.57,28,16,0,Math.PI*2,0,Math.PI*.5),m,h,0,.0,-.05);c.rotation.x=-.3;const g=new THREE.Group();h.add(g);g.position.set(0,.42,-.03);g.rotation.x=-.08;cyl(g,0x17172a,.62,.05,0,0,0);cyl(g,0x17172a,.4,.62,0,.32,0);cyl(g,0x86bdf0,.41,.1,0,.1,0);for(const s of[-1,1]){const k=ball(h,m,.1,s*.1,-.185,.53,1.3,.45,.5);k.rotation.z=s*.35;ball(h,m,.045,s*.24,-.13,.5)}};
const texs=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
const sign=(p,w,h,x,y,z,f,em=0)=>{const t=texs(Math.round(w*300),Math.round(h*300),f);const o=mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:t,roughness:.8,...(em?{emissive:0xffffff,emissiveMap:t,emissiveIntensity:em}:{})}),p,x,y,z);o.castShadow=false;return o};
const txt=(c,s,x,y,px,col,al='center')=>{c.font=`${px}px Lilita`;c.fillStyle=col;c.textAlign=al;c.textBaseline='middle';c.fillText(s,x,y)};
const room=(wall,floor,o={})=>{const g=new THREE.Group();scene.add(g);const f=mesh(new THREE.PlaneGeometry(40,40),mat(floor,o.fr??.7),g);f.rotation.x=-Math.PI/2;f.castShadow=false;const z=o.z??-4;const w=box(g,wall,30,14,.3,0,7,z-.15);w.castShadow=false;box(g,o.trim??0xffffff,30,.3,.12,0,.15,z+.06,.03);return g};
const conf=new THREE.InstancedMesh(new THREE.PlaneGeometry(.1,.16),new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.6}),160);for(let i=0;i<160;i++)conf.setColorAt(i,new THREE.Color([0xff5d8f,0xffd24a,0x4ad9ff,0x7cf28a,0xffffff][i%5]));conf.frustumCulled=false;scene.add(conf);
const spot=new THREE.Mesh(new THREE.ConeGeometry(1.35,8,40,1,true),new THREE.MeshBasicMaterial({color:0xfff2c0,transparent:true,opacity:.13,side:THREE.DoubleSide,depthWrite:false}));scene.add(spot);const pool=new THREE.Mesh(new THREE.CircleGeometry(1.35,40),new THREE.MeshBasicMaterial({color:0xfff2c0,transparent:true,opacity:.28,depthWrite:false}));pool.rotation.x=-Math.PI/2;scene.add(pool);
const D=new THREE.Object3D();const confetti=(t,z=0)=>{conf.visible=true;for(let i=0;i<160;i++){const v=1.2+rnd(i)*1.1;const y=6.5-((t*v+rnd(i+50)*1.5))%7;D.position.set((rnd(i+200)-.5)*7+Math.sin(t*3+i)*.25,y,(rnd(i+400)-.5)*5+z);D.rotation.set(t*4+i,t*3+i*2,i);D.updateMatrix();conf.setMatrixAt(i,D.matrix)}conf.instanceMatrix.needsUpdate=true};
const spotAt=(x,z,o=1)=>{spot.visible=pool.visible=true;spot.position.set(x,4,z);pool.position.set(x,.03,z);spot.material.opacity=.07*o;pool.material.opacity=.28*o};
const C=(px,py,pz,tx,ty,tz,f=38,roll=0)=>{cam.position.set(px,py,pz);cam.fov=f*1.32;cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(tx,ty,tz);cam.updateProjectionMatrix()};

const fbt=new THREE.FramebufferTexture(W,H);const aaM=new THREE.ShaderMaterial({uniforms:THREE.UniformsUtils.clone(FXAAShader.uniforms),vertexShader:FXAAShader.vertexShader,fragmentShader:FXAAShader.fragmentShader,depthTest:false,depthWrite:false,toneMapped:false});aaM.uniforms.tDiffuse.value=fbt;aaM.uniforms.resolution.value.set(1/W,1/H);
const aaS=new THREE.Scene(),aaC=new THREE.OrthographicCamera(-1,1,1,-1,0,1);aaS.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),aaM));aaS.children[0].frustumCulled=false;
const draw=()=>{R.render(scene,cam);if(window.NOFX)return;R.copyFramebufferToTexture(fbt);const a=R.shadowMap.autoUpdate;R.render(aaS,aaC)};
