(()=>{
 const base=new URL('../',document.currentScript.src);
 const get=async p=>{const r=await fetch(new URL(p,base),{cache:'no-cache'});if(!r.ok)throw Error(r.status);return r.json()};
 const fmt=(n,key)=>key==='diluted_eps'?'$'+n.toFixed(2):new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',notation:'compact',maximumFractionDigits:2}).format(n);
 get('data/algm-sec.json').then(d=>{
  if(!d.period_end||d.ticker!=='ALGM')return;
  document.querySelectorAll('[data-sec-key]').forEach(el=>{const k=el.dataset.secKey,n=d.metrics?.[k]?.value;if(typeof n==='number'&&Number.isFinite(n))el.textContent=fmt(n,k)});
  document.querySelectorAll('[data-sec-status]').forEach(el=>{el.textContent='연간 GAAP · 결산일 '+d.period_end+' · 수집 '+(d.updated_at?new Date(d.updated_at).toLocaleString('ko-KR',{timeZone:'Asia/Seoul'})+' KST':'공시 기준 초기값');});
 }).catch(()=>document.querySelectorAll('[data-sec-status]').forEach(el=>el.textContent='재무 데이터를 불러오지 못했습니다. SEC 원문을 확인하세요.'));
 get('data/site-config.json').then(c=>{
  const code=c.goatcounter_code;if(!/^[a-z0-9][a-z0-9-]*$/.test(code||''))return;
  const host='https://'+code+'.goatcounter.com';const path=location.pathname.replace(/\/index\.html$/,'/')||'/';
  const s=document.createElement('script');s.async=true;s.src='https://gc.zgo.at/count.js';s.dataset.goatcounter=host+'/count';s.dataset.goatcounterSettings=JSON.stringify({path});document.head.appendChild(s);
  document.querySelectorAll('.market-counts').forEach(e=>e.hidden=false);
  setTimeout(()=>document.querySelectorAll('[data-count-path]').forEach(async el=>{try{const r=await fetch(host+'/counter/'+encodeURIComponent(el.dataset.countPath)+'.json');if(!r.ok)throw Error();const d=await r.json();if(d.count!=null)el.textContent=String(d.count)}catch{el.textContent='—'}}),1800);
 }).catch(()=>{});
})();
