"use strict";
const core=require("./core.js");
function checks(core,assert){
 const b=core.demo();assert(b.length===90,"demo count");assert(JSON.stringify(b)===JSON.stringify(core.demo()),"determinism");
 assert(b.every(x=>x.low<=x.open&&x.high>=x.close),"OHLC");
 const x=core.indicators(b);assert(x.rsi>=0&&x.rsi<=100&&x.atr>0,"indicators");
 assert(core.indicators(b.slice(0,5)).rsi===null,"warmup");
 const good="timestamp,open,high,low,close\n2024-01-02T00:00:00Z,2000,2002,1999,2001";
 assert(core.csv(good)[0].close===2001,"CSV");
 const reject=(f)=>{let failed=false;try{f()}catch{failed=true}assert(failed,"expected rejection")};
 reject(()=>core.csv(good.replace("1999","2003")));reject(()=>core.csv(good.replace("2024-01-02","2024-02-30")));reject(()=>core.validate([b[0],b[0]]));reject(()=>core.csv(good.replace("2001","NaN")));
 const p={balance:10000,percent:1,entry:2000,stop:1995,target:2010,cost:1,step:.01,direction:"long"};
 const r=core.risk(p);assert(r.estimatedLoss<=100+1e-9&&r.rr===1.5,"risk budget and net reward");assert(r.units===16.66,"round down");assert(core.risk({...p,direction:"short",stop:2005,target:1990}).rr===1.5,"short");reject(()=>core.risk({...p,stop:2001}));reject(()=>core.risk({...p,cost:11}));assert(!core.freshness(b,Date.UTC(2026,11,15)).valid,"stale");assert(!core.freshness(b,Date.UTC(2023,0,1)).valid,"future");
}
let n=0;checks(core,(v,m)=>{if(!v)throw Error(m);n++});console.log(`${n} assertions passed`);
