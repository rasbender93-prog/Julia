/* Julia 3D procedural anime avatar — Three.js. */
(async()=>{
const wrap=document.querySelector('#j729-companion .j729-avatar-wrap');if(!wrap||wrap.dataset.j735==='1')return;wrap.dataset.j735='1';
try{
 const THREE=await import('https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js');
 const canvas=document.createElement('canvas');canvas.className='j735-avatar3d';canvas.setAttribute('aria-label','Avatar tridimensional da Julia');wrap.prepend(canvas);
 const old=wrap.querySelector('svg.j729-avatar');if(old)old.classList.add('j735-fallback');
 const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.6));renderer.setSize(190,210,false);renderer.setClearColor(0x000000,0);
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(32,190/210,.1,100);camera.position.set(0,1.15,6.5);
 scene.add(new THREE.HemisphereLight(0xcceeff,0x172b55,2));
 const key=new THREE.DirectionalLight(0xffffff,2.2);key.position.set(3,5,6);scene.add(key);
 const fill=new THREE.PointLight(0x45dfff,1.3,10);fill.position.set(-3,1,3);scene.add(fill);
 const mat=(color,metalness=0,roughness=.45)=>new THREE.MeshStandardMaterial({color,metalness,roughness});
 const skin=mat(0xffd9d3),hair=mat(0x568bd5,.35,.25),hairLight=mat(0x9cecff,.25,.3),coat=mat(0x70c9e7,.3,.35),white=mat(0xf4fbff),iris=mat(0x1e9ed0,.2,.2),dark=mat(0x172a49),mouthMat=mat(0x9c506b);
 const group=new THREE.Group();scene.add(group);
 const torso=new THREE.Mesh(new THREE.CapsuleGeometry(.48,.85,5,12),coat);torso.position.y=-1.05;group.add(torso);
 const collar=new THREE.Mesh(new THREE.ConeGeometry(.28,.42,4),white);collar.position.set(0,-.65,.34);collar.rotation.z=Math.PI;group.add(collar);
 const neck=new THREE.Mesh(new THREE.CylinderGeometry(.17,.18,.35,16),skin);neck.position.y=-.25;group.add(neck);
 const head=new THREE.Group();head.position.y=.62;group.add(head);
 const face=new THREE.Mesh(new THREE.SphereGeometry(.78,32,24),skin);face.scale.set(.82,1.05,.72);head.add(face);
 const cap=new THREE.Mesh(new THREE.SphereGeometry(.83,32,20,0,Math.PI*2,0,Math.PI*.58),hair);cap.position.set(0,.17,-.02);cap.scale.set(1.02,1.05,.95);head.add(cap);
 for(let i=0;i<5;i++){const bang=new THREE.Mesh(new THREE.SphereGeometry(.27,16,12),i%2?hair:hairLight);bang.scale.set(.7,1.6,.42);bang.position.set((i-2)*.22,.57-Math.abs(i-2)*.07,.52);bang.rotation.z=(i-2)*-.18;head.add(bang)}
 for(const side of [-1,1]){const lock=new THREE.Mesh(new THREE.CapsuleGeometry(.13,.95,4,10),hair);lock.position.set(side*.69,-.18,.02);lock.rotation.z=side*-.14;head.add(lock)}
 const eyes=[];
 for(const x of [-.31,.31]){
  const eye=new THREE.Group();eye.position.set(x,.03,.57);head.add(eye);
  const sclera=new THREE.Mesh(new THREE.SphereGeometry(.19,20,16),white);sclera.scale.set(1,.76,.45);eye.add(sclera);
  const pupil=new THREE.Mesh(new THREE.SphereGeometry(.105,18,14),iris);pupil.position.set(0,-.01,.075);eye.add(pupil);
  const shine=new THREE.Mesh(new THREE.SphereGeometry(.045,12,10),white);shine.position.set(-.035,.045,.15);eye.add(shine);
  const lid=new THREE.Mesh(new THREE.SphereGeometry(.2,18,12),hair);lid.scale.set(1,.08,.45);lid.position.y=.13;lid.visible=false;eye.add(lid);
  eyes.push({eye,lid,pupil});
 }
 const mouth=new THREE.Mesh(new THREE.SphereGeometry(.095,16,12),mouthMat);mouth.scale.set(1,.16,.45);mouth.position.set(0,-.36,.58);head.add(mouth);
 const brows=[];for(const x of [-.31,.31]){const b=new THREE.Mesh(new THREE.BoxGeometry(.25,.035,.035),hair);b.position.set(x,.29,.58);head.add(b);brows.push(b)}
 const arms=[];for(const side of [-1,1]){const pivot=new THREE.Group();pivot.position.set(side*.43,-.62,0);group.add(pivot);const arm=new THREE.Mesh(new THREE.CapsuleGeometry(.105,.55,4,10),coat);arm.position.set(side*.12,-.36,0);arm.rotation.z=side*-.25;pivot.add(arm);const hand=new THREE.Mesh(new THREE.SphereGeometry(.12,14,12),skin);hand.position.set(side*.19,-.68,.02);pivot.add(hand);arms.push(pivot)}
 const glow=new THREE.Mesh(new THREE.TorusGeometry(1.1,.012,6,64),mat(0x55dfff,.5,.3));glow.position.y=-1.72;glow.rotation.x=Math.PI/2;group.add(glow);
 let speaking=false,expressionName='neutral',blinkUntil=0,blinkNext=performance.now()+2200,waveStart=0;
 function expression(v){expressionName=v;if(v==='happy'){mouth.scale.y=.45;brows.forEach(b=>b.rotation.z=0)}else if(v==='thinking'){brows[0].rotation.z=.22;brows[1].rotation.z=-.05}else{mouth.scale.y=.16;brows.forEach(b=>b.rotation.z=0)}if(v==='wave')waveStart=performance.now()}
 function talk(v){speaking=!!v;if(!speaking)mouth.scale.y=expressionName==='happy'?.45:.16}
 window.Julia3D={expression,talk};
 const pointer={x:0,y:0};wrap.addEventListener('pointermove',e=>{const r=wrap.getBoundingClientRect();pointer.x=((e.clientX-r.left)/r.width-.5)*2;pointer.y=((e.clientY-r.top)/r.height-.5)*2});
 const clock=new THREE.Clock();
 function animate(now){requestAnimationFrame(animate);const t=clock.getElapsedTime();group.position.y=Math.sin(t*1.5)*.035;head.rotation.y=pointer.x*.18+Math.sin(t*.6)*.025;head.rotation.x=-pointer.y*.08;
  if(now>blinkNext){blinkUntil=now+135;blinkNext=now+2200+Math.random()*2400}
  const blink=now<blinkUntil;eyes.forEach(({eye,lid,pupil})=>{lid.visible=blink;pupil.position.x=pointer.x*.035;pupil.position.y=-.01-pointer.y*.025});
  if(speaking){mouth.scale.y=.16+Math.abs(Math.sin(t*12))*.55;mouth.scale.x=.8+Math.abs(Math.sin(t*8))*.35}
  else if(expressionName!=='happy')mouth.scale.y=.16;
  if(waveStart){const d=(now-waveStart)/1000;if(d<1.8)arms[1].rotation.z=Math.sin(d*12)*.65;else{arms[1].rotation.z=0;waveStart=0}}
  renderer.render(scene,camera)
 }
 requestAnimationFrame(animate);
 const resize=new ResizeObserver(()=>{const w=Math.max(120,wrap.clientWidth),h=210;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()});resize.observe(wrap);
}catch(e){const svg=wrap.querySelector('svg.j729-avatar');if(svg)svg.classList.remove('j735-fallback');const note=document.createElement('small');note.textContent='Avatar 3D indisponível; mantendo avatar vetorial. Verifique a conexão com a biblioteca Three.js.';wrap.append(note)}
})();
