const fs=require('fs')
for(const id of [54,78]){
let s=fs.readFileSync('BattleStats'+id+'.html','utf8')
.replace('</nav>','<button id="cinema" title="Cinema mode (C)">▶ Cinema</button></nav><button hidden id="exitFilm">Exit cinema · Esc</button>')
.replace('</style>', '#cinema{color:#59ead5;background:#163639}#exitFilm{position:absolute;top:20px;right:22px;background:#091523e6;z-index:10;padding:11px 16px;color:white}.film header,.film footer,.film main>:not(#world):not(#exitFilm),#exitFilm[hidden]{display:none!important}.film #world{cursor:default}</style>')
.replace('let warmed=false;',()=>fs.readFileSync('cinema.js','utf8')+'\nlet warmed=false;')
fs.writeFileSync('Cinema'+id+'.html',s)
}
