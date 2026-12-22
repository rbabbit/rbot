for(const [name,meshes] of Object.entries(batches)){
 let legs=/bd_std/i.test(name),tracks=/htr\d/i.test(name);
 if(!legs&&!tracks)continue;
 for(let mesh of meshes){
 mesh.geometry=mesh.geometry.clone();mesh.material=mesh.material.clone();
 const stride=new T.InstancedBufferAttribute(new Float32Array(640),2);
 mesh.geometry.setAttribute('stride',stride);mesh.userData.stride=stride;
 mesh.material.customProgramCacheKey=()=>legs?'walking':'rolling';
 mesh.material.onBeforeCompile=shader=>{
 shader.vertexShader='attribute vec2 stride; varying vec4 motion;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 motion=vec4(position.xyz,stride.x);
 ${legs?`float cycle=stride.x*12.0+step(0.0,position.x)*3.14159;
 float amount=(1.0-smoothstep(2.0,26.0,position.y))*stride.y;
 transformed.z+=sin(cycle)*7.0*amount;transformed.y+=max(0.0,cos(cycle))*5.0*amount;`:''}`);
 if(tracks)shader.fragmentShader='varying vec4 motion;\n'+shader.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 if(motion.y<14.0 && motion.z>-10.0 && abs(normal.x)>0.1){
 float d=motion.z-motion.w*118.0;
 diffuseColor.rgb*=0.78+0.22*smoothstep(0.04,0.22,abs(fract(d/7.0)-0.5));}`.replace(' && abs(normal.x)>0.1',''))
 }
 }
}
