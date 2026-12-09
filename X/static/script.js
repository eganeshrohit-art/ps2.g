const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
// Replace with the confirmed opening date and time (local time), e.g. "2027-02-12T09:00:00+05:30".
const OPENING_DATE = null;
function updateCountdown(){
  const el=$("#countdown"); if(!el) return;
  if(!OPENING_DATE){el.innerHTML='<b>--</b><small>DAYS</small><b>--</b><small>HRS</small><b>--</b><small>MIN</small><b>--</b><small>SEC</small>';return;}
  const diff=Math.max(0,new Date(OPENING_DATE)-new Date());
  const vals=[Math.floor(diff/86400000),Math.floor(diff/3600000)%24,Math.floor(diff/60000)%60,Math.floor(diff/1000)%60];
  const labels=['DAYS','HRS','MIN','SEC'];
  el.innerHTML=vals.map((v,i)=>`<b>${String(v).padStart(2,'0')}</b><small>${labels[i]}</small>`).join('');
}
updateCountdown(); setInterval(updateCountdown,1000);
const menu=$('.menu-toggle'), nav=$('#nav');
menu?.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});
$$('#nav a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu?.setAttribute('aria-expanded','false');}));
$('.theme-toggle')?.addEventListener('click',()=>document.body.classList.toggle('light'));
$('#eventSearch')?.addEventListener('input',e=>{const q=e.target.value.toLowerCase();let visible=0;$$('.event-card').forEach(c=>{const show=c.dataset.search.includes(q);c.hidden=!show;if(show)visible++;});$('#noResults').hidden=visible!==0;});
const modal=$('#eventModal'), close=$('.modal-close');
function showEvent(id){const e=(window.ROBO_EVENTS||[]).find(x=>x.id===id);if(!e)return;
 $('#modalTitle').textContent=e.name;$('#modalDesc').textContent=e.desc;
 $('#modalFacts').innerHTML=[`◷ ${e.day} · ${e.time}`,`♧ Team: ${e.team}`,`⌖ ${e.place}`,`★ Prize: ${e.prize}`].map(x=>`<div>${x}</div>`).join('');
 $('#modalRules').innerHTML=e.rules.map(x=>`<li>${x}</li>`).join('');$('#modalContact').textContent=`Contact: ${e.contact}`;
 $('#modalRegister').onclick=()=>{const select=$('select[name="event_id"]');select.value=e.id;modal.hidden=true;};modal.hidden=false;close.focus();}
$$('.details-btn').forEach(b=>b.addEventListener('click',()=>showEvent(b.dataset.event)));
close?.addEventListener('click',()=>modal.hidden=true);
modal?.addEventListener('click',e=>{if(e.target===modal)modal.hidden=true;});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&modal&&!modal.hidden)modal.hidden=true;});
$$('.tab').forEach(tab=>tab.addEventListener('click',()=>{$$('.tab').forEach(t=>t.classList.toggle('active',t===tab));$$('.schedule-row').forEach(row=>row.hidden=row.dataset.day!==tab.dataset.day);}));
$('#registrationForm')?.addEventListener('submit',e=>{const f=e.currentTarget;if(!f.reportValidity())e.preventDefault();});
