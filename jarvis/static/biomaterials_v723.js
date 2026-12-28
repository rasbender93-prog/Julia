(()=>{'use strict';
const select=document.getElementById('v723-materials'),out=document.getElementById('v723-output'),button=document.getElementById('v723-compare');
if(!select||!out||!button)return;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
button.addEventListener('click',async()=>{
 const material_ids=Array.from(select.selectedOptions).map(o=>o.value);
 if(material_ids.length<2||material_ids.length>5){out.textContent='Selecione entre dois e cinco materiais.';return;}
 button.disabled=true;out.textContent='Carregando comparação documental…';
 try{const r=await fetch('/api/v723/biomaterials/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({material_ids})});const d=await r.json();if(!r.ok)throw Error(d.detail||'Falha ao comparar.');
 out.innerHTML=d.materials.map(m=>`<article class="panel"><h3>${esc(m.name)} · ${esc(m.class)}</h3><p><strong>Referência estrutural:</strong> ${esc(m.monomer_reference)}</p><p><strong>Dimensões de pesquisa</strong></p><ul>${m.research_dimensions.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><p><strong>Limitação:</strong> ${esc(m.caveat)}</p><p class="muted">${esc(m.structure_status)}</p></article>`).join('')+`<p><strong>Critério:</strong> ${esc(d.comparison_policy)}</p><p>${esc(d.recommended_next_step)}</p>`;
 }catch(e){out.textContent=e.message;}finally{button.disabled=false;}
});
})();
