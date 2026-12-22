const fs=require('fs'),read=n=>fs.readFileSync(n,'utf8');
let h=read('Motion78.html');
function replaceRange(a,b,v){let i=h.lastIndexOf(a),j=h.indexOf(b,i);if(i<0||j<0)throw Error(a);h=h.slice(0,i)+v+h.slice(j)}
replaceRange('<button id="home78">','<button class="on" id="follow">','')
replaceRange('<button id="inspect">','</nav>','<button id="techToggle" class="on">Research</button>')
replaceRange("$('inspect').onclick","window.onresize=resize;",read('tech78.js').replace('TECHDATA',()=>read('tech78.json')).replace('TECHNAMES',()=>read('techNames78.json')))
h=h.replace("resize();$('battle78').click();dist=11;playing=true;draw()","resize();mode='free';tx=18;tz=47;dist=23;time=946;playing=false;draw()").replace('dirty=false}',"updateResearch();dirty=false}").replace('</style>',read('tech78.css')+'</style>').replace('<div id="read">','<aside id="research"><div id="techHead"><b>Research</b><button id="closeTech" aria-label="Close research">×</button></div><div id="table78"></div><div id="techFoot">Select a time to jump to an upgrade</div></aside><div id="read">').replace('RBot vs Brandox3 | Smooth motion','RBot vs Brandox3 | Research').replace('selected=id}}dirty=true','selected=id}}if(selected>=0)showTech(false);dirty=true')
fs.writeFileSync('Research78.html',h)
