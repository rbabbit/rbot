// Inference for standalone snapshots. Input order mirrors train_external.observe.
const mpCollect=false;
let mpLogP=0;
function frozenCommand(f) {
    const w=f.width,h=f.height,cap=Math.max(1,f.capacity);
    const obs=[f.time/1800000,f.power/10000,f.queued/10000,f.units/cap,
       f.health/100,f.cyborgs/cap,f.factories/5,f.camps/5,f.labs/5,
       f.idle/5,f.buildings/150,f.trucks/15,f.deaths/200,
       f.x/w,f.y/h,f.advance,f.spread/50,f.moving,f.enemies/150,
       f.ex/w,f.ey/h,f.visibleBuildings/100,f.gates[0]/29,f.gates[1]/29,
       f.home[1]/h,f.goal[1]/h].map(v=>Math.fround(Math.max(-1,Math.min(1,v))));
    const scores=neuralLogits(obs);
    let offset=0, logp=0;
    const action=[5,7,2,3,3,2].map(size=>{
        const head=scores.slice(offset,offset+size);
        offset+=size;
        if(!mpCollect)return head.indexOf(Math.max(...head));
        const max=Math.max(...head);
        const weights=head.map(score=>Math.exp(score-max));
        const sum=weights.reduce((a,b)=>a+b,0);
        let draw=Math.random()*sum, choice=0;
        while(choice<size-1 && draw>=weights[choice])draw-=weights[choice++];
        logp+=Math.log(weights[choice]/sum);
        return choice;
    });
    mpLogP=logp;
    const round=v=>v%1===0.5 ? 2*Math.round((v-.5)/2) : Math.round(v);
    return {seq:f.seq,time:f.time,action,target:[
        round(4+(w-9)*action[0]/4),
        round(f.home[1]+(f.goal[1]-f.home[1])*action[1]/6)]};
}
function labTick(){
    if(labReceipts.length && gameTime-labLast>=3000)labProgress();
    if(labSent<0 || gameTime-labSent>=10000){
        const frame=labSense();
        labSent=gameTime;
        const decision=frozenCommand(frame);
        labApply(decision);
        if(mpCollect && labApplied===frame.seq){
            dump("WZMP1@"+JSON.stringify({at:Date.now(),frame,action:decision.action,
                target:decision.target,logp:mpLogP,accepted:labReceipts.length}));
        }
    }
}
setTimer("labTick",200);
setTimer("rbProduce",800);
setTimer("rbWall",500);
