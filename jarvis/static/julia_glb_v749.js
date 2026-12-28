/* Julia GLB runtime 7.49: prefers the skinned GLB; retains a clearly marked visual fallback. */
(async()=>{
 const wrap=document.querySelector('#j729-companion .j729-avatar-wrap');
 if(!wrap||wrap.dataset.v749==='1')return;wrap.dataset.v749='1';
 try{
  const THREE=await import('https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js');
  const {GLTFLoader}=await import('https://cdn.jsdelivr.net/npm/three@0.161.0/examples/jsm/loaders/GLTFLoader.js');
  const canvas=document.createElement('canvas');canvas.className='j735-avatar3d';canvas.setAttribute('aria-label','Julia 3D');wrap.prepend(canvas);
  const fallback=wrap.querySelector('svg.j729-avatar');if(fallback)fallback.classList.add('j735-fallback');
  const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(32,190/210,.1,100);
  scene.add(new THREE.HemisphereLight(0xcceeff,0x172b55,2.1));
  const key=new THREE.DirectionalLight(0xffffff,2);key.position.set(3,4,6);scene.add(key);
  const fill=new THREE.PointLight(0x45dfff,1.2,10);fill.position.set(-3,1,3);scene.add(fill);
  const loader=new GLTFLoader();let gltf,rigged=true,modelUrl='/static/assets/julia_functional_v749.glb';
  try{gltf=await loader.loadAsync(modelUrl)}catch(_){rigged=false;modelUrl='/static/assets/julia_starter_v736.glb';gltf=await loader.loadAsync(modelUrl)}
  const model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);
  const bounds=new THREE.Box3().setFromObject(model),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
  const modelScale=2.45/Math.max(size.y,0.001);model.scale.setScalar(modelScale);model.position.copy(center).multiplyScalar(-modelScale);model.position.y+=.02;
  camera.position.set(0,0,Math.max(4.6,size.y*2.0));camera.lookAt(0,0,0);
  const w=Math.max(120,wrap.clientWidth||190);renderer.setSize(w,210,false);camera.aspect=w/210;camera.updateProjectionMatrix();
  const mixer=new THREE.AnimationMixer(model),clips=gltf.animations||[],actions={};
  for(const clip of clips)actions[clip.name]=mixer.clipAction(clip);
  const idle=clips.find(c=>c.name.includes('Idle_Breathing'));if(idle){actions[idle.name].reset().setLoop(THREE.LoopRepeat).play()}
  const morphs=[];model.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary&&o.morphTargetInfluences)morphs.push(o)});
  function setMorph(name,value){for(const mesh of morphs){const ix=mesh.morphTargetDictionary[name];if(ix!==undefined)mesh.morphTargetInfluences[ix]=value}}
  function playClip(part){const clip=clips.find(c=>c.name.includes(part));if(!clip)return false;const a=actions[clip.name];a.reset().setLoop(THREE.LoopOnce,1);a.clampWhenFinished=true;a.play();return true}
  let expression='neutral',talking=false,lookX=0,lookY=0,nextBlink=performance.now()+1800,blinkUntil=0;
  function setExpression(v){expression=['neutral','happy','thinking','concerned','wave'].includes(v)?v:'neutral';setMorph('smile',expression==='happy'?0.85:0);if(expression==='wave')playClip('Greeting_Wave')}
  function setViseme(v){const names=['viseme_A','viseme_E','viseme_O','viseme_MBP','viseme_FV'];names.forEach(n=>setMorph(n,0));const map={aa:'viseme_A',ee:'viseme_E',oh:'viseme_O',oo:'viseme_O',mbp:'viseme_MBP',fv:'viseme_FV'};if(map[v])setMorph(map[v],1);talking=v!=='rest'}
  function talk(v){talking=!!v;if(!talking)setViseme('rest')}
  function speakSegment(text,index,length){const ch=(text||'').slice(index,index+Math.max(1,length||1)).trim().toLowerCase().charAt(0);const map={a:'aa',á:'aa',ã:'aa',e:'ee',é:'ee',i:'ee',o:'oh',ó:'oh',u:'oo',b:'mbp',p:'mbp',m:'mbp',f:'fv',v:'fv'};setViseme(map[ch]||'rest')}
  window.Julia3D={expression:setExpression,talk,speakSegment,viseme:setViseme,available:true,rigged,model:modelUrl,clips:clips.map(c=>c.name),expressions:['neutral','happy','thinking','concerned','wave']};
  wrap.addEventListener('pointermove',e=>{const r=wrap.getBoundingClientRect();lookX=((e.clientX-r.left)/r.width-.5)*2;lookY=((e.clientY-r.top)/r.height-.5)*2});
  const clock=new THREE.Clock();function animate(now){requestAnimationFrame(animate);const dt=Math.min(clock.getDelta(),.05);mixer.update(dt);
   if(now>nextBlink){blinkUntil=now+130;nextBlink=now+2100+Math.random()*2100}const blink=now<blinkUntil;
   setMorph('blink_L',blink?1:0);setMorph('blink_R',blink?1:0);
   const head=model.getObjectByName('head')||model.getObjectByName('Head');if(head&&!rigged){head.rotation.y=lookX*.12;head.rotation.x=-lookY*.05}
   if(!rigged){model.rotation.y=lookX*.06;model.position.y=.02+Math.sin(clock.elapsedTime*1.4)*.02}
   renderer.render(scene,camera)}requestAnimationFrame(animate);
  const resize=new ResizeObserver(()=>{const width=Math.max(120,wrap.clientWidth);renderer.setSize(width,210,false);camera.aspect=width/210;camera.updateProjectionMatrix()});resize.observe(wrap);
  if(!rigged){const note=document.createElement('small');note.textContent='Julia está usando o modelo visual de compatibilidade. O GLB com esqueleto e animações ainda não foi instalado.';wrap.append(note)}
 }catch(err){const note=document.createElement('small');note.textContent='Avatar 3D indisponível; mantendo a interface vetorial.';wrap.append(note);console.warn('Julia GLB runtime:',err)}
})();
