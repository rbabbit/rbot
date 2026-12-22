const fs=require('fs');process.chdir(__dirname)
let f=fs.readFileSync('build.cjs','utf8')
f=f.replace("read('effects.js')","read('effects.js')+read('demo.js')").replace("bank.guns[sh.w]||(/HeavyLaser/.test(sh.w)?'bemlsr.ogg':'mortar.ogg')","bank.guns[sh.w]").replace("&&sh.kind!=='bomb'","&&!sh.w.includes('Plasmite')").replace('const row=at(f).row,old=`)',`for(let i=upper(impacts,(f-1)*100,'end');i<impacts.length&&impacts[i].end<=f*100;i++){
 const sh=impacts[i],v=world(sh.path.at(-1))
 if(onScreen(v.x,v.z,false,v.y))effect(bank.impacts[sh.w],v.x,v.z,.42)
}
const row=at(f).row,old=\`)`)
.replace("sub('time=0;playing",`sub('lastTick=now;soundState()', 'advanceDemo();lastTick=now;soundState()')
sub('time=0;playing`)
fs.writeFileSync('build.cjs',f)
fs.writeFileSync('server.cjs',fs.readFileSync('server.cjs','utf8').replace("'/bot/watch':'watch.html'","'/bot/v5/audio1/battle2.json':'bank.json','/bot/watch':'watch.html'"))
fs.writeFileSync('effects.js',fs.readFileSync('effects.js','utf8').replace('map:flashMap,transparent','map:flashMap,blending:T.AdditiveBlending,transparent').replace('big?2.45','big?1.85'))
