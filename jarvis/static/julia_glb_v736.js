/* JARVIS 7.36 — loadable GLB Julia avatar with articulated node rig and visemes. */
(async()=>{
const wrap=document.querySelector('#j729-companion .j729-avatar-wrap');if(!wrap||wrap.dataset.v736==='1')return;wrap.dataset.v736='1';
try{
 const THREE=await import('https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js');
 const {GLTFLoader}=await import('https://cdn.jsdelivr.net/npm/three@0.161.0/examples/jsm/loaders/GLTFLoader.js');
 const canvas=document.createElement('canvas');canvas.className='j735-avatar3d';canvas.setAttribute('aria-label','Julia 3D GLB articulada');wrap.prepend(canvas);
 const fallback=wrap.querySelector('svg.j729-avatar');if(fallback)fallback.classList.add('j735-fallback');
 const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));renderer.setSize(190,210,false);renderer.setClearColor(0,0);
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(32,190/210,.1,100);camera.position.set(0,.1,6.4);
 scene.add(new THREE.HemisphereLight(0xcceeff,0x172b55,2.1));
 const key=new THREE.DirectionalLight(0xffffff,2);key.position.set(3,4,6);scene.add(key);
 const fill=new THREE.PointLight(0x45dfff,1.2,10);fill.position.set(-3,1,3);scene.add(fill);
 const loader=new GLTFLoader();const gltf=await loader.loadAsync('/static/assets/julia_starter_v736.glb');
 const model=gltf.scene;model.scale.setScalar(.78);model.position.y=.1;scene.add(model);model.updateMatrixWorld(true);
 const nodes={};model.traverse(o=>{if(o.name)nodes[o.name]=o});
 // Runtime articulated rig. Meshes remain separate rigid parts in this starter asset.
 const bones={};
 function attachBone(name,position,children){
  const bone=new THREE.Group();bone.name=name;bone.position.set(...position);model.add(bone);bones[name]=bone;
  model.updateMatrixWorld(true);
  for(const n of children){const obj=nodes[n];if(obj)bone.attach(obj)}
 }
 attachBone('HeadBone',[0,.55,0],['Head','HairCap','LeftEye','RightEye','LeftPupil','RightPupil','Mouth']);
 attachBone('LeftShoulderBone',[-.48,-.62,0],['LeftArm']);
 attachBone('RightShoulderBone',[.48,-.62,0],['RightArm']);
 attachBone('LeftHipBone',[-.2,-1.55,0],['LeftLeg']);
 attachBone('RightHipBone',[.2,-1.55,0],['RightLeg']);
 const eyeL=nodes.LeftEye,eyeR=nodes.RightEye,mouth=nodes.Mouth;
 const pupils=[nodes.LeftPupil,nodes.RightPupil].filter(Boolean);
 let expression='neutral',talking=false,viseme='rest',lookX=0,lookY=0,waveAt=0;
 const originalMouth=mouth?mouth.scale.clone():new THREE.Vector3(.09,.025,.025);
 function setExpression(v){expression=['neutral','happy','thinking','concerned','wave'].includes(v)?v:'neutral';if(expression==='wave')waveAt=performance.now();}
 function setViseme(v){viseme=v;talking=v!=='rest'}
 function talk(v){talking=!!v;if(!talking)setViseme('rest')}
 function speakSegment(text,index,length){
  const segment=(text||'').slice(index,index+Math.max(1,length||1)).toLowerCase();
  const ch=segment.trim().charAt(0);
  const map={a:'aa',á:'aa',ã:'aa',e:'ee',é:'ee',i:'ee',o:'oh',ó:'oh',u:'oo',b:'mbp',p:'mbp',m:'mbp',f:'fv',v:'fv'};
  setViseme(map[ch]||'etc');
 }
 window.Julia3D={expression:setExpression,talk,speakSegment,viseme:setViseme,available:true,model:'julia_starter_v736.glb',expressions:['neutral','happy','thinking','concerned','wave']};
 wrap.addEventListener('pointermove',e=>{const r=wrap.getBoundingClientRect();lookX=((e.clientX-r.left)/r.width-.5)*2;lookY=((e.clientY-r.top)/r.height-.5)*2});
 let nextBlink=performance.now()+1800,blinkUntil=0;
 const clock=new THREE.Clock();
 function animate(now){requestAnimationFrame(animate);const t=clock.getElapsedTime();
  model.position.y=.1+Math.sin(t*1.4)*.025;
  if(bones.HeadBone){bones.HeadBone.rotation.y=lookX*.18+Math.sin(t*.55)*.025;bones.HeadBone.rotation.x=-lookY*.07+(expression==='thinking'?.09:expression==='concerned'?.13:0);bones.HeadBone.rotation.z=expression==='concerned'?.07:expression==='thinking'?-.05:0}
  if(now>nextBlink){blinkUntil=now+130;nextBlink=now+2100+Math.random()*2100}
  const blink=now<blinkUntil;
  [eyeL,eyeR].forEach(e=>{if(e)e.scale.y=blink?.25:1});
  pupils.forEach(p=>{p.position.x+=lookX*.0008;p.position.y+=-lookY*.0005});
  if(bones.LeftShoulderBone)bones.LeftShoulderBone.rotation.z=Math.sin(t*1.2)*.035;
  if(bones.RightShoulderBone)bones.RightShoulderBone.rotation.z=Math.sin(t*1.2+.7)*.035;
  if(expression==='wave'&&bones.RightShoulderBone){const d=(now-waveAt)/1000;bones.RightShoulderBone.rotation.z=d<1.8?-.65+Math.sin(d*12)*.35:Math.sin(t*1.2+.7)*.035;if(d>1.8)expression='neutral'}
  if(mouth){const factor=viseme==='rest'?1:({aa:3.3,ee:2.0,oh:2.6,oo:1.7,mbp:.45,fv:.8,etc:1.4}[viseme]||1.3);mouth.scale.y=originalMouth.y*factor;if(expression==='happy'&&viseme==='rest')mouth.scale.y=originalMouth.y*2.2}
  renderer.render(scene,camera)
 }
 requestAnimationFrame(animate);
 const resize=new ResizeObserver(()=>{const w=Math.max(120,wrap.clientWidth);renderer.setSize(w,210,false);camera.aspect=w/210;camera.updateProjectionMatrix()});resize.observe(wrap);
}catch(err){const note=document.createElement('small');note.textContent='GLB indisponível; mantendo o avatar vetorial. Verifique conexão e suporte WebGL.';wrap.append(note)}
})();
