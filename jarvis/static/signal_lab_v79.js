document.addEventListener('DOMContentLoaded',()=>{
 const btn=document.getElementById('v79-run'); if(!btn)return;
 btn.addEventListener('click',async()=>{
  const token=localStorage.getItem('jarvis_token')||sessionStorage.getItem('jarvis_token')||'';
  const payload={name:document.getElementById('v79-name').value,kind:document.getElementById('v79-kind').value,sample_rate:Number(document.getElementById('v79-rate').value),duration:Number(document.getElementById('v79-duration').value)};
  const out=document.getElementById('v79-result'); out.textContent='Processando…';
  try{const r=await fetch('/api/v79/signal-lab/experiments',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+token},body:JSON.stringify(payload)});const data=await r.json();if(!r.ok)throw new Error(data.detail||'Falha na análise');out.textContent=JSON.stringify({id:data.id,config:data.config,analysis:data.result.analysis,notice:data.result.notice},null,2);}
  catch(e){out.textContent='Não foi possível executar: '+e.message;}
 });
});
