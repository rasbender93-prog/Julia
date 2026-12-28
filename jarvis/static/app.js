let token = sessionStorage.getItem("jarvis_token") || "";
const $ = id => document.getElementById(id);
const endpointInput = $("apiBase");
function normalizedBase(){
  const raw=(endpointInput?.value||localStorage.getItem("jarvis_api_base")||window.location.origin).trim();
  if(!raw) return window.location.origin;
  const u=new URL(raw,window.location.origin);
  if(!["http:","https:"].includes(u.protocol) || u.username || u.password || u.search || u.hash) throw new Error("Endereço do servidor inválido. Use HTTP(S), sem usuário, senha ou parâmetros.");
  return u.origin;
}
let apiBase=localStorage.getItem("jarvis_api_base") || window.location.origin;
if(endpointInput)endpointInput.value=apiBase;
if(token && $("token"))$("token").value=token;
function authHeaders(){return {"Authorization":"Bearer "+token,"Content-Type":"application/json"}}
async function api(path, options={}) {
  const response = await fetch(apiBase+path,{...options,headers:{...authHeaders(),...(options.headers||{})},cache:"no-store"});
  const data = await response.json().catch(()=>({detail:"Resposta inválida"}));
  if(!response.ok) throw new Error(data.detail || response.statusText);
  return data;
}
function status(text,ok=false){$("status").textContent=(ok?"● ":"● ")+text;$("status").style.color=ok?"#73e6ad":"#ffcf73"}
function bubble(text,role){const el=document.createElement("div");el.className="bubble "+role;el.textContent=text;$("chat").appendChild(el);$("chat").scrollTop=$("chat").scrollHeight}
$("connect").onclick=async()=>{
  try{
    apiBase=normalizedBase();localStorage.setItem("jarvis_api_base",apiBase);
    token=$("token").value.trim()||token;if(!token)throw new Error("Informe o token de acesso configurado no computador matriz.");
    const r=await api("/api/status");sessionStorage.setItem("jarvis_token",token);
    const net=await api("/api/system/connectivity");
    status("Conectado · "+r.hardware.system,true);$("hardwareInfo").textContent=JSON.stringify(r,null,2);
    $("connectivityInfo").textContent=`JARVIS ${net.version} · ${net.server_role}\nArmazenamento: ${net.storage}\nAcesso: ${net.client_access}\nNuvem: ${net.cloud_model}\nSincronização: ${net.sync_mode}\nServiços: `+Object.entries(net.services).map(([k,v])=>k+": "+(v?"disponível":"não configurado")).join(" · ");
    bubble("Conexão estabelecida. Este dispositivo está conectado ao computador matriz.","assistant");loadLanguage();refreshOrchestration();checkMedia();loadMediaHistory();
  }catch(e){status("Falha de conexão");$("connectivityInfo").textContent=e.message;alert(e.message)}
};
$("resetEndpoint")?.addEventListener("click",()=>{apiBase=window.location.origin;endpointInput.value=apiBase;localStorage.setItem("jarvis_api_base",apiBase)});
window.addEventListener("online",()=>status("Rede disponível; reconecte para validar o servidor"));
window.addEventListener("offline",()=>status("Sem conexão de rede"));
$("chatForm").onsubmit=async e=>{
  e.preventDefault();const message=$("message").value.trim();if(!message)return;
  bubble(message,"user");$("message").value="";
  try{const r=await api("/api/chat",{method:"POST",body:JSON.stringify({message,provider:$("provider").value})});bubble(r.answer,"assistant")}
  catch(e){bubble("Erro: "+e.message,"assistant")}
};
$("hardware").onclick=async()=>{
  try{const r=await api("/api/status");$("hardwareInfo").textContent=JSON.stringify(r.hardware,null,2)+"\nProvedores: "+r.providers.join(", ")+"\nAplicativos autorizados: "+r.allowed_apps.join(", ")+"\nOpenClaude instalado: "+(r.integrations?.openclaude?.available?"sim":"não")}
  catch(e){alert(e.message)}
};
$("capture").onclick=async()=>{
  try{const r=await api("/api/screen");$("screenImage").src="data:image/jpeg;base64,"+r.image;$("screenImage").hidden=false}
  catch(e){alert(e.message)}
};
$("launch").onclick=async()=>{
  const app_name=$("appName").value.trim();if(!app_name)return;
  try{
    const proposal=await api("/api/launch",{method:"POST",body:JSON.stringify({app_name,confirmed:false})});
    if(proposal.approval_required && confirm(proposal.message+"\n\nDeseja autorizar?")){
      const done=await api("/api/launch",{method:"POST",body:JSON.stringify({app_name,confirmed:true})});
      $("launchResult").textContent=done.result;
    } else $("launchResult").textContent="Ação cancelada.";
  }catch(e){$("launchResult").textContent="Erro: "+e.message}
};

function kaggleArgs(){return {username:$('kaggleUser').value.trim(),slug:$('kaggleSlug').value.trim()}}
$('kaggleCheck').onclick=async()=>{try{$('kaggleStatus').textContent=JSON.stringify(await api('/api/cloud/kaggle/status'),null,2)}catch(e){$('kaggleStatus').textContent=e.message}};
$('kagglePrepare').onclick=async()=>{try{const r=await api('/api/cloud/kaggle/prepare',{method:'POST',body:JSON.stringify({...kaggleArgs(),accelerator:$('kaggleGpu').value})});$('kaggleResult').textContent=JSON.stringify(r,null,2)}catch(e){$('kaggleResult').textContent=e.message}};
$('kaggleSubmit').onclick=async()=>{if(!confirm('Enviar o notebook diagnóstico ao Kaggle? Isso consumirá recursos/quota da sua conta.'))return;try{const r=await api('/api/cloud/kaggle/submit',{method:'POST',body:JSON.stringify({...kaggleArgs(),confirmed:true})});$('kaggleResult').textContent=JSON.stringify(r,null,2)}catch(e){$('kaggleResult').textContent=e.message}};
$('kaggleJobStatus').onclick=async()=>{try{$('kaggleResult').textContent=JSON.stringify(await api('/api/cloud/kaggle/status',{method:'POST',body:JSON.stringify(kaggleArgs())}),null,2)}catch(e){$('kaggleResult').textContent=e.message}};
$('kaggleOutput').onclick=async()=>{try{$('kaggleResult').textContent=JSON.stringify(await api('/api/cloud/kaggle/output',{method:'POST',body:JSON.stringify(kaggleArgs())}),null,2)}catch(e){$('kaggleResult').textContent=e.message}};
$('gameTest').onclick=async()=>{if(!confirm('O jogo está aberto e é seu, está em ambiente de teste ou é uma partida offline?'))return;try{const keys=$('gameKeys').value.split(',').map(x=>x.trim().toLowerCase()).filter(Boolean);const r=await api('/api/games/test-input',{method:'POST',body:JSON.stringify({keys,duration_seconds:Number($('gameDuration').value),confirmed:true,offline_or_owned:$('gameOffline').checked,nonviolent_game:$('gameNonviolent').checked})});$('gameResult').textContent=JSON.stringify(r,null,2)}catch(e){$('gameResult').textContent=e.message}};


$('cyberAudit').onclick=async()=>{try{$('cyberResult').textContent=JSON.stringify(await api('/api/cyber/audit'),null,2)}catch(e){$('cyberResult').textContent=e.message}};
$('incidentPlan').onclick=async()=>{try{$('cyberResult').textContent=JSON.stringify(await api('/api/cyber/incident-plan',{method:'POST',body:JSON.stringify({summary:$('incidentSummary').value})}),null,2)}catch(e){$('cyberResult').textContent=e.message}};
$('simStep').onclick=async()=>{try{const body={x:Number($('simX').value),y:Number($('simY').value),dx:Number($('simDx').value),dy:Number($('simDy').value)};const r=await api('/api/robotics/simulate',{method:'POST',body:JSON.stringify(body)});$('simX').value=r.position.x;$('simY').value=r.position.y;$('roboticsResult').textContent=JSON.stringify(r,null,2)}catch(e){$('roboticsResult').textContent=e.message}};
$('researchMap').onclick=async()=>{try{$('researchResult').textContent=JSON.stringify(await api('/api/academic/research-map'),null,2)}catch(e){$('researchResult').textContent=e.message}};
function point(id){const p=$(id).value.split(',').map(Number);if(p.length!==2||p.some(v=>!Number.isFinite(v)))throw new Error('Informe coordenadas no formato x,y.');return p}
$('calcAngle').onclick=async()=>{try{const body={a:point('pointA'),b:point('pointB'),c:point('pointC')};$('biomechResult').textContent=JSON.stringify(await api('/api/biomechanics/angle',{method:'POST',body:JSON.stringify(body)}),null,2)}catch(e){$('biomechResult').textContent=e.message}};
$('weeklyReview').onclick=async()=>{try{$('weeklyResult').textContent=JSON.stringify(await api('/api/maintenance/weekly',{method:'POST',body:'{}'}),null,2)}catch(e){$('weeklyResult').textContent=e.message}};

// JARVIS Hive: task proposals are durable; approval does not start a process.
const agentLabels = {};
async function refreshOrchestration(){
  try{
    const [agents,tasks]=await Promise.all([api('/api/orchestration/agents'),api('/api/orchestration/tasks')]);
    const roster=$('agentRoster'); roster.replaceChildren();
    const selector=$('taskAgent'); const previous=selector.value; selector.innerHTML='<option value="">Recomendação automática</option>';
    agents.agents.forEach(a=>{
      agentLabels[a.id]=a.name;
      const card=document.createElement('div'); card.className='agent-card';
      const name=document.createElement('strong'); name.textContent=a.name+' · '+a.role;
      const desc=document.createElement('p'); desc.textContent=a.description;
      const caps=document.createElement('small'); caps.textContent=a.capabilities.join(' · ')+' | '+(a.execution_enabled?'runtime limitado: testes locais':'sem executor');
      card.append(name,desc,caps); roster.append(card);
      const option=document.createElement('option'); option.value=a.id; option.textContent=a.name; selector.append(option);
    });
    selector.value=previous;
    const board=$('taskBoard'); board.replaceChildren();
    if(!tasks.tasks.length){const empty=document.createElement('p');empty.className='muted';empty.textContent='Nenhuma tarefa proposta ainda.';board.append(empty)}
    tasks.tasks.forEach(t=>{
      const card=document.createElement('article');card.className='task-card';
      const title=document.createElement('strong');title.textContent=t.title;
      const meta=document.createElement('p');meta.textContent=`${agentLabels[t.assigned_to]||t.assigned_to} · ${t.priority} · ${t.status}`;
      const desc=document.createElement('p');desc.textContent=t.description||'Sem descrição.';
      const note=document.createElement('small');note.textContent=t.status==='proposed'?'Aguardando aprovação humana.':(t.status==='approved'?'Plano aprovado. Ações disponíveis dependem do agente.':(t.status==='review'?'Execução concluída; aguardando revisão humana.':(t.status==='blocked'?'Execução bloqueada ou falhou.':'Estado registrado.')));
      card.append(title,meta,desc,note);
      if(t.status==='proposed'){
        const approve=document.createElement('button');approve.textContent='Aprovar plano';
        approve.onclick=async()=>{if(!confirm('Aprovar o plano? Nenhum processo será iniciado automaticamente.'))return;try{await api(`/api/orchestration/tasks/${t.id}/approve`,{method:'POST',body:'{}'});await refreshOrchestration()}catch(e){alert(e.message)}};
        const cancel=document.createElement('button');cancel.textContent='Cancelar';cancel.className='secondary';
        cancel.onclick=async()=>{try{await api(`/api/orchestration/tasks/${t.id}/state`,{method:'POST',body:JSON.stringify({state:'cancelled',note:'Cancelada pelo usuário'})});await refreshOrchestration()}catch(e){alert(e.message)}};
        card.append(approve,cancel);
      }
      if(t.status==='approved' && ['developer','reviewer'].includes(t.assigned_to)){
        const run=document.createElement('button');run.textContent='Executar testes do projeto';
        run.onclick=async()=>{if(!confirm('Executar a suíte fixa pytest do repositório? A ação não executa o texto da tarefa nem usa shell.'))return;run.disabled=true;try{const r=await api(`/api/orchestration/tasks/${t.id}/execute`,{method:'POST',body:JSON.stringify({action:'pytest_suite',confirmed:true})});$('taskFeedback').textContent=`Testes: ${r.status} · código ${r.exit_code}\n${r.stdout||r.stderr}`;await refreshOrchestration()}catch(e){$('taskFeedback').textContent=e.message}finally{run.disabled=false}};card.append(run);
      }
      board.append(card);
    });
  }catch(e){$('taskFeedback').textContent='Falha ao atualizar central: '+e.message}
}
$('refreshOrchestration').onclick=refreshOrchestration;
$('createTask').onclick=async()=>{
  const title=$('taskTitle').value.trim(); if(title.length<3){$('taskFeedback').textContent='Informe um título com pelo menos 3 caracteres.';return}
  try{
    const task=await api('/api/orchestration/tasks',{method:'POST',body:JSON.stringify({title,description:$('taskDescription').value,priority:$('taskPriority').value,assigned_to:$('taskAgent').value||null})});
    $('taskFeedback').textContent=`Tarefa ${task.id} criada como proposta. Especialista sugerido: ${agentLabels[task.suggested_agent]||task.suggested_agent}.`;
    $('taskTitle').value='';$('taskDescription').value='';await refreshOrchestration();
  }catch(e){$('taskFeedback').textContent=e.message}
};

$('cyberLearning').onclick=async()=>{try{$('cyberLearningResult').textContent=JSON.stringify(await api('/api/cyber/learning-path'),null,2)}catch(e){$('cyberLearningResult').textContent=e.message}};
$('cyberDependencies').onclick=async()=>{try{$('cyberLearningResult').textContent=JSON.stringify(await api('/api/cyber/dependencies'),null,2)}catch(e){$('cyberLearningResult').textContent=e.message}};
$('engineeringCapabilities').onclick=async()=>{try{$('engineeringResult').textContent=JSON.stringify(await api('/api/engineering/capabilities'),null,2)}catch(e){$('engineeringResult').textContent=e.message}};
$('voltageDivider').onclick=async()=>{try{const r=await api('/api/engineering/electrical/voltage-divider',{method:'POST',body:JSON.stringify({vin:Number($('vin').value),r1_ohms:Number($('r1').value),r2_ohms:Number($('r2').value)})});$('engineeringResult').textContent=JSON.stringify(r,null,2)}catch(e){$('engineeringResult').textContent=e.message}};
let latestCad='';
$('generateCad').onclick=async()=>{try{const r=await api('/api/engineering/cad/enclosure',{method:'POST',body:JSON.stringify({width_mm:Number($('cadWidth').value),depth_mm:Number($('cadDepth').value),height_mm:Number($('cadHeight').value)})});latestCad=r.source;$('engineeringResult').textContent=JSON.stringify({...r,source:'(código gerado; use Copiar código)'},null,2)+'\n\n'+r.source}catch(e){$('engineeringResult').textContent=e.message}};
$('copyCad').onclick=async()=>{if(!latestCad){$('engineeringResult').textContent='Gere um modelo antes de copiar.';return}try{await navigator.clipboard.writeText(latestCad);$('engineeringResult').textContent='Código OpenSCAD copiado.'}catch(e){$('engineeringResult').textContent='Não foi possível copiar automaticamente. Selecione o código exibido.'}};
async function loadLanguage(){try{const r=await api('/api/preferences/language');$('languageProfile').value=r.profile;$('languageResult').textContent=`Versão ${r.version} · revisão ${r.review_due?'recomendada':'em dia'} · última revisão: ${r.last_reviewed||'não registrada'}`}catch(e){$('languageResult').textContent=e.message}}
$('saveLanguage').onclick=async()=>{try{const r=await api('/api/preferences/language',{method:'PUT',body:JSON.stringify({profile:$('languageProfile').value})});$('languageResult').textContent=`Preferência salva: ${r.profile}. Versão ${r.version}.`}catch(e){$('languageResult').textContent=e.message}};
loadLanguage();


// JARVIS Media Studio: no credentials in browser; every paid generation is confirmed.
let mediaTaskId = null;
function renderMediaModels(caps){
  const surface=$('mediaSurface').value; const models=(caps.surfaces?.[surface]?.models)||[];
  const select=$('mediaModel'); select.replaceChildren();
  if(!models.length){const o=document.createElement('option');o.value='';o.textContent='Nenhum modelo autorizado';select.append(o);return}
  models.forEach(m=>{const o=document.createElement('option');o.value=m;o.textContent=m;select.append(o)});
}
async function checkMedia(){
  try{const c=await api('/api/media/capabilities');renderMediaModels(c);
    $('mediaProviderStatus').textContent=`Provedor: ${c.provider} · credenciais: ${c.configured?'configuradas':'não configuradas'} · geração: ${c.enabled?'disponível':'indisponível'}`;
    $('mediaProviderStatus').style.color=c.enabled?'#73e6ad':'#ffcf73';
  }catch(e){$('mediaProviderStatus').textContent=e.message}
}
$('mediaCheck').onclick=checkMedia;
$('mediaSurface').onchange=checkMedia;
$('mediaGenerate').onclick=async()=>{
  const surface=$('mediaSurface').value, model=$('mediaModel').value, prompt=$('mediaPrompt').value.trim();
  if(!model){$('mediaResult').textContent='Configure e autorize ao menos um modelo no .env.';return}
  if(!$('mediaConfirm').checked){$('mediaResult').textContent='Marque a confirmação de envio e possível consumo de créditos.';return}
  if(!confirm(`Enviar pedido de ${surface==='image'?'imagem':'vídeo'} ao provedor? Isso pode consumir créditos.`))return;
  $('mediaGenerate').disabled=true;$('mediaResult').textContent='Enviando solicitação…';
  try{
    const body={surface,model,prompt,aspect_ratio:$('mediaRatio').value,confirmed:true};
    if(surface==='video')body.duration_seconds=Number($('mediaDuration').value);
    const r=await api('/api/media/generate',{method:'POST',body:JSON.stringify(body)});
    mediaTaskId=r.local_id;$('mediaResult').textContent=`Tarefa registrada: ${r.local_id}
Estado inicial: ${r.status}
Use “Consultar estado” para acompanhar.`;
    const check=document.createElement('button');check.textContent='Consultar estado';check.onclick=()=>refreshMediaTask(r.local_id);$('mediaResult').append(document.createElement('br'),check);
    await loadMediaHistory();
  }catch(e){$('mediaResult').textContent='Não foi possível enviar: '+e.message}
  finally{$('mediaGenerate').disabled=false}
};
async function refreshMediaTask(id){
  try{const r=await api('/api/media/tasks/'+encodeURIComponent(id));
    $('mediaResult').textContent=`Tarefa: ${r.local_id}
Estado: ${r.status}${r.progress!==null&&r.progress!==undefined?' · '+r.progress+'%':''}${r.error?'\nErro: '+r.error:''}`;
    if(r.media_urls?.length){r.media_urls.forEach(url=>{const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Abrir resultado';$('mediaResult').append(document.createElement('br'),a)})}
    await loadMediaHistory();
  }catch(e){$('mediaResult').textContent='Falha ao consultar: '+e.message}
}
async function loadMediaHistory(){
  try{const r=await api('/api/media/history'),gallery=$('mediaGallery');gallery.replaceChildren();
    if(!r.tasks.length){gallery.textContent='Nenhum trabalho registrado.';return}
    r.tasks.forEach(t=>{const card=document.createElement('article');card.className='media-card';
      const title=document.createElement('strong');title.textContent=`${t.surface==='image'?'Imagem':'Vídeo'} · ${t.model}`;
      const state=document.createElement('p');state.textContent=`Estado: ${t.status} · ${new Date(t.submitted_at).toLocaleString()}`;
      const prompt=document.createElement('p');prompt.textContent=t.prompt;card.append(title,state,prompt);
      const check=document.createElement('button');check.className='secondary';check.textContent='Consultar estado';check.onclick=()=>refreshMediaTask(t.id);card.append(check);
      (t.media_urls||[]).forEach(url=>{const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Abrir mídia';card.append(a)});
      gallery.append(card);
    });
  }catch(e){$('mediaGallery').textContent=e.message}
}
$('mediaHistory').onclick=loadMediaHistory;
$('mediaSurface').addEventListener('change',()=>{$('mediaDurationWrap').style.display=$('mediaSurface').value==='video'?'block':'none'});
$('mediaDurationWrap').style.display='none';


$('creativeCheck')?.addEventListener('click',async()=>{try{$('creativeStatus').textContent=JSON.stringify(await api('/api/creative/capabilities'),null,2)}catch(e){$('creativeStatus').textContent=e.message}});
function fileAsDataUrl(file){return new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(new Error('Não foi possível ler a imagem.'));reader.readAsDataURL(file)})}
$('tripoGenerate')?.addEventListener('click',async()=>{
  const file=$('tripoImage').files[0];
  if(!file){$('tripoResult').textContent='Selecione uma imagem.';return}
  if(file.size>10*1024*1024){$('tripoResult').textContent='A imagem deve ter até 10 MB.';return}
  if(!$('tripoConfirm').checked){$('tripoResult').textContent='Confirme o processamento local.';return}
  $('tripoGenerate').disabled=true;$('tripoResult').textContent='Preparando imagem e verificando configuração…';
  try{const image_base64=await fileAsDataUrl(file);const r=await api('/api/creative/triposplat/generate',{method:'POST',body:JSON.stringify({filename:file.name,image_base64,gaussian_count:Number($('tripoCount').value),output_format:$('tripoFormat').value,confirmed:true})});$('tripoTask').value=r.local_id||'';$('tripoResult').textContent=JSON.stringify(r,null,2)}catch(e){$('tripoResult').textContent=e.message}finally{$('tripoGenerate').disabled=false}
});
$('tripoRefresh')?.addEventListener('click',async()=>{const id=$('tripoTask').value.trim();if(!id)return;$('tripoResult').textContent='Consultando…';try{$('tripoResult').textContent=JSON.stringify(await api('/api/creative/triposplat/tasks/'+encodeURIComponent(id)),null,2)}catch(e){$('tripoResult').textContent=e.message}});
$('cinematicPlan')?.addEventListener('click',async()=>{try{const r=await api('/api/creative/cinematic/plan',{method:'POST',body:JSON.stringify({title:$('cinematicTitle').value,topic:$('cinematicTopic').value,duration_seconds:Number($('cinematicDuration').value),style:$('cinematicStyle').value})});$('cinematicResult').textContent=JSON.stringify(r,null,2)}catch(e){$('cinematicResult').textContent=e.message}});

// Progressive Web App: cache somente o shell estático; API e dados pessoais nunca são armazenados pelo service worker.
if ("serviceWorker" in navigator) { /* registration is emitted by index.html */ }


// JARVIS 3.7: verified local backups and policy-only compute placement.
async function loadBackups(){try{const r=await api('/api/backup/list');$('backupResult').textContent=r.backups.length?r.backups.map(b=>`${b.id} · ${b.verified?'íntegro':'NÃO VERIFICADO'} · ${b.bytes} bytes`).join('\n'):'Nenhum backup encontrado.'}catch(e){$('backupResult').textContent=e.message}}
$('backupCreate')?.addEventListener('click',async()=>{if(!confirm('Criar snapshot local do banco JARVIS?'))return;try{const r=await api('/api/backup/create',{method:'POST',body:'{}'});$('backupId').value=r.id;$('backupResult').textContent=`Backup criado e verificado: ${r.id}\nSHA-256: ${r.sha256}`;await loadBackups()}catch(e){$('backupResult').textContent=e.message}});
$('backupRefresh')?.addEventListener('click',loadBackups);
$('backupRestore')?.addEventListener('click',async()=>{const id=$('backupId').value.trim();if(!/^jarvis-db-\d{8}T\d{6}Z-[a-f0-9]{8}\.zip$/.test(id)||!$('backupConfirm').checked){$('backupResult').textContent='Informe um identificador de backup válido e marque a confirmação.';return}const command=`python -m jarvis.backup_manager restore ${id} --confirm`;try{await navigator.clipboard.writeText(command);$('backupResult').textContent='Comando copiado. Pare o servidor JARVIS, abra PowerShell na pasta do projeto, execute o comando e reinicie o servidor.\n\n'+command}catch(e){$('backupResult').textContent='Pare o servidor e execute no PowerShell, na pasta do projeto:\n'+command}});
$('computeRecommend')?.addEventListener('click',async()=>{try{const body={workload:$('computeWorkload').value,privacy:$('computePrivacy').value,gpu_available:$('computeGpu').checked,ram_gb:Number($('computeRam').value),budget:$('computeBudget').value};$('computeResult').textContent=JSON.stringify(await api('/api/compute/recommend',{method:'POST',body:JSON.stringify(body)}),null,2)}catch(e){$('computeResult').textContent=e.message}});


// JARVIS 5.2 — platform adaptation and installable PWA.
(function initPlatformExperience(){
  const mode=$("deviceMode"), advice=$("platformAdvice"), install=$("installApp");
  const ua=navigator.userAgent||"";
  const standalone=window.matchMedia("(display-mode: standalone)").matches || navigator.standalone===true;
  const coarse=window.matchMedia("(pointer: coarse)").matches;
  const tablet=/iPad|Tablet|PlayBook|Silk/i.test(ua) || (/Android/i.test(ua) && !/Mobile/i.test(ua)) || (coarse && Math.min(screen.width,screen.height)>=600);
  const mobile=!tablet && (/Android|iPhone|iPod|Mobile/i.test(ua) || (coarse && Math.min(screen.width,screen.height)<600));
  const platform=tablet?"Tablet":mobile?"Celular":"Windows/desktop";
  if(mode) mode.textContent=platform+(standalone?" · instalado":" · navegador");
  if(advice){
    if(mobile) advice.textContent="Modo celular: navegação vertical, controles grandes e instalação na tela inicial. O processamento continua no computador matriz.";
    else if(tablet) advice.textContent="Modo tablet: aproveitamento de tela ampla, painéis em duas colunas e suporte a toque e teclado.";
    else advice.textContent="Modo desktop: painéis em múltiplas colunas, teclado e mouse. No Windows, instale pelo Edge ou Chrome para abrir em janela própria.";
  }
  let installPrompt=null;
  window.addEventListener("beforeinstallprompt",event=>{
    event.preventDefault();installPrompt=event;
    if(install && !standalone) install.hidden=false;
  });
  install?.addEventListener("click",async()=>{
    if(installPrompt){
      installPrompt.prompt();
      await installPrompt.userChoice;
      installPrompt=null;install.hidden=true;
    }else if(/iPhone|iPad|iPod/i.test(ua)){
      alert("No Safari: toque em Compartilhar e escolha 'Adicionar à Tela de Início'.");
    }else{
      alert("No Chrome/Edge, abra o menu do navegador e escolha 'Instalar JARVIS' ou 'Instalar este site como aplicativo'.");
    }
  });
  window.addEventListener("appinstalled",()=>{if(install)install.hidden=true;if(mode)mode.textContent=platform+" · instalado";});
})();


// JARVIS 5.2 OpenVPN panel: discovery and in-memory inspection only.
async function refreshVPN(){try{const r=await api('/api/v4/vpn/status');$('vpnStatus').textContent=`OpenVPN: ${r.binary_detected?'detectado':'não detectado'}\nVersão: ${r.version||'não disponível'}\nTúnel: ${r.tunnel_state}\nExecução pelo JARVIS: desativada\nPróximo passo: ${r.next_step}\n\n${r.safety}`;}catch(e){$('vpnStatus').textContent=e.message}}
$('vpnRefresh').onclick=refreshVPN;
$('vpnInspect').onclick=async()=>{try{const r=await api('/api/v4/vpn/profiles/inspect',{method:'POST',body:JSON.stringify({config:$('vpnProfile').value})});$('vpnInspectResult').textContent=JSON.stringify(r,null,2)}catch(e){$('vpnInspectResult').textContent=e.message}};


// JARVIS 5.4 self-hosted readiness: metadata only, no provisioning.
async function refreshCloudRuntime(){try{const r=await api('/api/v4/cloud/runtime');$('cloudStatus').textContent=`Modo: ${r.deployment_mode}\nNúcleo remoto: ${r.remote_service_state}\nServidor Windows obrigatório: ${r.windows_host_required?'sim':'não'}\nURL HTTPS configurada: ${r.public_base_url_valid_https?'sim':'não'}\nVPN exigida: ${r.vpn_required?'sim':'não'}\n\nPróximas etapas:\n- ${r.next_steps.join('\n- ')}\n\n${r.safety}`;}catch(e){$('cloudStatus').textContent=e.message}}
$('cloudRefresh')?.addEventListener('click',refreshCloudRuntime);


// JARVIS 5.5 host planner: user-provided inventory only; no probing or mutation.
$('hostPlan')?.addEventListener('click',async()=>{
  const payload={device:$('hostDevice').value,operating_system:$('hostOS').value,connection:$('hostConnection').value};
  try{const r=await api('/api/v4/deployment/host-plan',{method:'POST',body:JSON.stringify(payload)});
    $('hostPlanResult').textContent=`Prontidão: ${r.readiness}\nDisponibilidade 24/7: ${r.always_on_available?'sim':'não'}\n\n${r.recommendation}\n\nRede: ${r.network_note}\n\nOrientação de hardware: ${JSON.stringify(r.minimum_host_guidance,null,2)}\n\nEtapas:\n- ${r.phases.join('\n- ')}\n\nProteções: sem custos, contas, cobrança, varredura, instalação ou alterações de rede.`;
  }catch(e){$('hostPlanResult').textContent=e.message;}
});


// JARVIS 6.3 device pairing and incremental sync. QR enrollment is one-use; native clients store sessions in Android Keystore.
$('pairCode')?.addEventListener('click',async()=>{try{const r=await api('/api/v4/devices/pairing-code',{method:'POST',body:'{}'});$('pairCodeResult').textContent=`Código: ${r.code}\nExpira em: ${r.expires_in_seconds} segundos\nUso único: sim\n${r.note}`;}catch(e){$('pairCodeResult').textContent=e.message}});
$('pairQr')?.addEventListener('click',async()=>{try{const server_url=($('pairServerUrl').value||window.location.origin).trim();const r=await api('/api/v4/devices/pairing-qr',{method:'POST',body:JSON.stringify({server_url})});$('pairQrImage').src='data:image/png;base64,'+r.qr_png_base64;$('pairQrExpiry').textContent='Código de uso único · expira em '+r.expires_in_seconds+' segundos · '+r.server_url;$('pairQrWrap').hidden=false;$('pairCodeResult').textContent='Leia este QR Code no aplicativo JARVIS para Android.';}catch(e){$('pairCodeResult').textContent=e.message}});
$('deviceRefresh')?.addEventListener('click',async()=>{try{const r=await api('/api/v4/devices');$('deviceList').textContent=JSON.stringify(r.devices,null,2)}catch(e){$('deviceList').textContent=e.message}});
$('syncEncryptedExport')?.addEventListener('click',async()=>{try{const passphrase=$('syncPassphrase').value;if(passphrase.length<12)throw new Error('Use uma frase-senha com pelo menos 12 caracteres.');const r=await api('/api/v4/sync/export/encrypted',{method:'POST',body:JSON.stringify({passphrase})});$('syncEncryptedResult').textContent=JSON.stringify(r,null,2);$('syncPassphrase').value='';}catch(e){$('syncEncryptedResult').textContent=e.message}});
$('conflictRefresh')?.addEventListener('click',async()=>{try{const r=await api('/api/v4/sync/conflicts');$('conflictList').textContent=JSON.stringify(r.conflicts,null,2)}catch(e){$('conflictList').textContent=e.message}});
