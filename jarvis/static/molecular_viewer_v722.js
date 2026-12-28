(()=>{'use strict';
const $=id=>document.getElementById(id);const status=$('v722-status');let viewer=null,model=null;
const say=t=>{status.textContent=t};
function ready(){if(!window.$3Dmol){say('Biblioteca 3Dmol não disponível. Verifique a conexão e recarregue o painel.');return false}if(!viewer){viewer=$3Dmol.createViewer($('v722-viewer'),{backgroundColor:'#07111f',antialias:true});}return true}
function palette(){const c=$('v722-color').value;if(c==='spectrum')return $3Dmol.SpectrumColors;if(c==='chain')return 'chain';if(c==='ss')return 'ss';return 'element'}
function render(){if(!viewer||!model)return;viewer.setStyle({},{});const style=$('v722-style').value;const color=palette();const spec={};spec[style]={colorscheme:color};viewer.setStyle({},spec);viewer.zoomTo();viewer.render()}
function add(data,format,label){if(!ready())return;try{viewer.clear();model=viewer.addModel(data,format);render();say(`${label} carregada. Arraste para girar; use a roda para aproximar.`)}catch(e){model=null;say('Não foi possível interpretar a estrutura: '+e.message)}}
async function loadPdb(){const id=$('v722-pdb-id').value.trim().toUpperCase();if(!/^[0-9A-Z]{4}$/.test(id)){say('Informe um identificador PDB de quatro caracteres.');return}say('Consultando estrutura pública '+id+'…');try{const r=await fetch(`https://files.rcsb.org/download/${encodeURIComponent(id)}.pdb`);if(!r.ok)throw Error('Estrutura não encontrada ou serviço indisponível.');const data=await r.text();if(!data.startsWith('HEADER')&&!data.includes('\nATOM'))throw Error('O arquivo recebido não parece ser PDB válido.');add(data,'pdb',id)}catch(e){say(e.message+' Tente novamente ou abra um arquivo local.')}}
$('v722-load-pdb').addEventListener('click',loadPdb);
$('v722-file').addEventListener('change',e=>{const f=e.target.files&&e.target.files[0];if(!f)return;if(f.size>25*1024*1024){say('Arquivo acima do limite local de 25 MB.');e.target.value='';return}const ext=f.name.toLowerCase().split('.').pop();const fmt=['cif','mmcif','mcif'].includes(ext)?'cif':['pdb','ent'].includes(ext)?'pdb':null;if(!fmt){say('Formato não suportado. Use PDB, ENT, CIF ou mmCIF.');return}const reader=new FileReader();reader.onload=()=>add(String(reader.result),fmt,f.name);reader.onerror=()=>say('Falha ao ler o arquivo local.');reader.readAsText(f)});
$('v722-style').addEventListener('change',render);$('v722-color').addEventListener('change',render);
$('v722-reset').addEventListener('click',()=>{if(viewer&&model){viewer.zoomTo();viewer.render();say('Visualização centralizada.')}});
$('v722-clear').addEventListener('click',()=>{if(viewer)viewer.clear();model=null;say('Visualização limpa.')});
if(ready())loadPdb();
})();
