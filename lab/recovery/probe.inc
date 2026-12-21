function damageTest(){
 for(const k of essential){
  const s=built(k)[0];
  debug("INJECT "+k+" "+s.x+" "+s.y+" "+s.modules);
  removeObject(s,false);
 }
}
queue("damageTest",65000);
