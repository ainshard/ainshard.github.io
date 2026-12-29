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
 // 로고 글자 간격: '클린' 실제 폭을 재서 '솔루션' 위치를 맞춤(기기 글꼴이 달라도 간격 일정)
 $$('.brand .wm').forEach(function(w){try{var t=w.querySelector('text.wk'),x=t.getBBox().width+5,ss=w.querySelectorAll('text[x="68"]');ss.forEach(function(e){e.setAttribute('x',x)});var e=ss[ss.length-1].getBBox();w.setAttribute('viewBox','0 5 '+Math.ceil(x+e.width+4)+' 27');w.style.width='auto'}catch(e){}});
 // 네이버 블로그 링크: 폰은 모바일 주소, PC는 PC 주소로 열기
 var mob=/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent)||(navigator.maxTouchPoints>1&&/Macintosh/.test(navigator.userAgent));
 $$('a[href*="blog.naver.com"]').forEach(function(a){var h=a.getAttribute('href');a.setAttribute('href',mob?h.replace('://blog.naver.com','://m.blog.naver.com'):h.replace('://m.blog.naver.com','://blog.naver.com'))});
 // list pagers + kind filter
 function pagerize(list,nav,per,anchor){if(!list||!nav)return null;var all=$$('.post',list),cur=all,p=0;
  function btn(t,k,lab,on,dis){var b=document.createElement('button');b.type='button';b.textContent=t;if(lab)b.setAttribute('aria-label',lab);if(on){b.className='on';b.setAttribute('aria-current','page')}if(dis)b.disabled=true;else if(k!=null)b.addEventListener('click',function(){p=k;draw(true)});nav.appendChild(b)}
  function gap(){var s=document.createElement('span');s.className='gap';s.textContent='…';nav.appendChild(s)}
  function draw(sc){var pn=Math.ceil(cur.length/per);all.forEach(function(a){a.hidden=true});cur.forEach(function(a,j){a.hidden=Math.floor(j/per)!==p});nav.innerHTML='';
   if(pn>1){btn('‹',p-1,'이전 페이지',false,p==0);var lo=Math.max(0,Math.min(p-2,pn-5)),hi=Math.min(pn-1,lo+4);
    if(lo>0){btn('1',0);if(lo>1)gap()}for(var i=lo;i<=hi;i++)btn(String(i+1),i,null,i==p);if(hi<pn-1){if(hi<pn-2)gap();btn(String(pn),pn-1)}
    btn('›',p+1,'다음 페이지',false,p==pn-1)}
   if(sc&&anchor)anchor.scrollIntoView({block:'start',behavior:reduce?'auto':'smooth'})}
  draw(false);return function(k){cur=k?all.filter(function(a){return a.getAttribute('data-k')==k}):all;p=0;draw(false);return cur.length}}
 var fr=pagerize($('#rlist'),$('#rpager'),9,$('#rlist'));var f1=pagerize($('#nlist'),$('#npager'),6,$('#blog')),f2=pagerize($('#clist'),$('#cpager'),10,$('#cases')),kc=$('#kchips');
 if(kc&&(f1||f2)){var ck=$('#ckind'),cc=$('#ccount');kc.hidden=false;
  $$('button',kc).forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-k'),n=0;
   $$('button',kc).forEach(function(x){x.classList.toggle('on',x==b);x.setAttribute('aria-pressed',x==b?'true':'false')});
   if(f1)n=f1(k);if(f2)n=f2(k);if(ck)ck.textContent=k||'전체';if(cc)cc.textContent=n+'편'})})}
 // tabs
 $$('[data-tabs]').forEach(function(t){var bs=$$('button',t),ps=$$('.panel',t.parentNode);
  function go(i){bs.forEach(function(b,j){b.setAttribute('aria-selected',j==i)});ps.forEach(function(p,j){p.classList.toggle('on',j==i)})}
  bs.forEach(function(b,i){b.addEventListener('click',function(){go(i)})});go(0)});
 // compare
 $$('.cmp').forEach(function(c){var r=$('input',c),on=c.classList.contains('auto')&&!reduce,t0=0,vis=false;
  r.addEventListener('input',function(){on=false;c.style.setProperty('--p',r.value+'%')});
  if(!on)return;['pointerdown','touchstart','focusin'].forEach(function(e){c.addEventListener(e,function(){on=false},{passive:true})});
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting}).observe(c);else vis=true;
  // 전후 사진 자동 왕복(약 4.5초 주기), 손잡이를 만지면 멈춤
  function sw(ts){if(!on)return;if(vis){if(!t0)t0=ts;var v=50+38*Math.sin((ts-t0)/4500*2*Math.PI);c.style.setProperty('--p',v+'%');r.value=v}requestAnimationFrame(sw)}
  requestAnimationFrame(sw)});
 // card stack
 var cs=$('#cs');if(cs){var cards=$$('.cs-card',cs),dots=$$('.cs-dots i',cs),top=0,tm;
  function lay(){cards.forEach(function(c,i){c.dataset.p=(i-top+cards.length)%cards.length});dots.forEach(function(d,i){d.classList.toggle('on',i==top)})}
  function mv(n){top=(top+n+cards.length)%cards.length;lay()}
  function auto(){clearInterval(tm);if(!reduce&&!cs.contains(document.activeElement))tm=setInterval(function(){mv(1)},6000)}
  $$('[data-cs]',cs).forEach(function(b){b.addEventListener('click',function(){mv(b.dataset.cs=='next'?1:-1);auto()})});
  cards.forEach(function(c,i){c.addEventListener('click',function(e){if(c.dataset.p!='0'){e.preventDefault();top=i;lay();auto()}})});
  cs.addEventListener('mouseenter',function(){clearInterval(tm)});cs.addEventListener('mouseleave',auto);cs.addEventListener('focusin',function(){clearInterval(tm)});cs.addEventListener('focusout',auto);lay();auto()}
 // reviews (HTML은 이미 렌더됨 — JS는 움직임·필터만 보강)
 var mq=$('#mq');
 if(mq){var vp=$('.mq-vp',mq),tr=$('#mqtr');
  $$('.rcard',tr).map(function(c){var z=c.cloneNode(true);z.setAttribute('aria-hidden','true');z.setAttribute('tabindex','-1');return z}).forEach(function(z){tr.appendChild(z)});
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
 if(rl)$$('.filters button').forEach(function(b){b.addEventListener('click',function(){$$('.filters button').forEach(function(z){z.classList.remove('on');z.setAttribute('aria-pressed','false')});b.classList.add('on');b.setAttribute('aria-pressed','true');if(fr)fr(b.dataset.f=='all'?null:b.dataset.f)})});
})();

// ── 클린솔루션 자체 방문·문의 집계 (Cloudflare Worker /api/hit, 2026-12-29) ──
// 페이지뷰(pv)·당일 첫 방문(uv)·네이버 예약 클릭(booking)·문자(sms)·전화(tel)만 보낸다. IP·쿠키·개인정보 없음.
(function(){
 try{
  if(navigator.webdriver) return;
  var h=location.hostname;
  if(!h||h==='localhost'||h==='127.0.0.1'||h==='::1') return;
  var day=new Date(Date.now()+9*3600000).toISOString().slice(0,10);
  var send=function(e,uv){
   try{
    var body=JSON.stringify({e:e,p:location.pathname||'/',uv:uv?1:0});
    if(navigator.sendBeacon&&navigator.sendBeacon('/api/hit',new Blob([body],{type:'text/plain'}))) return;
    fetch('/api/hit',{method:'POST',keepalive:true,headers:{'Content-Type':'text/plain'},body:body}).catch(function(){});
   }catch(_){}
  };
  var first=false,k='cs_uv_'+day;
  try{if(!localStorage.getItem(k)){first=true;localStorage.setItem(k,day)}}catch(_){}
  send('pv',first);
  document.addEventListener('click',function(ev){
   var t=ev.target,a=(t&&t.closest)?t.closest('a[href]'):null;
   if(!a) return;
   var href=a.getAttribute('href')||'';
   if(href.indexOf('booking.naver.com')>-1) send('booking',0);
   else if(href.indexOf('sms:')===0) send('sms',0);
   else if(href.indexOf('tel:')===0) send('tel',0);
  },true);
 }catch(_){}
})();
