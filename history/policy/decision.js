// A random forest learned from BFC's replay orders. Node entries contain a feature,
// split, left and right indices and a marker. Leaves are scaled class probabilities.
function infer(x){
 const votes=[0,0,0,0];
 for(const tree of rbForest){
  let n=tree[0];
  while(n.length===5)n=tree[Math.fround(x[n[0]])<=n[1]?n[2]:n[3]];
  for(let c=0;c<4;c++)votes[c]+=n[c];
 }
 return votes.indexOf(Math.max(...votes));
}
function describe(d){
 const w=d.weapons[0];
 return [d.id,d.x,d.y,Math.round(d.health),w.id,d.order,w.lastFired,w.armed,rangeOf(d)];
}
function readLine(fighters,foes){
 const sign=home.y<goal.y?1:-1;
 const own=fighters.filter(d=>d.order!==DORDER_RECYCLE).map(describe);
 const opposing=foes.filter(d=>d.type===DROID&&guns(d)&&d.canHitGround).map(describe);
 const depths=own.map(row=>row[2]).sort((a,b)=>sign*(b-a));
 const front=depths[Math.floor(depths.length*.15)];
 return {sign,own,opposing,front};
}
function contactOrder(d,state,repair,protectBase){
 const x=inputs(describe(d),state.own,state.opposing,state.sign,gameTime,state.front);
 if(!x)return false;
 const action=infer(x);
 if(action===3&&repair&&d.health<94){
  delete instructions[d.id];
  orderDroid(d,DORDER_RTR);
  return true;
 }
 if(action===1){stopPursuit(d);return true;}
 const back=action===0||action===3;
 if(back&&protectBase&&depth(d)<=5)return false;
 // Five tiles is the median advance and withdrawal destination offset in training.
 // Use short movement orders so a target lock cannot drag a unit through the line.
 const lead=state.sign*(d.y-state.front);
 if(!back&&lead>5&&x[7]===0){stopPursuit(d);return true;}
 const side=clamp(across(d),-10,10);
 const point=tile(clamp(depth(d)+(back?-5:5),1,span+6),side);
 moveTo(d,point,DORDER_MOVE);
 return true;
}
