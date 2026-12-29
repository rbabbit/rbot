// Rank only native Cannon options. Keep the original choice in low-evidence ties.
// Input projections and action embeddings come from brain/fit.py.
function dcDot(w,x,b){
    for(let j=0;j<w.length;j++)b+=w[j]*x[j];
    return b;
}
function dcClip(v,b){return Math.max(-b,Math.min(b,v));}
function dcRank(h,keys){
    const head=DC.heads[h],prior=head.experience;
    const x=dcObs.x.map((s,j)=>dcClip((s-head.mean[j])/head.scale[j],4));
    const latent=head.encoder.map((w,j)=>dcDot(w,x,head.bias[j]));
    const beh=prior["0.weight"].map((w,j)=>Math.tanh(dcDot(w,x,prior["0.bias"][j])));
    const options=[];
    for(const key of keys){
        const k=head.keys.indexOf(key);
        if(k<0)continue;
        const hidden=head.proj[k].map((a,j)=>Math.tanh(a+latent[j]));
        const forecast=head.out.map((w,j)=>head.center[j]+head.units[j]*dcDot(w,hidden,head.offset[j]));
        const memo=dcCorrections.get(h+"/"+key)||0;
        const pred=[Math.max(0,forecast[0]+memo),Math.max(-dcObs.force,forecast[1]),Math.max(0,forecast[2])];
        const propensity=dcDot(prior["2.weight"][k],beh,prior["2.bias"][k]);
        const value=(pred[2]-pred[0])/(head.units[0]+head.units[2]);
        options.push({key,pred,forecast,value,propensity,count:head.counts[k]});
    }
    if(!options.length||options[0].key!==keys[0])return {h,base:keys[0],picked:keys[0]};
    const known=options.filter(o=>o.count>0);
    const typical=dcAvg(known,o=>o.value);
    const likely=dcAvg(known,o=>o.propensity);
    for(const o of options){
        const support=o.count/(o.count+12);
        o.prior=(o.key===keys[0]?.09:0)+support*.08*dcClip(o.propensity-likely,3);
        o.score=o.prior+support*dcClip(o.value-typical,1.5);
    }
    const win=options.reduce((a,b)=>a.score>=b.score?a:b);
    return {h,base:keys[0],picked:win.key,pred:win.pred,forecast:win.forecast,
        options:options.map(o=>[o.key,o.prior,o.score,o.pred,o.count])};
}
function dcEvaluate(){
    const later=[];
    for(const item of dcPending){
        if(gameTime<item.due){later.push(item);continue;}
        const d=item.d,key=d.h+"/"+d.picked;
        const lost=dcObs.dead-item.dead,force=dcObs.force-item.force;
        const update=.86*(dcCorrections.get(key)||0)+.14*dcClip(lost-d.forecast[0],DC.heads[d.h].units[0]);
        dcCorrections.set(key,update);
        dcLog("CHECK",[gameTime,item.id,lost,force,update]);
    }
    dcPending=later;
}