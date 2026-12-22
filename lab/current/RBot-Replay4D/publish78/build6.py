from pathlib import Path
def read(n):return Path(n).read_text(encoding='utf-8-sig')
def write(n,s):Path(n).write_text(s,encoding='utf8',newline='\n')
html=read('v5/index.html').replace('/bot/v5/watch','/bot/v5/six/watch').replace('?v=51','?v=61').replace('</nav>','<button id="cinema" title="Cinema mode (C)">▶ Cinema</button></nav><button hidden id="exitFilm">Exit cinema · Esc</button>').replace('Select a time to jump to an upgrade','Newest first · Select an upgrade to jump to its completion')
write('six/index.html',html)
css='\n'.join(read(n+'.css') for n in ['v5/watch','logpanel','ticker','art','score'])
css+='#cinema{color:#59ead5;background:#163639}#exitFilm{position:absolute;top:20px;right:22px;background:#091523e6;z-index:10;padding:11px 16px;color:white}.film header,.film footer,.film main>:not(#world):not(#exitFilm),#exitFilm[hidden]{display:none!important}.film #world{cursor:default}'
write('six/watch.css',css)
s=read('v5/watch.js')
s=s.replace('assets,stats,techNames]=','assets,stats,techNames,catalog]=').replace('catch(()=>({}))]);',"catch(()=>({})),json('v5/six/catalog.json')]);")
s=s.replace('const events78=(stats?.tech||[]).map(([t,p,n])=>[t*1000+102,p,n]);',"""
 const events78=stats?.events||[],scores=stats?.scores||[],researchArt=catalog.art;
 const [bodies,drives,weapons]=catalog.power;
 const costs=meta.map(([p,s,w,h,k,id,b,d])=>s||w==='none'?0:Math.floor(bodies[b]*(100+drives[d])/100)+weapons[w]);
""")
panel=read('logpanel.js').replace('function updateResearch','function updateHistory')+read('ticker.js').replace('JSON.stringify(recent)','JSON.stringify(recent.map(e=>[e,gap(...e)]))').replace('playing&&rows.length>tickStamp','playing&&rows.length>tickStamp&&rows.slice(tickStamp).some(e=>e[1]===p)')
panel=panel.replace("</time><span>'+esc(techNames[n]||n)","</time>'+(researchArt[n]?'<img class=art alt=\"\" src=\"'+researchArt[n]+'\">':'')+'<span>'+esc(techNames[n]||n)").replace("</span></button>'","</span>'+gap(t,player,n)+'</button>'")
score=read('score.js').replace("v.toLocaleString('en-GB')","Number.isFinite(v)?v.toLocaleString('en-GB'):'—'").replace('scores.findLast(r=>r[0]<=k*100+102)', 'scores.slice().reverse().find(r=>r[0]<=k*100+102)')
s=s[:s.index('const milestones=')]+panel+score+read('cinema.js')+s[s.index('let warmed=false;'):]
write('six/watch.js',s.replace('updateResearch();dirty=false','scoreAt(k);updateResearch();dirty=false'))
helpers=read('timeline6.py').split("if __name__")[0].replace('assert [p[\'index\'] for p in ps]==[0,1]',"if [p['index'] for p in ps]!=[0,1]:raise ValueError('players')")
helpers+="""
def enrich(path,t):
 data=json.loads(gzip.decompress(path.read_bytes()))
 if abs(data['duration']-t['scores'][-1][0]/1000)>5:raise ValueError('duration mismatch')
 data.update(t)
 a.atomic(path,gzip.compress(a.encode(data),mtime=0))
"""
s=read('current5.py').replace('def quiet(',helpers+'\ndef quiet(').replace('   return count','   return count,timeline(d)').replace('   n=convert','   n,t=convert').replace('     closed=z.stat()',"""     enrich(a.PUBLIC/f'{i}.json.gz',t)
     closed=z.stat()""")
write('render6.py',s)
