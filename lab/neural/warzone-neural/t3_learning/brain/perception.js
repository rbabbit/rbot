// Same observation code for the recorded player stream and live 4.7 API.
function observer(c) {
    const n=c.families.length, zeros=()=>Array(n).fill(0);
    const tech=zeros(), made=zeros(), seen=zeros();
    let built=0,topics=0,lastTime,prevDead=0,recent=0,power=0,contact=0,depth=0;
    return {
        tech(id) {
            topics++;
            for(const k of (c.affects[id]||[]))tech[k]++;
        },
        unit(id) {
            built++;
            for(let k=0;k<n;k++)made[k]*=.96;
            if(c.family[id]!==undefined)made[c.family[id]]++;
        },
        frame(t,s,visible) {
            const alive=Math.round(150*s[3]+30*s[4]);
            const dead=4+built-alive;
            const force=150*s[3]*s[6]; // health-weighted combatants
            const decay=lastTime===undefined?0:Math.exp(-(t-lastTime)/30000);
            const mix=zeros();
            for(const v of visible)if(c.family[v[3]]!==undefined)mix[c.family[v[3]]]++;
            for(let k=0;k<n;k++)seen[k]=decay*seen[k]+(1-decay)*mix[k];
            recent=decay*recent+dead-prevDead;
            power=decay*power+(1-decay)*s[1];
            contact=decay*contact+(1-decay)*s[11];
            depth=decay*depth+(1-decay)*s[11]*s[13];
            prevDead=dead;lastTime=t;
            const x=s.slice(0,22).concat([topics/100,recent/20,power,contact,depth],
                tech.map(a=>Math.log(1+a)),made.map(a=>Math.log(1+a)),
                seen.map(a=>Math.log(1+a)),mix.map(a=>Math.log(1+a)));
            return {t,x,dead,force,alive};
        }
    };
}