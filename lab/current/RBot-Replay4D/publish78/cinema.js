const cinemaBtn=$('cinema'),exitBtn=$('exitFilm');
let savedView=null,hideTimer;
function revealExit(){
 if(!savedView)return;
 exitBtn.hidden=false;clearTimeout(hideTimer);
 hideTimer=setTimeout(()=>exitBtn.hidden=true,2200)
}
function cinemaToggle(){
 cancelMove();drag=null;
 if(!savedView){
  savedView={mode,dist,angle,pitch,tx,tz,selected,shown,playing,lastPitch,lastAngle,lastDist};
  cinemaBtn.blur();showTech(false);selected=-1;mode='follow';
  document.body.classList.add('film');resize();reset();
  if(time>=duration)seek(0);
  playing=true;revealExit();
 }else{
  clearTimeout(hideTimer);exitBtn.hidden=true;
  document.body.classList.remove('film');resize();
  ({mode,dist,angle,pitch,tx,tz,selected,playing,lastPitch,lastAngle,lastDist}=savedView);
  showTech(savedView.shown);savedView=null;dirty=true;
  if(time>=duration)playing=false
 }
}
cinemaBtn.onclick=exitBtn.onclick=cinemaToggle;
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='SELECT')return;
 if(e.code==='KeyC'||(savedView&&e.key==='Escape')){
  e.stopImmediatePropagation();e.preventDefault();if(!e.repeat)cinemaToggle()
 }else if(savedView&&['KeyW','KeyA','KeyS','KeyD'].includes(e.code))e.stopImmediatePropagation()
},true);
view.addEventListener('pointermove',revealExit);
view.addEventListener('pointerdown',e=>{if(savedView&&e.target===canvas){e.stopImmediatePropagation();revealExit()}},true);
view.addEventListener('wheel',e=>{if(savedView){e.preventDefault();e.stopImmediatePropagation()}},{capture:true,passive:false});
