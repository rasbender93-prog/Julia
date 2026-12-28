(()=>{'use strict';
const $=id=>document.getElementById(id), out=$('v728-output'); if(!out)return;
const show=x=>out.textContent=JSON.stringify(x,null,2);
$('v728-run').addEventListener('click',()=>{
 const states=$('v728-states').value.split(',').map(x=>x.trim()).filter(Boolean);
 const transitions=$('v728-edges').value.split('\n').map(x=>x.split(',').map(y=>y.trim())).filter(x=>x.length===2&&x[0]&&x[1]).map(x=>({from:x[0],to:x[1]}));
 const initial=$('v728-initial').value.trim(), event_sequence=$('v728-sequence').value.split(',').map(x=>x.trim()).filter(Boolean);
 if(!states.includes(initial)){show({error:'O estado inicial precisa estar na lista.'});return;}
 const edges=new Set(transitions.map(x=>x.from+'\u0000'+x.to));let current=initial,history=[initial],rejected=[];
 for(const target of event_sequence){if(edges.has(current+'\u0000'+target)){current=target;history.push(current);}else rejected.push({from:current,requested:target,reason:'transição não documentada'});}
 show({mode:'finite_state_simulation',initial_state:initial,final_state:current,state_history:history,accepted_transitions:history.length-1,rejected_transitions:rejected,physical_execution:false,note:'Simulação local lógica; nenhum dispositivo é controlado.'});
});
$('v728-event').addEventListener('click',()=>show({mode:'supervision_event_record',event_type:$('v728-event-type').value,title:$('v728-title').value,severity:$('v728-severity').value,source:'user_supplied_or_synthetic',requires_human_review:true,automatic_response:false,physical_action:false}));
$('v728-requirements').addEventListener('click',()=>show({mode:'requirements_checklist',sections:[['purpose','Finalidade e limites'],['signals','Sinais, unidades, origem e qualidade'],['states','Estados e transições'],['alarms','Alarmes e escalonamento humano'],['hazards','Perigos e salvaguardas'],['validation','Testes, evidências e aprovação'],['change','Controle de alterações']].map(([id,label])=>({id,label,required:true})),note:'Modelo documental; requer análise e validação por profissionais competentes.'}));
})();
