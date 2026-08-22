const trace=document.querySelector('#trace'),area=document.querySelector('#area'),readings=document.querySelector('#readings'),actions=document.querySelector('#actions'),statusPill=document.querySelector('#statusPill'),decisionPill=document.querySelector('#decision'),gauge=document.querySelector('#gauge'),gaugeFill=document.querySelector('#gaugeFill'),clock=document.querySelector('#clock'),flightLabel=document.querySelector('#flight'),toast=document.querySelector('#toast'),pauseButton=document.querySelector('#pause');
let running=true,history=[],anomalies=0,peak=0,timer;
const fields=[['altitude','ft',0],['airspeed','kt',0],['vertical_speed','ft/min',0],['engine_1','%',1],['engine_2','%',1],['pitch','deg',1],['roll','deg',1],['yaw_rate','deg/s',2]];
readings.innerHTML=fields.map(([name,unit])=>`<article class="reading"><label>${name.replace(/_/g,' ')}</label><strong id="${name}">—</strong><small>${unit}</small></article>`).join('');
function notify(message){toast.textContent=message;toast.classList.add('show');clearTimeout(toast.timeout);toast.timeout=setTimeout(()=>toast.classList.remove('show'),4200)}
function render(data){const {analysis}=data;history.push({...data,analysis});if(history.length>90)history.shift();if(analysis.is_anomaly)anomalies++;peak=Math.max(peak,analysis.anomaly_score);
fields.forEach(([name])=>document.querySelector(`#${name}`).textContent=data[name]);
const score=Math.round(analysis.anomaly_score*100);gauge.setAttribute('aria-valuenow',score);gaugeFill.style.width=`${score}%`;
statusPill.textContent=analysis.severity.toUpperCase();statusPill.className=`pill ${analysis.severity}`;decisionPill.textContent=data.safety_gate?.decision||analysis.severity.toUpperCase();decisionPill.className=`pill ${data.safety_gate?.decision||analysis.severity}`;
actions.innerHTML=data.safety_gate.actions.map((item,index)=>`<article class="action ${index?'':'alert'}"><strong>${item}</strong><span>Priority ${index+1}</span></article>`).join('');
document.querySelector('#sampleCount').textContent=history.length;document.querySelector('#anomalyCount').textContent=anomalies;document.querySelector('#peakScore').textContent=peak.toFixed(3);
const points=history.map((item,index)=>[index/(Math.max(1,history.length-1))*600,180-item.analysis.anomaly_score*165]);
const line=points.map(([x,y],index)=>`${index?'L':'M'}${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
trace.setAttribute('d',line);area.setAttribute('d',`${line} L600,190 L0,190 Z`);
flightLabel.textContent=`SYNTHETIC STREAM ${String(Math.round(data.timestamp)).padStart(3,'0')}`}
async function tick(){const started=performance.now();try{const response=await fetch(`/api/telemetry?stream=flight-${Math.abs(hashSeed())}`);if(!response.ok)throw new Error(`API returned ${response.status}`);const data=await response.json();if(!data.ok)throw new Error(data.error);render(data);document.querySelector('#latency').textContent=`${Math.max(1,Math.round(performance.now()-started))} ms`}catch(error){running=false;pauseButton.textContent='Resume';notify(`${error.message}. Telemetry paused.`)}}
function hashSeed(){let seed=7;for(const character of flightLabel.textContent)seed=(seed*31+character.charCodeAt(0))|0;return seed%251+1}
function reset(){history=[];anomalies=0;peak=0;trace.setAttribute('d','');area.setAttribute('d','');render({timestamp:0,altitude:11500,airspeed:455,vertical_speed:0,engine_1:82,engine_2:81,pitch:1.4,roll:.3,yaw_rate:0,analysis:{anomaly_score:0,is_anomaly:false,severity:'normal',reasons:[]},safety_gate:{decision:'MONITOR',actions:['CONTINUE_MONITORING']}})}
function setRunning(next){running=next;clearInterval(timer);pauseButton.textContent=running?'Pause':'Resume';if(running)timer=setInterval(tick,900)}
pauseButton.addEventListener('click',()=>setRunning(!running));
document.querySelector('#inject').addEventListener('click',async()=>{try{const response=await fetch(`/api/telemetry?stream=flight-${Math.abs(hashSeed())}`, {method:'POST'});const data=await response.json();if(!data.ok)throw new Error(data.error);data.analysis={...data.analysis,anomaly_score:Math.max(data.analysis.anomaly_score,.82),is_anomaly:true,severity:'critical',reasons:['Operator injected event']};data.safety_gate={decision:'ALERT',actions:['OPERATOR_INJECTED_EVENT','INSPECT_ENGINE_PARAMETERS'],confidence:.99};render(data)}catch(error){notify(error.message)}});
document.querySelector('#reset').addEventListener('click',()=>{reset();notify('Stream reset to deterministic initial state.')});
document.querySelector('#export').addEventListener('click',()=>{const blob=new Blob([JSON.stringify({exported_at:new Date().toISOString(),history},null,2)],{type:'application/json'});const link=document.createElement('a');link.href=URL.createObjectURL(blob);link.download='aeronet-telemetry.json';link.click();URL.revokeObjectURL(link.href)});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape'&&running){setRunning(false);notify('Telemetry paused.')}
  if(event.key===' '&&document.activeElement===document.body){event.preventDefault();setRunning(!running)}
});
setInterval(()=>clock.textContent=new Date().toLocaleTimeString('en-GB'),1000);reset();timer=setInterval(tick,900);
