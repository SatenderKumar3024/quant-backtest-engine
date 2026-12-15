"use strict";
const C=GoldCore,$=id=>document.getElementById(id),fmt=n=>n===null||!Number.isFinite(n)?"—":n.toLocaleString("en-US",{maximumFractionDigits:2,minimumFractionDigits:2});
let bars=C.demo(),mode="Synthetic demonstration",fileName="Seeded fictional bars, 15-minute interval";
const checks=["quote","event","contract","review"];
function plan(){const p={direction:$("direction").value};for(const k of ["balance","percent","entry","stop","target","cost","step"])p[k]=$(k).valueAsNumber;return p;}
function resetLevels(){const close=bars[bars.length-1].close;const d=$("direction").value==="long"?1:-1;const dist=Math.max(.01,Math.min(5,close/10));$("entry").value=close.toFixed(2);$("stop").value=(close-d*dist).toFixed(2);$("target").value=(close+d*2*dist).toFixed(2);}
function renderChart(p){
 const svg=$("chart");svg.replaceChildren();const recent=bars.slice(-60),levels=[p.entry,p.stop,p.target].filter(n=>Number.isFinite(n)&&n>0);
 const lo=Math.min(...recent.map(x=>x.low),...levels),hi=Math.max(...recent.map(x=>x.high),...levels),pad=Math.max((hi-lo)*.06,.01),min=lo-pad,max=hi+pad;
 const y=n=>14+(max-n)/(max-min)*292,step=670/recent.length;
 const node=(tag,attrs={},content)=>{const e=document.createElementNS("http://www.w3.org/2000/svg",tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(content!==undefined)e.textContent=content;svg.appendChild(e);return e};
 for(let i=0;i<=5;i++){const n=min+(max-min)*i/5;node("line",{x1:12,x2:686,y1:y(n),y2:y(n),stroke:"#27374e"});node("text",{x:691,y:y(n)+4},fmt(n));}
 const points=[];
 recent.forEach((b,i)=>{const x=12+(i+.5)*step,col=b.close>=b.open?"#38c996":"#f17882";node("line",{x1:x,x2:x,y1:y(b.high),y2:y(b.low),stroke:col});node("rect",{x:x-step*.31,y:Math.min(y(b.open),y(b.close)),width:step*.62,height:Math.max(1,Math.abs(y(b.open)-y(b.close))),fill:col});const idx=bars.length-recent.length+i;if(idx>=19){const avg=bars.slice(idx-19,idx+1).reduce((s,v)=>s+v.close,0)/20;points.push(x+","+y(avg));}});
 if(points.length>1)node("polyline",{points:points.join(" "),fill:"none",stroke:"#76b6ff","stroke-width":1.7});
 for(const [name,n,col] of [["Entry",p.entry,"#e8b95e"],["Stop",p.stop,"#f17882"],["Target",p.target,"#38c996"]])if(Number.isFinite(n)&&n>0){node("line",{x1:12,x2:686,y1:y(n),y2:y(n),stroke:col,"stroke-dasharray":"5 4"});node("text",{x:18,y:y(n)-4,fill:col},name+" "+fmt(n));}
 node("text",{x:12,y:334},recent[0].timestamp.slice(0,16).replace("T"," ")+"Z");node("text",{x:682,y:334,"text-anchor":"end"},recent.at(-1).timestamp.slice(0,16).replace("T"," ")+"Z");
}
function render(){
 const ind=C.indicators(bars),p=plan();let r=null;try{r=C.risk(p);$("riskError").textContent=""}catch(e){$("riskError").textContent=e.message}
 $("mode").textContent=mode;$("source").textContent=fileName;
 const fresh=C.freshness(bars);$("dataStatus").textContent=(mode==="Synthetic demonstration"?"Fictional prices. ":"User-supplied data; provider unverified. ")+fresh.kind+". Not a live executable quote.";
 for(const k of ["close","sma","rsi","atr"])$(k).textContent=fmt(ind[k]);
 $("range").textContent="20-bar observed range: "+fmt(ind.rangeLow)+" – "+fmt(ind.rangeHigh)+" USD/oz. Last timestamp: "+bars.at(-1).timestamp;
 for(const [id,k] of Object.entries({budget:"budget",units:"units",rr:"rr",loss:"estimatedLoss",reward:"estimatedReward",notional:"notional"}))$(id).textContent=r?fmt(r[k])+(id==="units"?" oz":id==="rr"?" : 1":""):"—";
 renderChart(p);
 const completed=checks.filter(k=>$(k).checked);$("gate").textContent=mode==="Synthetic demonstration"?"DEMO ONLY — no real trade assessment":completed.length===4&&r?"Manual checklist complete — independent review only; no automated execution":"RESEARCH ONLY — evidence or risk inputs incomplete";
 $("brief").value=["Act as a cautious XAU/USD research reviewer. Do not treat the following as live verified data or place orders.","Mode: "+mode,"Dataset: "+fileName,"Last completed bar UTC: "+bars.at(-1).timestamp,"Close: "+fmt(ind.close)+" USD/oz; SMA20: "+fmt(ind.sma)+"; RSI14: "+fmt(ind.rsi)+"; ATR14: "+fmt(ind.atr),"Observed 20-bar range: "+fmt(ind.rangeLow)+" to "+fmt(ind.rangeHigh),"Hypothetical direction: "+p.direction+"; entry "+fmt(p.entry)+"; stop "+fmt(p.stop)+"; target "+fmt(p.target),"Modeled round-trip cost per oz: "+fmt(p.cost)+"; net reward/risk: "+(r?fmt(r.rr):"invalid inputs"),"Manual evidence checks declared: "+completed.join(", "),"Independently verify provider timestamp, feed entitlement, bid/ask, economic calendar, contract and costs. Identify contrary evidence, invalidation, uncertainty and when no trade is appropriate. Do not invent current prices or news. Do not recommend using synthetic levels in a real trade."].join("\n");
}
function clearChecks(){for(const k of checks)$(k).checked=false;}
$("riskForm").addEventListener("input",e=>{if(e.target.id==="direction")resetLevels();$("review").checked=false;render()});
for(const k of checks)$(k).addEventListener("change",render);
$("demo").addEventListener("click",()=>{bars=C.demo();mode="Synthetic demonstration";fileName="Seeded fictional bars, 15-minute interval";$("file").value="";clearChecks();resetLevels();render()});
$("file").addEventListener("change",async()=>{const f=$("file").files[0];if(!f)return;try{if(f.size>2_000_000)throw Error("Maximum CSV size is 2 MB.");bars=C.csv(await f.text());mode="Imported observations";fileName=f.name;clearChecks();resetLevels();render()}catch(e){$("dataStatus").textContent="Import rejected; previous dataset retained. "+e.message; $("file").value=""}});
$("copy").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("brief").value);$("copyStatus").textContent="Research brief copied."}catch{$("brief").select();$("copyStatus").textContent="Select and copy the brief manually if clipboard access is unavailable."}});
resetLevels();render();