const terrainReady=Object.keys(groundImages).length+2*Object.keys(pages).length;
for(const [name,src] of Object.entries(groundImages)){
 const key=+name, decal=key<80, map=new T.TextureLoader().load('data:image/webp;base64,'+src,()=>{loaded++;dirty=true});
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;map.wrapS=map.wrapT=T.RepeatWrapping;
 const g=new T.BufferGeometry(),v=[],uv=[];
 for(let z=0;z<149;z++)for(let x=0;x<36;x++){
  let n=z*37+x,code=tiles[n][0],id=code&511,rot=(code>>12)&3;
  if(key!==(decal?id:id===22?84:id===71?85:83))continue;
  for(let i of [0,3,2,0,2,1]){
   let X=x+Number(i===1||i===2),Z=z+Number(i>=2);
   v.push(X,(tiles[Z*37+X][1]-256)/128-.018+(decal?.008:0),Z);
   if(decal){let j=(i+4-rot)%4;uv.push([0,1,1,0][j],[1,1,0,0][j])}
   else{let repeat=key===85?6.4:5;uv.push(X/repeat,1-Z/repeat)}
  }
 }
 g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 scene.add(new T.Mesh(g,new T.MeshLambertMaterial({map,color:key===85?0x886651:0xbababa,transparent:decal,depthWrite:!decal,side:T.DoubleSide})))
}
