from train import *
s=Path('check1.js').read_text()
s=s.replace('function fight(){','''let samples={},moved=0,tracked=0;
function fight(){
 for(const d of enumDroid(me)){
  const a=samples[d.id];
  if(!a||gameTime-a[0]<2000)continue;
  tracked++;
  if(depth(d)<a[1]-1){
   moved++;
   if(moved<=4)debug("BACK "+[gameTime,d.id,a[2],a[3],d.x,d.y].join(" "));
  }
  delete samples[d.id];
 }
 if(gameTime%15000<500)debug("CHECK "+tracked+" "+moved);
''').replace('commands++;return true;', 'if(!samples[d.id])samples[d.id]=[gameTime,depth(d),d.x,d.y];commands++;return true;')
f=play('movement',0,'flame',602000,s)
print(result(f,'flame',602000))
