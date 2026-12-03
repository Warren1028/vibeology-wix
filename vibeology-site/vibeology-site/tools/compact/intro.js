(function(){var d=document.documentElement,el=document.getElementById('viIntro');if(!el)return;if(!d.classList.contains('vi-on')){el.remove();return}
var done=false,t1,t2;function finish(){if(done)return;done=true;clearTimeout(t1);clearTimeout(t2);try{sessionStorage.setItem('vibe-intro','1')}catch(e){}d.classList.add('vi-rev');el.classList.add('vi-out');d.classList.remove('vi-on');setTimeout(function(){el.remove();d.classList.remove('vi-rev')},1500)}
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
requestAnimationFrame(function(){requestAnimationFrame(function(){d.classList.add('vi-go')})});
t1=setTimeout(finish,reduce?1800:3900);el.addEventListener('click',finish);window.addEventListener('keydown',function(e){if(e.key==='Escape')finish()});
})();