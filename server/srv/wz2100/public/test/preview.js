(() => {
 'use strict';
 const image=document.getElementById('download-preview-animation');
 const reducedSource=document.getElementById('preview-motion-source');
 const toggle=document.getElementById('preview-animation-toggle');
 if(!image||!reducedSource||!toggle)return;
 const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
 let playing=!motion.matches;
 function setPlaying(enabled){
  playing=enabled;
  const source=playing?image.dataset.animationSrc:image.dataset.stillSrc;
  reducedSource.srcset=source;
  image.src=source;
  toggle.textContent=playing?'Pause animation':'Play animation';
  toggle.setAttribute('aria-pressed',String(!playing));
 }
 setPlaying(playing);
 toggle.hidden=false;
 toggle.addEventListener('click',()=>setPlaying(!playing));
 motion.addEventListener('change',event=>{if(event.matches)setPlaying(false);});
})();
