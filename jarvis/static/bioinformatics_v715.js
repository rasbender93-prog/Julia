(()=>{
 const $=s=>document.querySelector(s), form=$('#v715-protein-form');
 if(!form)return;
 const token=()=>sessionStorage.getItem('jarvis_token')||localStorage.getItem('jarvis_token')||prompt('Token de acesso do JARVIS');
 let auth='';
 async function api(path,opts={}){auth=auth||token();if(!auth)throw Error('Token necessário');const r=await fetch(path,{...opts,headers:{'Content-Type':'application/json','Authorization':`Bearer ${auth}`,...(opts.headers||{})}});if(!r.ok){let d={};try{d=await r.json()}catch{}throw Error(d.detail||`HTTP ${r.status}`)}return r.json()}
 function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
 async function refresh(){try{const d=await api('/api/v715/bioinformatics/proteins/analyses');$('#v715-protein-history').innerHTML=(d.analyses||[]).map(x=>`<div class="list-item"><b>${esc(x.record_id)}</b><div class="muted">${x.sequence_length} aa · ${esc(x.created_at)}</div><p>Massa: ${x.molecular_weight.toFixed(2)} Da · pI: ${x.isoelectric_point.toFixed(2)} · GRAVY: ${x.gravy.toFixed(3)}</p><small>SHA-256: ${esc(x.sequence_sha256)}</small></div>`).join('')||'Nenhuma análise salva.'}catch(e){$('#v715-protein-history').textContent=e.message}}
 api('/api/v715/bioinformatics/proteins/status').then(d=>$('#v715-protein-status').textContent=`${d.engine} · máximo ${d.max_sequence_length} aminoácidos · sequência não persistida`).catch(e=>$('#v715-protein-status').textContent=e.message);
 form.addEventListener('submit',async e=>{e.preventDefault();const f=new FormData(form);$('#v715-protein-output').textContent='Calculando descritores…';try{const d=await api('/api/v715/bioinformatics/proteins/analyze',{method:'POST',body:JSON.stringify({sequence_text:f.get('sequence_text'),save:f.get('save')==='on'})});$('#v715-protein-output').textContent=JSON.stringify(d,null,2);refresh()}catch(x){$('#v715-protein-output').textContent=x.message}});
 $('#v715-protein-refresh').addEventListener('click',refresh);refresh();
})();
