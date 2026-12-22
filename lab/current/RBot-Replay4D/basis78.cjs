const fs=require('fs'),dir='./node_modules/three/examples/jsm/libs/basis/';
const factory=new Function('require','__dirname',fs.readFileSync(dir+'basis_transcoder.js','utf8')+';return BASIS')(require,__dirname);
factory({wasmBinary:fs.readFileSync(dir+'basis_transcoder.wasm')}).then(m=>{
m.initializeBasis();for(let i of [83,84,85]){
const k=new m.KTX2File(new Uint8Array(fs.readFileSync('g'+i+'.ktx2')));console.log(k.getWidth(),k.getHeight(),k.startTranscoding());let buf=new Uint8Array(k.getImageTranscodedSizeInBytes(0,0,0,13));console.log(k.transcodeImage(buf,0,0,0,13,0,-1,-1));fs.writeFileSync('g'+i+'.raw',buf);k.close();k.delete()}})
