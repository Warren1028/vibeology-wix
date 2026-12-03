(function(){
 var d=document.documentElement,el=document.getElementById('viIntro');if(!el)return;
 if(!d.classList.contains('vi-on')){el.remove();return}
 var pos=el.querySelector('.vi-pos'),logo=el.querySelector('.vi-logo'),ring=el.querySelector('.vi-ring');
 var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 var T1=3850,REV=580,anim=null,raf=0,done=false,t0=0;
 function mark(){try{sessionStorage.setItem('vibe-intro','1')}catch(e){}}
 function end(){if(done)return;done=true;cancelAnimationFrame(raf);mark();d.classList.remove('vi-on');el.remove()}
 function fadeOut(){if(done)return;if(anim)anim.cancel();cancelAnimationFrame(raf);el.style.transition='opacity .45s';el.style.opacity='0';setTimeout(end,480)}
 if(reduce){logo.style.opacity='1';setTimeout(fadeOut,1400);return}
 el.addEventListener('click',fadeOut);window.addEventListener('keydown',function(e){if(e.key==='Escape')fadeOut()});
 function geom(){var W=el.clientWidth,cx=W/2,cy=pos.offsetTop,vh=Math.min(window.innerHeight,900);
  return{cx:cx,cy:cy,vh:vh,R:Math.hypot(Math.max(cx,W-cx),Math.max(cy,vh-cy))*1.03}}
 var g=geom(),Y=Math.max(260,g.vh-g.cy+90);
 var P='perspective(900px) ';
 function tf(y,r,ry,s){return P+'translateY('+y+'px) rotate('+r+'deg) rotateY('+ry+'deg) scale('+s+')'}
 var o=function(ms){return ms/T1};
 anim=logo.animate([
  {offset:0,opacity:0,transform:tf(Y,90,0,.5)},
  {offset:o(350),opacity:0,transform:tf(Y,90,0,.5),easing:'cubic-bezier(.25,.5,.4,1)'},
  {offset:o(750),opacity:1},
  {offset:o(1250),opacity:1,transform:tf(0,0,0,1)},
  {offset:o(2200),opacity:1,transform:tf(0,0,0,1),easing:'cubic-bezier(.65,0,.35,1)'},
  {offset:o(2700),opacity:1,transform:tf(0,0,360,1)},
  {offset:o(3650),opacity:1,transform:tf(0,0,360,1),filter:'grayscale(0)',easing:'cubic-bezier(.4,0,.8,.6)'},
  {offset:1,opacity:0,transform:tf(0,0,360,1.3),filter:'grayscale(1)'}
 ],{duration:T1,fill:'forwards'});
 function mask(r){var s='radial-gradient(circle at '+g.cx+'px '+g.cy+'px, transparent '+r+'px, #000 '+(r+1)+'px)';el.style.webkitMaskImage=s;el.style.maskImage=s;
  ring.style.width=ring.style.height=(2*r)+'px';ring.style.left=g.cx+'px';ring.style.top=g.cy+'px'}
 anim.onfinish=function(){if(done)return;g=geom();ring.style.opacity='1';var s=performance.now();
  (function step(now){var p=Math.min(1,(now-s)/REV),r=g.R*Math.pow(p,1.35);mask(Math.max(r,4));if(p>.8)ring.style.opacity=String(Math.max(0,1-(p-.8)/.2));
   if(p<1)raf=requestAnimationFrame(step);else end()})(s)};
})();
