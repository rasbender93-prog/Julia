/* Phoneme-to-viseme scheduler. Requires phoneme tokens from an explicit TTS/phonemizer result; it does not infer phonemes from raw text. */
(function(){
  const map={a:'viseme_A',e:'viseme_E',i:'viseme_E',o:'viseme_O',u:'viseme_O',m:'viseme_MBP',b:'viseme_MBP',p:'viseme_MBP',f:'viseme_FV',v:'viseme_FV'};
  function schedule(tokens, durations, avatar){
    if(!Array.isArray(tokens)||tokens.length>2000) throw new Error('Sequência fonética inválida.');
    if(!avatar||typeof avatar.setViseme!=='function') return {scheduled:0,reason:'avatar_api_unavailable'};
    let t=0,count=0;
    tokens.forEach((token,i)=>{const key=map[String(token).toLowerCase()]; const d=Math.max(35,Math.min(500,Number(durations?.[i]||90))); if(key){avatar.setViseme(key,t,d);count++;} t+=d;});
    return {scheduled:count,duration_ms:t,source:'provided_phoneme_tokens'};
  }
  window.JuliaPhonemeV742={schedule,visemeFor:(p)=>map[String(p).toLowerCase()]||'neutral'};
})();
