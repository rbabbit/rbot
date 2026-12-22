const [pies,pages,kits]=PIEDATA, batches={},materials={},geo={};
let loaded=0;
for(const [name,images] of Object.entries(pages)){
 materials[name]=images.map(data=>{
 const map=new T.TextureLoader().load('data:image/webp;base64,'+data,()=>{loaded++;dirty=true});
 map.flipY=false;map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
 return new T.MeshLambertMaterial({map,side:T.DoubleSide,alphaTest:.4})
 })
}
for(const [name,[v,uv,tex]] of Object.entries(pies)){
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 batches[name]=materials[tex].map(mat=>group(g,mat,320))
}
const pool=Object.values(batches).flat();
function tank(p,x,z,hull,aim,kit){
 let [shell,drive,tr,gun]=kit,scale=1/118;
 function place(name,rot,x,y,z){
 if(!name)return [x,y,z];
 let m=batches[name][p];
 obj.position.set(x,y,z);obj.scale.setScalar(scale);obj.rotation.set(0,rot,0);obj.updateMatrix();m.setMatrixAt(m.count++,obj.matrix);
 let [dx,dz,dy]=pies[name][3][0]||[0,0,0];
 return [x+scale*(dx*Math.cos(rot)+dz*Math.sin(rot)),y+scale*dy,z+scale*(dz*Math.cos(rot)-dx*Math.sin(rot))]
 }
 let anchor=place(shell,hull,x,.01,z);place(drive,hull,x,.01,z);
 place(gun,aim,...place(tr,aim,...anchor))
}
