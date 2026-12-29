// Offline replay of recorded contexts. These probes do not count as matches.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const root=process.argv[2];
const js=fs.readFileSync(path.join(root,"updated/rbot3.js"),"utf8");
const dc=JSON.parse(js.slice("const DC=".length,js.indexOf(";\n")));
const code=js.slice(js.indexOf("function dcDot("));
const decide=new Function("DC","dcAvg","const dcCorrections=new Map();let dcObs;"+code+
    "\nreturn function(x,h,keys){dcObs={x,force:x[3]*150*x[6]};return dcRank(h,keys)}")(dc,(a,f)=>a.length?a.reduce((s,v)=>s+f(v),0)/a.length:0);
const samples=JSON.parse(fs.readFileSync(path.join(root,"samples.json")));
for(const [h,m] of Object.entries(dc.heads)){
    const eligible=m.keys.filter((k,i)=>m.counts[i]>0);
    assert(eligible.length>=2);
    const rows=samples.filter(r=>r[2]===h);
    let swaps=0;
    for(const r of rows){
        const base=h==="plan"?r[3][1]:r[3];
        const keys=[base,...eligible.filter(k=>k!==base).slice(0,2)];
        const result=decide(r[4],h,keys);
        assert(keys.includes(result.picked));
        assert(result.pred.every(Number.isFinite));
        assert.equal(decide(r[4],h,[base]).picked,base);
        if(result.picked!==base)swaps++;
    }
    console.log(h,rows.length,"recorded contexts checked",swaps,"different with synthetic alternatives");
}