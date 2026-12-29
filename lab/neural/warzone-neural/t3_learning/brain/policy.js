// Short-horizon forecasting. Only the player stream is available at runtime.
// Order of outputs: lost units, change in health-weighted force, estimated kills.
const brain=T3.brain, memory=observer(brain.catalog);
let frame,behaviour={},latent={},plan=null,pending=null,agenda=[],serial=0;
const corrections=new Map();
const clip=(v,b)=>Math.max(-b,Math.min(b,v));
const gumbel=()=>-Math.log(-Math.log(Math.max(1e-12,Math.random())));
function predict(h,k){
    const m=brain[h];
    if(!latent[h]){
        const x=frame.x.map((s,j)=>clip((s-m.mean[j])/m.scale[j],4));
        const prior=m.experience;
        const context=x.slice(0,27);
        behaviour[h]=prior["0.weight"].map((w,j)=>Math.tanh(dot(w,context,prior["0.bias"][j])));
        latent[h]=m.encoder.map((w,j)=>dot(w,x,m.bias[j]));
    }
    const hidden=m.proj[k].map((a,j)=>Math.tanh(a+latent[h][j]));
    const base=m.out.map((w,j)=>m.center[j]+m.units[j]*dot(w,hidden,m.offset[j]));
    const mem=corrections.get(h+'/'+k);
    const pred=base.map((v,j)=>v+(mem?mem[j]:0));
    pred[0]=Math.max(0,pred[0]);
    pred[1]=Math.max(-frame.force,pred[1]);
    pred[2]=Math.max(0,pred[2]);
    // Shared objectives, in standard deviations. Shrink unsupported choices towards the policy prior.
    // One unit of loss enters once. Keep force change as a forecast diagnostic.
    const value=(pred[2]-pred[0])/(m.units[0]+m.units[2]);
    const likelihood=dot(m.experience["2.weight"][k],behaviour[h],m.experience["2.bias"][k]);
    return {k,base,pred,value,likelihood,confidence:m.counts[k]/(m.counts[k]+12)};
}
function observe(contacts){
    latent={};
    frame=memory.frame(gameTime,state,contacts);
    const remaining=[];
    for(const rec of agenda){
        if(gameTime<rec.due){remaining.push(rec);continue;}
        const actual=[frame.dead-rec.dead,frame.force-rec.force];
        // The native scoreboard is offline only. Adapt the two observable channels in the match.
        const key=rec.h+'/'+rec.k, m=brain[rec.h];
        const prior=corrections.get(key)||[0,0,0];
        const updated=actual.map((a,j)=>.86*prior[j]+.14*clip(a-rec.base[j],m.units[j]));
        updated.push(0);
        corrections.set(key,updated);
        log("EVAL",[gameTime,rec.id,actual,updated]);
    }
    agenda=remaining;
}
function record(decision,id){
    const {h,winner,before,options}=decision;
    const item={id:++serial,h,k:winner.k,due:gameTime+brain.horizon[h],
        base:winner.base,dead:frame.dead,force:frame.force};
    agenda.push(item);
    log("PRED",[gameTime,item.id,h,id,before,winner.name,winner.pred,
        options.map(o=>[o.name,o.pred,o.confidence,o.prior,o.score])]);
}
function decide(h,options){
    const bestBy=key=>options.reduce((a,b)=>a[key]>=b[key]?a:b);
    // Behaviour learned across full games regularises counterfactual forecasts
    // on actions that were rarely tried in this state.
    const typical=avg(options.filter(o=>o.confidence>0),o=>o.likelihood);
    for(const o of options)o.prior+=.24*clip(o.likelihood-typical,3);
    const before=bestBy("prior").name;
    const known=options.filter(o=>o.confidence>0);
    const ref=avg(known,o=>o.value);
    for(const o of options)o.score=o.prior+o.confidence*clip(o.value-ref,1.5);
    return {h,winner:bestBy("score"),before,options};
}
function strategy(){
    const choices=[];
    for(let k=0;k<brain.plans.length;k++){
        const mix=brain.plans[k];
        // Don't predict a mostly direct-attack plan with no legal target.
        if(!visible.length && mix[H.order.indexOf("attack")]>.5)continue;
        const v=predict("plan",k);
        v.name=k;v.prior=.13*gumbel();choices.push(v);
    }
    const d=decide("plan",choices);
    plan=brain.plans[d.winner.k];
    record(d,me);
}
function score(h,i){
    const raw=dot(P["heads."+h+".weight"][i],cache,P["heads."+h+".bias"][i]);
    if(!plan)return raw;
    if(h==="order")return .35*raw+Math.log(.02+plan[i]);
    if(h==="x"||h==="y"){
        const mobile=plan[H.order.indexOf("move")]+plan[H.order.indexOf("scout")];
        if(mobile>.05){
            const target=plan[H.order.length+(h==="x"?0:1)]/mobile;
            const delta=i/H[h].length-target;
            return .32*raw-0.5*Math.pow(delta/(h==="x"?.12:.055),2);
        }
    }
    return raw;
}
function sample(h,ids,z){
    const keys=ids||z.map((_,i)=>i);
    const strategic=h==="lab"||h==="tank"||h==="borg";
    const shared=h==="x"||h==="y"||h==="order";
    let best=-Infinity,pick=-1;
    const options=[];
    for(let j=0;j<z.length;j++){
        const i=keys[j],draw=shared?noise(h,i):gumbel();
        const value=z[j]+draw;
        if(value>best){best=value;pick=i;}
        if(strategic&&i!==0){
            const v=predict(h,i-1);
            v.name=H[h][i];v.prior=.065*z[j]+.115*draw;options.push(v);
        }
    }
    // Keep the neural wait decision. Compare every affordable job with the same noise draw.
    if(!strategic||pick===0)return pick;
    pending=decide(h,options);
    return pending.winner.k+1;
}