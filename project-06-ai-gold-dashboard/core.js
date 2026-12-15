"use strict";
function createCore(){
  const finite=n=>typeof n==="number"&&Number.isFinite(n);
  function validate(bars){
    if(!Array.isArray(bars)||bars.length<1||bars.length>10000)throw Error("Use 1–10,000 bars.");
    let last=-Infinity;
    return bars.map(b=>{
      const t=Date.parse(b.timestamp);
      if(typeof b.timestamp!=="string"||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{3})?Z$/.test(b.timestamp)||!Number.isFinite(t)||new Date(t).toISOString().replace(".000Z","Z")!==b.timestamp.replace(".000Z","Z")||t<=last)throw Error("Timestamps must be valid, strictly increasing UTC instants.");
      last=t;
      if(![b.open,b.high,b.low,b.close].every(n=>finite(n)&&n>0)||b.low>Math.min(b.open,b.close)||b.high<Math.max(b.open,b.close))throw Error("Invalid OHLC values.");
      return Object.freeze({...b,timestamp:new Date(t).toISOString()});
    });
  }
  function csv(input){
    const lines=input.trim().split(/\r?\n/);
    if(lines.shift()?.replace(/^\uFEFF/,"").trim()!=="timestamp,open,high,low,close")throw Error("Required header: timestamp,open,high,low,close");
    return validate(lines.map(line=>{
      const p=line.split(",").map(x=>x.trim());
      if(p.length!==5||p.some(x=>!x))throw Error("Exactly five nonempty columns required.");
      return {timestamp:p[0],open:Number(p[1]),high:Number(p[2]),low:Number(p[3]),close:Number(p[4])};
    }));
  }
  function demo(){
    let seed=2406,close=2000;
    const rand=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296};
    return validate(Array.from({length:90},(_,i)=>{
      const open=close;close=open+(rand()-.47)*5;
      return {timestamp:new Date(Date.UTC(2024,0,2,0,i*15)).toISOString(),open,close,high:Math.max(open,close)+rand()*2,low:Math.min(open,close)-rand()*2};
    }));
  }
  function indicators(b){
    const n=b.length,close=b[n-1].close;
    const sma=n>=20?b.slice(-20).reduce((s,x)=>s+x.close,0)/20:null;
    let atr=null,rsi=null;
    if(n>=15){
      let g=0,l=0,tr=0;
      for(let i=1;i<=14;i++){const d=b[i].close-b[i-1].close;g+=Math.max(d,0);l+=Math.max(-d,0);tr+=Math.max(b[i].high-b[i].low,Math.abs(b[i].high-b[i-1].close),Math.abs(b[i].low-b[i-1].close));}
      g/=14;l/=14;tr/=14;
      for(let i=15;i<n;i++){const d=b[i].close-b[i-1].close;g=(g*13+Math.max(d,0))/14;l=(l*13+Math.max(-d,0))/14;tr=(tr*13+Math.max(b[i].high-b[i].low,Math.abs(b[i].high-b[i-1].close),Math.abs(b[i].low-b[i-1].close)))/14;}
      atr=tr;rsi=g===0&&l===0?50:l===0?100:100-100/(1+g/l);
    }
    return {close,sma,atr,rsi,rangeHigh:Math.max(...b.slice(-20).map(x=>x.high)),rangeLow:Math.min(...b.slice(-20).map(x=>x.low))};
  }
  function risk(p){
    const {balance,percent,entry,stop,target,cost,step,direction}=p;
    if(![balance,percent,entry,stop,target,cost,step].every(finite)||balance<=0||percent<=0||percent>100||entry<=0||stop<=0||target<=0||cost<0||step<=0||!["long","short"].includes(direction))throw Error("Enter finite, positive prices, balance and size step; risk 0–100%; cost ≥ 0.");
    const sign=direction==="long"?1:-1, loss=(entry-stop)*sign, gain=(target-entry)*sign;
    if(loss<=0||gain<=cost)throw Error("Stop and target must be on correct sides; reward must exceed modeled costs.");
    const budget=balance*percent/100,perOz=loss+cost,netReward=gain-cost;
    const units=Math.floor((budget/perOz)/step)*step;
    const result={budget,units,estimatedLoss:units*perOz,estimatedReward:units*netReward,rr:netReward/perOz,notional:units*entry};
    if(!Object.values(result).every(finite))throw Error("Calculation exceeds numeric limits.");
    return result;
  }
  function freshness(bars,now=Date.now()){
    const age=(now-Date.parse(bars[bars.length-1].timestamp))/1000;
    return {ageSeconds:age,valid:age>=0&&age<=60,kind:age<0?"Future timestamp":age<=60?"Recent bar timestamp":"Stale bar timestamp"};
  }
  return {validate,csv,demo,indicators,risk,freshness};
}
const GoldCore=createCore();
if(typeof module!=="undefined")module.exports=GoldCore;
