// Reconstruct only facts available before a decision. Engine counters are labels in fit.py.
const fs = require('node:fs'), path=require('node:path');
const {catalog,jobs,order}=JSON.parse(fs.readFileSync(process.argv[2]));
const observer=new Function(fs.readFileSync(path.join(__dirname,'perception.js'),'utf8')+'\nreturn observer')();
for(const job of jobs){
    const stream=observer(catalog), frames=[];
    let f,epoch=-1;
    for(const line of fs.readFileSync(path.join(job,'rbot3.0.log'),'utf8').split('\n')){
        if(line.startsWith('UNIT@'))stream.unit(JSON.parse(line.slice(5))[3]);
        if(line.startsWith('TECH@'))stream.tech(JSON.parse(line.slice(5))[1]);
        if(line.startsWith('FRAME@')){
            f=stream.frame(...JSON.parse(line.slice(6)));
            const now=Math.floor(f.t/12000);
            f.act=[];
            if(now!==epoch)f.plan=Array(order.length+3).fill(0);
            frames.push(f);epoch=now;
        }
        if(!f||!line.startsWith('DO@'))continue;
        const [,ok,a]=JSON.parse(line.slice(3));
        if(!ok)continue;
        const h=a[0],i=order.indexOf(h);
        if(['tank','borg','lab'].includes(h)&&a[1]!=='wait')f.act.push([h,a[1]]);
        if(f.plan&&i>=0){
            f.plan[i]++;
            if(h==='move'||h==='scout'){
                f.plan[order.length]+=a[3]/37;
                f.plan[order.length+1]+=a[4]/150;
                f.plan[order.length+2]++;
            }
        }
    }
    for(const f of frames)if(f.plan){
        const p=f.plan,n=order.length,total=p.slice(0,n).reduce((a,b)=>a+b);
        const moves=p.pop();
        // Weight destination by the fraction of mobile orders. Stationary cohorts have no destination.
        if(!total){delete f.plan;continue;}
        f.plan=p.map(v=>v/total);
    }
    console.log(JSON.stringify(frames));
}