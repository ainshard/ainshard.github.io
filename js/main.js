(function(){
 var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))};
 var hd=$('.hd'),bg=$('.burger'),nv=$('.nav');
 var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 var ly=scrollY,tg=$('#nav-tog');
 addEventListener('scroll',function(){var y=scrollY;hd.classList.toggle('sc',y>8);if(Math.abs(y-ly)<6)return;hd.classList.toggle('hide',y>ly&&y>120&&!(tg&&tg.checked));ly=y},{passive:true});
 var io=('IntersectionObserver' in window)?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'}):null;
 if(!reduce)document.documentElement.classList.add('anim-ready');
 setTimeout(function(){$$('.rv').forEach(function(e){e.classList.add('in')})},1200);
 $$('.rv').forEach(function(e){if(io)io.observe(e);else e.classList.add('in')});
 function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.textContent=h;return e}
 function reveal(n){if(io)io.observe(n);else n.classList.add('in')}
 // hero parallax
 var hr=$('.hero.photo');
 if(hr&&!reduce){var tk=false;addEventListener('scroll',function(){if(tk)return;tk=true;requestAnimationFrame(function(){tk=false;if(scrollY<hr.offsetHeight+200)hr.style.setProperty('--py',(scrollY*.25).toFixed(1)+'px')})},{passive:true})}
 // case pager + kind filter
 var cl=$('#clist'),cp=$('#cpager'),nl=$('#nlist'),kc=$('#kchips');if(cl&&cp){var all=$$('.post',cl),cur=all,per=10,pg=0;
  function draw(sc){var pn=Math.ceil(cur.length/per);all.forEach(function(a){a.hidden=true});cur.forEach(function(a,j){a.hidden=Math.floor(j/per)!==pg});
   cp.innerHTML='';if(pn>1)for(var i=0;i<pn;i++){var b=document.createElement('button');b.type='button';b.textContent=i+1;if(i==pg){b.className='on';b.setAttribute('aria-current','page')}b.addEventListener('click',(function(k){return function(){pg=k;draw(true)}})(i));cp.appendChild(b)}
   if(sc)$('#cases').scrollIntoView({block:'start',behavior:reduce?'auto':'smooth'})}
  draw(false);
  if(kc&&nl){var nl0=nl.innerHTML,ck=$('#ckind'),cc=$('#ccount');kc.hidden=false;
   $$('button',kc).forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-k');
    $$('button',kc).forEach(function(x){x.classList.toggle('on',x==b);x.setAttribute('aria-pressed',x==b?'true':'false')});
    cur=k?all.filter(function(a){return a.getAttribute('data-k')==k}):all;pg=0;draw(false);
    if(k){nl.innerHTML='';cur.slice(0,6).forEach(function(a){var c=a.cloneNode(true);c.hidden=false;nl.appendChild(c)})}else nl.innerHTML=nl0;
    if(ck)ck.textContent=k||'전체';if(cc)cc.textContent=cur.length+'편'})})}}
 // tabs
 $$('[data-tabs]').forEach(function(t){var bs=$$('button',t),ps=$$('.panel',t.parentNode);
  function go(i){bs.forEach(function(b,j){b.setAttribute('aria-selected',j==i)});ps.forEach(function(p,j){p.classList.toggle('on',j==i)})}
  bs.forEach(function(b,i){b.addEventListener('click',function(){go(i)})});go(0)});
 // compare
 $$('.cmp').forEach(function(c){var r=$('input',c);r.addEventListener('input',function(){c.style.setProperty('--p',r.value+'%')})});
 // card stack
 var cs=$('#cs');if(cs){var cards=$$('.cs-card',cs),dots=$$('.cs-dots i',cs),top=0,tm;
  function lay(){cards.forEach(function(c,i){c.dataset.p=(i-top+cards.length)%cards.length});dots.forEach(function(d,i){d.classList.toggle('on',i==top)})}
  function mv(n){top=(top+n+cards.length)%cards.length;lay()}
  function auto(){clearInterval(tm);if(!reduce)tm=setInterval(function(){mv(1)},6000)}
  $$('[data-cs]',cs).forEach(function(b){b.addEventListener('click',function(){mv(b.dataset.cs=='next'?1:-1);auto()})});
  cards.forEach(function(c,i){c.addEventListener('click',function(e){if(c.dataset.p!='0'){e.preventDefault();top=i;lay();auto()}})});
  cs.addEventListener('mouseenter',function(){clearInterval(tm)});cs.addEventListener('mouseleave',auto);lay();auto()}
 // reviews (HTML은 이미 렌더됨 — JS는 움직임·필터만 보강)
 var mq=$('#mq');
 if(mq){var vp=$('.mq-vp',mq),tr=$('#mqtr');
  $$('.rcard',tr).map(function(c){var z=c.cloneNode(true);z.setAttribute('aria-hidden','true');return z}).forEach(function(z){tr.appendChild(z)});
  var pos=0,hold=false,paused=reduce,pb=$('[data-mq="pp"]',mq),tmo;
  function half(){return tr.scrollWidth/2}
  function sync(){pos=vp.scrollLeft}
  function step(){if(!hold&&!paused){if(Math.abs(vp.scrollLeft-pos)>2)sync();pos+=.6;if(pos>=half())pos-=half();vp.scrollLeft=pos}requestAnimationFrame(step)}
  function nudge(dir){hold=true;clearTimeout(tmo);var w=tr.firstChild.offsetWidth+18,x=vp.scrollLeft+dir*w;if(x<0){vp.scrollLeft+=half();x+=half()}vp.scrollTo({left:x,behavior:reduce?'auto':'smooth'});tmo=setTimeout(function(){sync();hold=false},1500)}
  vp.addEventListener('scroll',function(){if(vp.scrollLeft>=half()){vp.scrollLeft-=half();sync()}},{passive:true});
  ['mouseenter','focusin','touchstart'].forEach(function(e){mq.addEventListener(e,function(){hold=true},{passive:true})});
  ['mouseleave','focusout','touchend'].forEach(function(e){mq.addEventListener(e,function(){clearTimeout(tmo);tmo=setTimeout(function(){sync();hold=false},800)},{passive:true})});
  $$('[data-mq]',mq).forEach(function(b){b.addEventListener('click',function(){var a=b.dataset.mq;if(a=='pp'){paused=!paused;b.setAttribute('aria-pressed',paused);b.textContent=paused?'재생':'일시정지'}else nudge(a=='next'?1:-1)})});
  if(reduce&&pb){pb.setAttribute('aria-pressed',true);pb.textContent='재생'}
  requestAnimationFrame(step)}
 var rl=$('#rlist');
 if(rl)$$('.filters button').forEach(function(b){b.addEventListener('click',function(){$$('.filters button').forEach(function(z){z.classList.remove('on')});b.classList.add('on');$$('.rcard',rl).forEach(function(k){k.hidden=!(b.dataset.f=='all'||k.dataset.ch==b.dataset.f)})})});
})();
