import re,os,json
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 이 파일이 있는 저장소에만 쓴다. 전에는 어디서 돌려도 원래 저장소에 써져 밤 자동 갱신에 섞일 수 있었다(2026-12-24)
import hashlib as _hl; CSSV=_hl.md5(open('css/style.css','rb').read()).hexdigest()[:8]  # 캐시 무효화(형원님 2026-12-12: 발행 후 화면 안 바뀜)
BK='https://booking.naver.com/booking/13/bizes/1701528'
VER='<meta name="business-profile-verification" content="1IsJrJ72BEPwMk8QyOMPv__3uKU5G9s9trcU1wVb_5I"><meta name="naver-site-verification" content="e8f8cdb29af5e98bee598ea197807dca4ca594b0" />'
TELH='01080486321'; TELS='010-8048-6321'
BIZLINE='상호 클린솔루션 · 대표 송형원 · 사업자등록번호 459-78-00540'
BIZADDR='사업장 부산 강서구 명지국제7로 133 · 부산 전역·김해 방문 케어'
NAV=[('index.html','홈'),('services.html','케어 공정'),('pricing.html','가격'),('reviews.html','후기'),('news.html','소식')]
LB={"@context":"https://schema.org","@type":"LocalBusiness","@id":"https://clean-solution.co.kr/#business","name":"클린솔루션","legalName":"클린솔루션","url":"https://clean-solution.co.kr/","image":"https://clean-solution.co.kr/img/logo.png","description":"부산·김해 매트리스·소파·카페트 방문 스팀 케어. UV-C 살균, 고온 스팀(추가금 없음), 피톤치드 마무리.","telephone":"+82-10-8048-6321","address":{"@type":"PostalAddress","addressLocality":"강서구 명지동","addressRegion":"부산광역시","addressCountry":"KR"},"areaServed":[{"@type":"City","name":"부산광역시"},{"@type":"AdministrativeArea","name":"부산 강서구"},{"@type":"AdministrativeArea","name":"부산 강서구 명지동"},{"@type":"AdministrativeArea","name":"부산 사하구"},{"@type":"AdministrativeArea","name":"부산 해운대구"},{"@type":"AdministrativeArea","name":"부산 수영구"},{"@type":"AdministrativeArea","name":"부산 동래구"},{"@type":"AdministrativeArea","name":"부산 부산진구"},{"@type":"AdministrativeArea","name":"부산 연제구"},{"@type":"City","name":"김해시"}],"priceRange":"₩25,000~₩210,000","sameAs":["https://blog.naver.com/home_care_solution","https://m.place.naver.com/place/2029701200/home","https://www.instagram.com/119sofa/"]}
# 첫 화면에만 붙이는 업체 정보: 주소·24시간 영업(형원님 승인 #35799)·로고. 네이버 안내대로 같은 주소를 여러 쪽에 되풀이하지 않는다.
LBHOME={**LB,"logo":"https://clean-solution.co.kr/img/logo.png","address":{**LB["address"],"streetAddress":"명지국제7로 133"},"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"00:00","closes":"23:59"}}
def _j(f):
    try: return json.dumps(json.load(open(f)),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    except Exception: return 'null'
# 콘텐츠 차단기 대비: JS·초기 데이터를 HTML에 인라인(외부 js/main.js·json 요청 불필요)
INLINE_JS=open('js/main.js').read().replace('</script','<\\/script')
# 차단기·JS 비활성 대비: 후기·소식·카드 문구는 전부 빌드 시 정적 HTML로 렌더(JS는 움직임 보강만)
import html as _h
BLOGU='https://blog.naver.com/home_care_solution'; IGU='https://www.instagram.com/119sofa/'
IG_SVG='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/></svg>'
NB_SVG='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5" fill="#03C75A"/><path d="M8 7h2.6l2.8 4.4V7H16v10h-2.6l-2.8-4.4V17H8z" fill="#fff"/></svg>'
SNS_NAV=f'<a class="sns" href="{BLOGU}" target="_blank" rel="noopener" aria-label="네이버 블로그">{NB_SVG}</a><a class="sns ig" href="{IGU}" target="_blank" rel="noopener" aria-label="인스타그램 @119sofa">{IG_SVG}</a>'
SNS_FLOAT='<div class="fsns">'+f'<a class="f" href="{BLOGU}" target="_blank" rel="noopener" aria-label="네이버 블로그">'+NB_SVG.replace('width="18" height="18"','width="26" height="26"')+'</a>'+f'<a class="f ig" href="{IGU}" target="_blank" rel="noopener" aria-label="인스타그램 @119sofa">'+IG_SVG.replace('width="18" height="18"','width="24" height="24"')+'</a>'+f'<a class="f bk" href="{BK}" target="_blank" rel="noopener" aria-label="예약하기">예약</a></div>'
# 플레이스 리뷰 수: seo_insights.track_own_reviews() 가 매일 00:08 기록하는 방문자+블로그 리뷰 합 (실패 시 178)
try:
    _rs=json.load(open('/home/ubuntu/blog_bot/seo_review_history.json'))['series'][-1]; REVTOTAL=int(_rs['visitor_reviews'])+int(_rs['blog_reviews'])
except Exception:
    REVTOTAL=178
NEWS=json.load(open('data/news.json'))['posts']; ALLP=json.load(open('data/news.json')).get('all',[]); REV=json.loads(re.sub(r'\s*0507[-.\s]?\d{3,4}[-.\s]?\d{4}','',json.dumps(json.load(open('data/reviews.json')),ensure_ascii=False)).replace('비치움 클린솔루션','클린솔루션').replace('비치움','클린솔루션'))  # 2026-12-19 #35793 옛 상호 치환 · 2026-12-24 후기 속 플레이스 번호(0507) 가림(홈페이지 번호와 나눠 쓰기)
KEY=['맑은 물이 나올 때까지','때가 빠질 때까지','하얀물로 될 때까지','구정물을 보고 깜짝 놀랐어요','피톤치드','살균소독','추가금 없이','안전한 세정제','악취가 사라진','냄새도 잡혀서','스팀케어','UV-C 살균','UV 살균','땀이 송글송글','더 깨끗하게 청소된 게 티가 나네요','꼼꼼하게']
NVHL=next((c.get('hl',{}) for c in REV['channels'] if c['id']=='naver'),{})
NOHL=re.compile('%|비염|아토피|알러지|알레르기|살균소독|살균도|흔적|안전한')  # 손님 말은 그대로 두되 과장·건강 이야기는 굵게 하지 않는다
def _hl(t,pick=None):
    m=[]
    for k in (pick or KEY):
        if NOHL.search(k): continue
        i=t.find(k)
        if i>=0: m.append((i,i+len(k)))
    m.sort(); out=[];e=0
    for r in m:
        if r[0]>=e and len(out)<2: out.append(r);e=r[1]
    o='';pos=0
    for a,b in out: o+=_h.escape(t[pos:a])+'<mark>'+_h.escape(t[a:b])+'</mark>';pos=b
    return o+_h.escape(t[pos:])
def _rvc(i):
    return sum(1 for x in reviews_all() if x[0]==i)
def reviews_all():
    al=[]
    for c in REV['channels']:
        for x in c.get('excerpts',[]):
            m=re.match(r'^“?(.*?)”?\s—\s(.+?)\s·\s(\d{4}-\d\d-\d\d)\s·\s★([\d.]+)',x)
            al.append((c['id'],c['name'].split('·')[0],m.group(1) if m else x,m.group(2) if m else '',m.group(3) if m else ''))
    for c in REV['channels']:
        for x in c.get('items',[]):          # 블로그 후기(제3자 블로거 원문 발췌) — 별점 없음
            al.append((c['id'],c['name'].split('·')[0],x['text'],x['who'],x['date'],x['key']))
    return al
RVURL={'naver':'https://m.place.naver.com/place/2029701200/review/visitor'}
RVURL.update({c['id']:c['url'] for c in REV['channels'] if c['id']!='naver'})
# 네이버 개별 후기 고유 주소(플레이스 리뷰 ID, 2026-12-12 확인). 없는 후기는 리뷰 목록으로.
NVREV=next((c.get('links',{}) for c in REV['channels'] if c['id']=='naver'),{})
BLREV=next((c.get('links',{}) for c in REV['channels'] if c['id']=='blog'),{})
BLHL=next((c.get('hl',{}) for c in REV['channels'] if c['id']=='blog'),{})
def rvurl(i,who,d='',key=''):
    if i=='blog':
        return BLREV.get(key or f'{who}|{d}') or RVURL.get('blog','reviews.html')
    if i=='naver':
        v=NVREV.get(f'{who}|{d}')
        if v: return 'https://m.place.naver.com/my/review/'+v
    return RVURL.get(i,'reviews.html')
def _wd(d):
    try:
        import datetime as _dt; return d+' ('+'월화수목금토일'[_dt.date.fromisoformat(d).weekday()]+')'
    except Exception: return d
def rcard(x,extra='',attr=''):
    i,ch,t,who,d=x[:5]; key=x[5] if len(x)>5 else ''
    stars='' if i=='blog' else '<span class="stars">★★★★★</span>'
    return f'<a class="rcard{extra}" data-ch="{i}"{attr} href="{rvurl(i,who,d,key)}" target="_blank" rel="noopener" aria-label="{_h.escape(ch)} 실제 후기 보기: {_h.escape(who)}"><div class="top"><span class="ch">{_h.escape(ch)}</span>{stars}</div><p>“{_hl(t,NVHL.get(f'{who}|{d}') if i=='naver' else BLHL.get(key) if i=='blog' else None)}”</p><div class="who">{_h.escape(who)} · {_wd(d)}</div></a>'
def news_card_txt(i):
    p=NEWS[i]; return _h.escape(p['title']),_h.escape(p['date']+' · '+p['kind']),_h.escape(p['url'])
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
def _fb(m):
    t=m.group(0)
    return t if 'onerror' in t else t[:-1]+' onerror="this.onerror=null;this.src=\'img/logo.png\';this.style.objectFit=\'contain\'">'
SITE='https://clean-solution.co.kr/'
def _crumb(fn,title):
    # 첫 화면은 WebSite, 나머지는 '홈 > 메뉴 이름'
    if fn=='index.html':
        return {"@context":"https://schema.org","@type":"WebSite","@id":SITE+"#website","name":LB["name"],"url":SITE,"inLanguage":"ko-KR","publisher":{"@id":LB["@id"]}}
    nm=dict(NAV).get(fn) or title.split('|')[0].strip()
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"홈","item":SITE},{"@type":"ListItem","position":2,"name":nm,"item":SITE+fn}]}
def page(fn,title,desc,body,body_cls='',extra=''):
    body=re.sub(r'<img [^>]*src="img/[^"]+"[^>]*>',_fb,body)
    nav=''.join(f'<a href="{h}"{" class=on aria-current=page" if h==fn else ""}>{t}</a>' for h,t in NAV)
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
{VER}
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="format-detection" content="telephone=no">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://clean-solution.co.kr/{'' if fn=='index.html' else fn}">
<meta property="og:image" content="https://clean-solution.co.kr/img/logo.png">
<meta property="og:image:width" content="639">
<meta property="og:image:height" content="430">
<meta property="og:image:alt" content="클린솔루션 로고">
<meta property="og:site_name" content="클린솔루션">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#0d1714">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png"><link rel="apple-touch-icon" href="img/favicon-180.png">
<link rel="canonical" href="https://clean-solution.co.kr/{"" if fn=="index.html" else fn}">
<link rel="stylesheet" href="css/style.css?v={CSSV}"><noscript><style>.panel{{display:block}}.panel.faq{{display:grid}}</style></noscript>
{ld(LBHOME if fn=='index.html' else LB)}
{ld(_crumb(fn,title))}
{extra}
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="hd"><div class="pill">
<a class="brand" href="index.html"><svg class="bmark" viewBox="0 7 50 27" width="50" height="27" aria-hidden="true" focusable="false"><g class="sf" fill="none" stroke="#5bb8de" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21v-7a3.5 3.5 0 0 1 3.5-3.5h19A3.5 3.5 0 0 1 38 14v7"/><rect x="5" y="18" width="8" height="12" rx="3"/><rect x="37" y="18" width="8" height="12" rx="3"/><path d="M13 25h24M13 30h24M9 30v3M41 30v3"/></g><g class="sp" fill="#fbbf24"><g transform="translate(33 10.5)"><g class="s1"><path d="M0-4Q.7-.7 4 0Q.7.7 0 4Q-.7.7-4 0Q-.7-.7 0-4z"/></g></g><g transform="translate(18 12)"><g class="s2"><path d="M0-2.6Q.5-.5 2.6 0Q.5.5 0 2.6Q-.5.5-2.6 0Q-.5-.5 0-2.6z"/></g></g><g transform="translate(25.5 9)"><g class="s3"><path d="M0-2.6Q.5-.5 2.6 0Q.5.5 0 2.6Q-.5.5-2.6 0Q-.5-.5 0-2.6z"/></g></g></g></svg><svg class="wm" viewBox="0 5 154 27" width="154" height="27" aria-hidden="true" focusable="false"><defs><clipPath id="wm-a"><text x="0" y="28">클린</text><text x="68" y="28">솔루션</text></clipPath><clipPath id="wm-k"><text x="0" y="28">클린</text></clipPath><clipPath id="wm-s"><text x="68" y="28">솔루션</text></clipPath><linearGradient id="wm-g" gradientUnits="userSpaceOnUse" x1="-44" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#10b981"/><stop offset="1" stop-color="#38bdf8"/></linearGradient><path id="wm-w" d="M-400 -6H0q9 6 0 12t0 12t0 12t0 12t0 12H-400z"/></defs><text class="wk" x="0" y="28">클린</text><text x="68" y="28" fill="#10b981">솔루션</text><g clip-path="url(#wm-a)"><use class="wc" href="#wm-w" fill="url(#wm-g)"/></g><g class="wl"><g clip-path="url(#wm-k)"><use href="#wm-w" fill="#fff"/></g><g clip-path="url(#wm-s)"><use href="#wm-w" fill="#10b981"/></g></g><g class="sp" fill="#fbbf24"><g transform="translate(51 5)"><g class="s1"><path d="M0-5Q.9-.9 5 0Q.9.9 0 5Q-.9.9-5 0Q-.9-.9 0-5z"/></g></g><g transform="translate(20 3)"><g class="s2"><path d="M0-5Q.9-.9 5 0Q.9.9 0 5Q-.9.9-5 0Q-.9-.9 0-5z"/></g></g><g transform="translate(15 27)" fill="#fff"><g class="s3"><path d="M0-7Q1.3-1.3 7 0Q1.3 1.3 0 7Q-1.3 1.3-7 0Q-1.3-1.3 0-7z"/></g></g></g></svg><span class="sr-only">클린솔루션</span></a>
<input type="checkbox" id="nav-tog" class="nav-tog" hidden><label for="nav-tog" class="burger" role="button" aria-label="메뉴"><i></i><i></i></label>
<nav class="nav" aria-label="주요 메뉴">{nav}{SNS_NAV}<a class="cta" href="{BK}" target="_blank" rel="noopener">예약하기</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
<div><b>클린솔루션</b><p>부산 전역·김해 방문 케어</p><p><a href="privacy.html">개인정보처리방침</a></p></div>
<div><b>페이지</b>{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV)}</div>
<div><b>채널</b><a href="{BK}" target="_blank" rel="noopener">네이버 예약</a><a href="https://blog.naver.com/home_care_solution" target="_blank" rel="noopener">네이버 블로그</a><a href="https://m.place.naver.com/place/2029701200/home" target="_blank" rel="noopener">네이버 플레이스</a><a href="https://www.instagram.com/119sofa/" target="_blank" rel="noopener">인스타그램 @119sofa</a><a href="tel:{TELH}">전화 {TELS}</a><a href="sms:{TELH}">문자로 사진견적</a></div>
<div class="biz"><p>{BIZLINE}</p><p>{BIZADDR}</p><p>© 2026 Clean Solution. All rights reserved.</p></div>
</div></footer>
<div class="fb"><a class="t" href="tel:{TELH}" aria-label="전화 문의 {TELS}">전화</a><a class="s" href="sms:{TELH}" aria-label="문자로 사진견적 보내기">문자 견적</a><a href="{BK}" target="_blank" rel="noopener" aria-label="네이버 예약">예약</a></div>
{SNS_FLOAT}
<script>{INLINE_JS}</script>
</body>
</html>
'''
def band(h='깨끗해진 하루를 예약하세요',p='방문 가능한 날짜는 네이버 예약에서 바로 확인할 수 있습니다. 사진으로 견적이 궁금하면 문자로 보내주세요.'):
    return f'<section class="band"><div class="wrap rv"><h2>{h}</h2><p>{p}</p><div class="row"><a class="btn light" href="{BK}" target="_blank" rel="noopener">네이버로 예약하기</a><a class="btn line" href="sms:{TELH}">문자로 사진견적</a><a class="btn line" href="tel:{TELH}">전화 문의</a></div></div></section>'

# ---------- index
# ---------- AEO 직답 블록 (가격·공정 수치는 가격표·공정 정본과 동일)
def _man(t):
    f=lambda n:(f'{n//10}' if n%10==0 else f'{n/10:g}')+'만'
    t=re.sub(r'(\d+),000~(\d+),000원',lambda m:f'{f(int(m.group(1)))}~{f(int(m.group(2)))}원',t)
    return re.sub(r'(\d+),000원',lambda m:f'{f(int(m.group(1)))}원',t)
def _qa_html(qs,title,eyebrow='QUICK ANSWER',short=False):
    if short: qs=[(q,_man(a)) for q,a in qs]
    return f'<section class="qa"><div class="wrap"><p class="eyebrow rv">{eyebrow}</p><h2 class="rv">{title}</h2><div class="faq rv">'+''.join(f'<details open><summary>{_h.escape(q)}</summary><p>{_h.escape(a)}</p></details>' for q,a in qs)+'</div></div></section>'
def _faq_ld(qs): return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qs]}
IDX_QS=[('부산 매트리스 청소 가격은 얼마인가요?','건식·습식·고온 스팀을 모두 포함해 싱글·슈퍼싱글 80,000원, 퀸·더블 90,000원, 킹 100,000원, 라지킹 120,000원입니다. 후면 케어는 40,000~70,000원으로 추가 선택할 수 있고, 고온 스팀 추가금은 0원입니다.'),
('부산 소파 청소 가격은 얼마인가요?','패브릭 소파는 건식+습식+스팀 기준 1인(약 0.8m) 60,000원부터 8인 200,000원까지, 가죽 소파는 클리닝+보호크림 기준 1인 70,000원부터 8인 210,000원까지입니다. 소파 가로 길이로 인원수를 정합니다.'),
('청소는 어떤 순서로 진행하나요?','UV-C 살균 → 오염진단 → 건식 → 습식 → 고온 스팀 → 피톤치드 연무, 6단계입니다. 습식은 맑은 물이 나올 때까지 반복하고, 가죽 소파는 스팀 대신 전용 관리로 진행합니다.'),
('청소 후 얼마나 지나야 마르나요?','소재·실내 습도·계절에 따라 다르지만 일반적으로 반나절~하루입니다. 환기와 선풍기·제습기를 함께 쓰면 빨라집니다.'),
('어느 지역까지 방문하나요?','부산 강서구 명지동을 기반으로 강서구·사하구·해운대구·수영구·동래구·부산진구·연제구 등 부산 전역과 김해시를 방문합니다.')]
IDXQ=_qa_html(IDX_QS,'부산 매트리스 청소·부산 소파 청소, 핵심만 먼저 답해드립니다',short=True)
IDXQA=f'''<section class="qa"><div class="wrap"><p class="eyebrow rv">BY THE NUMBERS</p><h2 class="rv">숫자로 보는 클린솔루션 케어</h2><ul class="gl rv"><li><b>6단계</b> 공정: UV-C 살균·오염진단·건식·습식·고온 스팀·피톤치드 연무</li><li><b>분당 40,000번</b> 진동 흡입으로 섬유 속 먼지를 먼저 회수</li><li><b>0원</b> 스팀 추가금 (고온 스팀 포함 정찰제)</li><li><b>★5.0 · {REVTOTAL}</b> 네이버 플레이스 평점과 리뷰 수</li><li><b>4개 품목</b> 매트리스·패브릭 소파·가죽 소파·카페트, 가격 60,000원~210,000원</li><li><b>반나절~하루</b> 일반적인 건조 시간</li></ul></div></section>'''
MQ=f'''<div class="mq rv" id="mq" role="region" aria-label="고객 후기 가로 슬라이드"><div class="mq-vp" tabindex="0"><div class="mq-tr" id="mqtr">{''.join(rcard(x) for x in reviews_all())}</div></div><div class="wrap"><div class="mq-ctl"><button type="button" data-mq="prev" aria-label="이전 후기">←</button><button type="button" data-mq="next" aria-label="다음 후기">→</button><button type="button" class="pp" data-mq="pp" aria-pressed="false">일시정지</button></div></div></div>'''
# 홈 보강(듀엣 P10 + 스킬 차용, 2026-12-12): 작업 순서 6단계·품목별 전후·품목 카드 시작가·접이식 가격표
PROC='<section class="proc"><div class="wrap">\n<p class="eyebrow rv">HOW WE CARE</p><h2 class="rv">작업 순서 6단계</h2><p class="sub rv">모든 케어가 같은 순서로 진행됩니다. 실제 현장 사진입니다.</p>\n<div class="grid g3 steps6"><article class="card ps rv" style="--d:0.0s"><span class="sq"><img src="img/proc_uvc.jpg?v=20261229" alt="매트리스에 UV-C 자외선을 비추는 작업 사진" loading="lazy"></span><div class="ic">01</div><h3>UV-C 살균</h3><p>빛이 닿는 표면의 위생 관리를 돕습니다. 모든 작업에 기본으로 들어갑니다.</p></article><article class="card ps rv" style="--d:0.08s"><span class="sq"><img src="img/proc_check.jpg" alt="작업 전 매트리스의 누런 얼룩" loading="lazy"></span><div class="ic">02</div><h3>오염진단</h3><p>얼룩·냄새·소재를 먼저 확인하고 케어 방법을 정합니다.</p></article><article class="card ps rv" style="--d:0.16s"><span class="sq"><img src="img/proc_dry.jpg?v=20261229" alt="패브릭 소파에 건식 진동 헤드를 대고 먼지를 털어내는 작업 사진" loading="lazy"></span><div class="ic">03</div><h3>건식</h3><p>진동 흡입으로 섬유 속 먼지와 오염물을 먼저 걷어냅니다.</p></article><article class="card ps rv" style="--d:0.0s"><span class="sq"><img src="img/proc_water.jpg?v=20261229" alt="습식 세척 후 회수한 오염수가 담긴 투명 탱크" loading="lazy"></span><div class="ic">04</div><h3>습식</h3><p>맑은 물이 나올 때까지 세정하고 오염수를 흡입합니다.</p></article><article class="card ps rv" style="--d:0.08s"><span class="sq"><img src="img/proc_steam.jpg?v=20261229" alt="소파에 고온 스팀을 쓰는 작업 사진" loading="lazy"></span><div class="ic">05</div><h3>고온 스팀</h3><p>열과 수증기로 찌든 때를 불려 걷어냅니다. 스팀 추가금은 없습니다.</p></article><article class="card ps rv" style="--d:0.16s"><span class="sq"><img src="img/proc_phyto.jpg?v=20261229" alt="피톤치드 연무로 마무리하는 작업 사진" loading="lazy"></span><div class="ic">06</div><h3>피톤치드 연무</h3><p>청소를 마친 뒤 나무 향으로 마무리합니다.</p></article></div>\n<p class="note rv">가죽 소파는 습식·스팀 대신 전용 클리닝과 보호크림으로 마무리합니다.</p>\n</div></section>\n\n<section style="background:#fff"><div class="wrap">\n<p class="eyebrow rv">BEFORE · AFTER</p><h2 class="rv">품목별 청소 전후</h2><p class="sub rv">같은 자리를 작업 전과 후에 찍었습니다. 가운데 손잡이를 밀어 직접 비교해 보세요.</p>\n<div class="ba3"><div class="rv" style="--d:0.0s"><h3 class="bh">매트리스</h3><div class="cmp auto" role="group" aria-label="매트리스 청소 전후 사진 비교"><div class="pane b"><img src="img/mat2_before.jpg" alt="매트리스 청소 전" loading="lazy"></div><div class="pane a"><img src="img/mat2_after.jpg" alt="매트리스 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="매트리스 비교 슬라이더"></div></div><div class="rv" style="--d:0.08s"><h3 class="bh">패브릭 소파</h3><div class="cmp auto" role="group" aria-label="패브릭 소파 청소 전후 사진 비교"><div class="pane b"><img src="img/sofa_fab1_before.jpg" alt="패브릭 소파 청소 전" loading="lazy"></div><div class="pane a"><img src="img/sofa_fab1_after.jpg" alt="패브릭 소파 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="패브릭 소파 비교 슬라이더"></div></div><div class="rv" style="--d:0.16s"><h3 class="bh">카페트</h3><div class="cmp auto" role="group" aria-label="카페트 청소 전후 사진 비교"><div class="pane b"><img src="img/carpet_b1_before.jpg" alt="카페트 청소 전" loading="lazy"></div><div class="pane a"><img src="img/carpet_b1_after.jpg" alt="카페트 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="카페트 비교 슬라이더"></div></div></div>\n<p class="rv" style="margin-top:28px"><a class="btn ghost" href="news.html#best">작업 사례 더 보기 →</a></p>\n</div></section>\n'
SVC='<p class="eyebrow rv">SERVICES</p><h2 class="rv">맡기실 수 있는 품목과 가격</h2><p class="sub rv">모두 출장비 포함 금액이고, 오염이 심해도 추가금이 없습니다.</p>\n<div class="grid g4"><a class="card lk svc rv" style="--d:0.0s" href="pricing.html"><span class="cim"><img class="cimg" src="img/mat2_after.jpg" alt="매트리스 실제 작업 사진" loading="lazy"></span><h3>매트리스</h3><p class="pr">80,000원부터</p><p>싱글부터 라지킹까지.<br>후면 케어는 선택 옵션입니다.</p><span class="more">가격 보기 →</span></a><a class="card lk svc rv" style="--d:0.06s" href="pricing.html"><span class="cim"><img class="cimg" src="img/sofa_fab1_after.jpg" alt="패브릭 소파 실제 작업 사진" loading="lazy"></span><h3>패브릭 소파</h3><p class="pr">60,000원부터</p><p>1인용부터 8인용까지.<br>인원수 기준으로 케어합니다.</p><span class="more">가격 보기 →</span></a><a class="card lk svc rv" style="--d:0.12s" href="pricing.html"><span class="cim"><img class="cimg" src="img/leather_ba.jpg" alt="가죽 소파 실제 작업 사진" loading="lazy"></span><h3>가죽 소파</h3><p class="pr">70,000원부터</p><p>클리닝 후 보호크림까지<br>한 번에 진행합니다.</p><span class="more">가격 보기 →</span></a><a class="card lk svc rv" style="--d:0.18s" href="pricing.html"><span class="cim"><img class="cimg" src="img/carpet_b1_after.jpg" alt="카페트 실제 작업 사진" loading="lazy"></span><h3>카페트</h3><p class="pr">70,000원부터</p><p>가장 긴 변 기준입니다.<br>1m 70,000원 · 5m 150,000원</p><span class="more">가격 보기 →</span></a></div>\n<details class="ptbl rv"><summary>가격표 전체 보기</summary>\n<p class="pt-h">출장비 포함 · 스팀 추가금 없음 · 오염이 심해도 추가금 없음</p>\n<div class="pt-g"><table><caption>매트리스 (건식+습식+스팀)</caption><tbody><tr><th>싱글·슈퍼싱글</th><td>80,000원</td></tr><tr><th>퀸·더블</th><td>90,000원</td></tr><tr><th>킹</th><td>100,000원</td></tr><tr><th>라지킹</th><td>120,000원</td></tr><tr><th>후면 추가</th><td>40,000~70,000원</td></tr></tbody></table><table><caption>패브릭 소파</caption><tbody><tr><th>1인 (~0.8m)</th><td>60,000원</td></tr><tr><th>2인 (~1.5m)</th><td>80,000원</td></tr><tr><th>3인 (~2.0m)</th><td>100,000원</td></tr><tr><th>4인 (~2.5m)</th><td>120,000원</td></tr><tr><th>5인 (~3.0m)</th><td>140,000원</td></tr><tr><th>6인 (~3.5m)</th><td>160,000원</td></tr><tr><th>7인 (~4.0m)</th><td>180,000원</td></tr><tr><th>8인 (~4.5m)</th><td>200,000원</td></tr></tbody></table><table><caption>가죽 소파 (클리닝+보호크림)</caption><tbody><tr><th>1인 (~0.8m)</th><td>70,000원</td></tr><tr><th>2인 (~1.5m)</th><td>90,000원</td></tr><tr><th>3인 (~2.0m)</th><td>110,000원</td></tr><tr><th>4인 (~2.5m)</th><td>130,000원</td></tr><tr><th>5인 (~3.0m)</th><td>150,000원</td></tr><tr><th>6인 (~3.5m)</th><td>170,000원</td></tr><tr><th>7인 (~4.0m)</th><td>190,000원</td></tr><tr><th>8인 (~4.5m)</th><td>210,000원</td></tr></tbody></table><table><caption>카페트 (가장 긴 변)</caption><tbody><tr><th>1m 이내</th><td>70,000원</td></tr><tr><th>2m 이내</th><td>90,000원</td></tr><tr><th>3m 이내</th><td>110,000원</td></tr><tr><th>4m 이내</th><td>130,000원</td></tr><tr><th>5m 이내</th><td>150,000원</td></tr></tbody></table></div>\n<p class="pt-f">작업은 2시간 정도 걸리고(오염에 따라 더 걸릴 수 있음), 건조는 보통 반나절~하루입니다. 매트리스 후면 케어 등 자세한 금액은 <a href="pricing.html">가격 페이지</a>에서 확인하세요.</p>\n</details>\n'
idx=f'''<section class="hero dk photo"><img class="hero-bg" src="img/hero.jpg" alt="클린솔루션 소파 스팀청소 작업 현장"><div class="wrap">
<div class="st">
<p class="eyebrow">PREMIUM HOME CARE · 부산·김해</p>
<h1>매일 닿는 가구,<br><em>관리의 깊이</em>를<br>바꾸다.</h1>
<p class="lead">매트리스·소파·카페트를 방문하여 청소합니다.<br>얼룩과 냄새는 덜어내고 집먼지진드기를 케어합니다.</p>
<ul class="chk"><li>가격표 금액 그대로, 출장비 포함</li><li>스팀·오염 정도로 붙는 추가금 없음</li><li>부산 전역·김해 방문</li></ul>
<div class="row"><a class="btn" href="{BK}" target="_blank" rel="noopener">네이버로 예약하기</a><a class="btn ghost" href="sms:{TELH}">문자로 사진견적</a><a class="btn ghost" href="tel:{TELH}">전화 문의</a></div>
<p class="rate"><b>★5.0</b> 네이버 플레이스 · 리뷰 {REVTOTAL}건 · <b>★5.0</b> 숨고</p>
</div>
<div class="cs" id="cs" role="region" aria-roledescription="카드 스택" aria-label="작업 사례와 공정 비교">
<div class="cs-stage">
<article class="cs-card" data-p="0"><span class="cs-tag">작업 사례</span><h3 data-post="0">{news_card_txt(0)[0]}</h3><p data-date="0">{news_card_txt(0)[1]}</p><a class="more" data-link="0" href="{news_card_txt(0)[2]}" target="_blank" rel="noopener">작업 기록 보기 →</a></article>
<article class="cs-card dark" data-p="1"><span class="cs-tag">BEFORE · AFTER</span><h3>청소 전후, 사진으로 확인하세요</h3><div class="cmp" role="group" aria-label="매트리스 청소 전후 사진 비교"><div class="pane b"><img src="img/mat2_before.jpg" alt="매트리스 청소 전"></div><div class="pane a"><img src="img/mat2_after.jpg" alt="매트리스 청소 후"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="비교 슬라이더"></div><p style="font-size:12.5px">실제 작업 사진 · 매트리스</p></article>
<article class="cs-card" data-p="2"><span class="cs-tag">작업 사례</span><h3 data-post="1">{news_card_txt(1)[0]}</h3><p data-date="1">{news_card_txt(1)[1]}</p><a class="more" data-link="1" href="{news_card_txt(1)[2]}" target="_blank" rel="noopener">작업 기록 보기 →</a></article>
</div>
<div class="cs-ctl"><button type="button" data-cs="prev" aria-label="이전 카드">←</button><button type="button" data-cs="next" aria-label="다음 카드">→</button><div class="cs-dots" aria-hidden="true"><i class="on"></i><i></i><i></i></div></div>
</div>
</div></section>

<div class="wrap"><div class="stats rv">
<div><b>★5.0</b><span>네이버 플레이스 평점</span></div><div><b>{REVTOTAL}</b><span>네이버 플레이스 리뷰</span></div><div><b>★5.0</b><span>숨고 평점</span></div><div><b>0원</b><span>스팀 추가금</span></div></div></div>

{IDXQA}
<section><div class="wrap"><div class="grid g2" style="align-items:center;gap:56px">
<div class="rv"><p class="eyebrow">BRAND STORY</p><h2>매일 닿는 일상의 공간을,<br><em>처음처럼</em></h2></div>
<div class="rv"><p class="lead" style="margin:0 0 16px">침대와 소파, 카페트는 하루 중 가장 오래 몸이 닿는 곳입니다. 클린솔루션은 그 공간을 처음처럼, 더 깨끗하게 되돌리는 일을 합니다.</p><p style="margin:0 0 16px">얼룩과 냄새는 덜어내고, 집먼지진드기를 케어합니다. 건식으로 먼지를 걷어내고 습식 세척과 고온 스팀, 피톤치드 마무리까지, 보이지 않는 곳까지 정리하는 것이 저희의 방식입니다.</p><p style="margin:0;color:var(--muted)">특수장비를 사용하는 전문가가 직접 부산·김해 전 지역으로 찾아갑니다.</p></div>
</div></div></section>

'''+PROC+f'''<section><div class="wrap">
<p class="eyebrow rv">WHY CLEAN SOLUTION</p><h2 class="rv">보이지 않는 속까지, 타협 없이 케어합니다</h2>
<p class="sub rv">풀코스를 정찰제로, 맑은 물이 나올 때까지.</p>
<div class="grid g4">
<div class="card feat rv"><div class="ic">01</div><h3>스팀 풀코스 정찰제</h3><p>고온 스팀을 옵션으로 쪼개지 않습니다. 추가금 없이 진행합니다.</p></div>
<div class="card rv" style="--d:.08s"><div class="ic">02</div><h3>단계별 케어</h3><p>체계적으로 오염물을 제거합니다.</p></div>
<div class="card rv" style="--d:.16s"><div class="ic">03</div><h3>UV-C 살균 기본</h3><p>모든 작업에 UV-C 살균이 기본으로 들어갑니다.</p></div>
<div class="card forest rv" style="--d:.24s"><div class="ic">04</div><h3>피톤치드 마무리</h3><p>피톤치드 연무로 편백나무향으로 채워드립니다.</p></div>
</div></div></section>

<section class="dk"><div class="wrap">
'''+SVC+f'''<p class="rv" style="margin-top:36px"><a class="btn ghost" href="services.html">케어 공정 자세히 보기 →</a></p>
</div></section>

<section><div class="wrap">
<p class="eyebrow rv">REVIEWS</p><h2 class="rv">실제 고객 후기</h2><p class="sub rv">네이버·당근·숨고에 남겨주신 후기입니다. 후기 카드를 클릭하시면 <b class="hlg">실제 후기로 연결</b>됩니다.</p></div>
{MQ}
<div class="wrap"><p class="rv" style="margin-top:28px"><a class="btn ghost" href="reviews.html">후기 모두 보기 →</a></p></div></section>
{IDXQ}
{band()}'''
open('index.html','w').write(page('index.html','부산 매트리스 청소·부산 소파 청소 전문 | 클린솔루션','부산 매트리스 청소·부산 소파 청소 전문 클린솔루션. UV-C 살균·오염진단·건식·습식·고온 스팀·피톤치드까지 풀코스를 추가금 없는 정찰제로, 맑은 물이 나올 때까지 반복 세척합니다. 부산·김해 방문.',idx,extra=ld(_faq_ld(IDX_QS))))

# ---------- services
FAQ=[('예약·가격',[('스팀 케어에 추가금이 있나요?','없습니다. 고온 스팀은 추가금 없는 정찰제로 진행합니다.'),('예약은 어떻게 하나요?','네이버 예약에서 날짜와 시간을 고르시거나 전화로 문의해 주세요.'),('가격은 항상 같은가요?','네. 2026년 가격표 금액 그대로이며, 출장비가 포함된 금액입니다. 오염이 심하다는 이유로 추가금을 받지 않습니다.'),('소파 크기는 어떻게 재나요?','가격 페이지의 측정 가이드를 참고해 주세요. 소파 가로 길이 기준으로 인원수를 정합니다.')]),
('케어·공정',[('케어는 어떤 순서로 진행되나요?','자외선 살균(UV-C) → 오염진단 → 건식 → 습식 → 고온 스팀 → 피톤치드 연무 순서로 진행합니다.'),('가죽 소파도 가능한가요?','가능합니다. 클리닝 후 보호크림까지 한 번에 진행합니다.'),('케어 후 건조는 얼마나 걸리나요?','소재·실내 습도·계절에 따라 차이가 있지만 일반적으로 반나절~하루 정도 걸립니다. 환기와 선풍기·제습기를 함께 쓰시면 빨라집니다.'),('얼마나 자주 맡기면 좋나요?','6개월에 한 번을 권장합니다. 아이나 반려동물이 있는 집은 3~4개월에 한 번을 권장합니다.'),('진드기·빈대·좀벌레도 케어되나요?','네, 집먼지진드기와 빈대·좀벌레가 걱정되는 가구도 케어해 드립니다. 다만 저희는 방역 업체가 아니어서, 벌레를 없애는 일은 구청에 신고한 소독업체에 맡겨 주세요.'),('소파·매트리스에서 좀벌레가 나왔어요.','좀벌레는 어둡고 습한 곳을 좋아하고 먼지·각질·머리카락 같은 유기물을 먹습니다. 먹이가 될 유기물을 치우고 숨기 좋은 틈까지 청소합니다.'),('매트리스·소파에 혈흔(핏자국)이 생겼어요.','키친타올이나 휴지, 마른 수건으로 덮어 혈액을 흡수시킨 뒤 사진을 보내 주시면 상태를 보고 안내해 드립니다. 혈액은 단백질이 변성되면 완벽히 지워지지 않을 수 있습니다.'),('옷 때문에 소파에 이염이 생겼어요.','이염 얼룩은 시간이 오래 지나면 복원이 힘들고, 원단에 따라 자국이 남을 수 있습니다. 문지르지 마시고 사진을 보내 주시면 상태를 보고 안내해 드립니다.'),('아이·반려동물 소변 얼룩과 냄새도 지워지나요?','소변 얼룩은 빨리 청소할수록 얼룩과 냄새가 덜 남습니다. 마르면 냄새 성분이 섬유 안쪽에 남는 경우가 많아, 겉만 닦지 마시고 연락 주세요.')]),
('지역·방문',[('어느 지역까지 방문하나요?','부산 강서구 명지동을 기반으로 부산·김해 지역을 방문합니다.'),('작업 시간은 얼마나 걸리나요?','2시간 정도 걸립니다. 오염 정도에 따라 더 길어질 수 있습니다.'),('방문 전에 준비할 것이 있나요?','방문 전 보내 드리는 안내 문자에 따라 차량 등록을 해 주시고, 매트리스·소파 위의 커버와 쿠션 등은 미리 정리해 주세요.'),('전화로도 문의할 수 있나요?','가능합니다. 측정이 어렵거나 구성이 특이하면 전화로 문의해 주세요. 상황에 맞춰 안내해 드립니다.')])]
FAQHTML='<div class="tabs" role="tablist" data-tabs>'+''.join(f'<button role="tab">{c}</button>' for c,_ in FAQ)+'</div>'+''.join(f'<div class="panel faq{" on" if n==0 else ""}">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in qs)+'</div>' for n,(_,qs) in enumerate(FAQ))
FAQLD={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for _,qs in FAQ for q,a in qs]}
steps=[('자외선 살균 (UV-C)','자외선으로 표면 살균. 모든 작업에 기본으로 들어갑니다.','BASIC'),('오염진단','작업 전 오염 상태와 소재를 꼼꼼히 확인합니다.','CHECK'),('건식 케어','진동 흡입으로 섬유 속 먼지와 오염물을 먼저 걷어냅니다.','DRY'),('습식 케어','깊이 밴 얼룩과 냄새를 맑은 물이 나올 때까지 반복 세정하고 오염수를 흡입합니다.','UNTIL CLEAR'),('고온 스팀','고온의 수증기로 찌든 때를 불려 걷어냅니다. 추가금 없음. (가죽 제외)','NO EXTRA FEE'),('피톤치드 연무','마무리 향까지 기본으로 제공합니다.','BASIC')]
tl=''.join(f'<li class="rv" style="--d:{i*.05}s"><div><b>{a}</b><span>{b}</span><br><span class="tag">{c}</span></div></li>' for i,(a,b,c) in enumerate(steps))
sv=f'''<section class="ph photo"><img class="hero-bg" src="img/steam_sofa.jpg" alt="패브릭 소파 고온 스팀 케어"><div class="wrap st"><p class="eyebrow">SERVICE PROCESS</p><h1>눈에 보이는 곳부터,<br><em>속까지</em> 6단계</h1><p class="lead">UV-C 살균 → 오염진단 → 건식 → 습식 → 고온 스팀 → 피톤치드 연무.<br><b class="hlem">스팀 추가금 없는</b> 정찰제로 진행하는 부산 매트리스 청소·부산 소파 청소 공정입니다.</p></div></section>
<section><div class="wrap"><div class="grid g2" style="align-items:center;gap:56px"><div class="rv"><p class="eyebrow">BRAND PHILOSOPHY</p><h2>처음처럼,<br>더 깨끗하게.</h2></div><div class="rv"><p class="lead" style="margin:0 0 16px">클린솔루션의 케어는 '매일 닿는 일상의 공간'에서 출발합니다.</p><p style="margin:0">부산 매트리스 청소, 부산 소파 청소(패브릭·가죽), 카페트를 대상으로, 얼룩·냄새 제거와 집먼지진드기 케어를 한 번의 방문에 끝냅니다. 공정을 쪼개 옵션으로 팔지 않고, 필요한 단계를 처음부터 기본으로 담았습니다.</p></div></div></div></section>
<section><div class="wrap"><p class="eyebrow rv">PROCESS</p><h2 class="rv">케어 공정</h2><p class="sub rv">'스팀케어'는 고온의 수증기로 찌든 때를 불려 걷어냅니다. 상태에 따라 선택 가능한 구성은 가격표를 확인해 주세요.</p><ol class="tl">{tl}</ol></div></section>
<section class="dk"><div class="wrap"><p class="eyebrow rv">REAL WORK</p><h2 class="rv">실제 작업 사진으로 보는 공정</h2><p class="sub rv">건식·습식·스팀, 세 가지 핵심 공정입니다. 모두 실제 작업 현장 사진이에요.</p>
<div class="grid g3">
<article class="card pc rv"><img class="cimg" src="img/dry_vac.jpg" alt="건식 청소 실제 작업" loading="lazy"><div class="ic">건식</div><h3>분당 40,000번 진동</h3><p>먼지를 먼저 털어내 회수합니다. 집진필터·물필터에 걸러진 먼지가 실제로 확인됩니다.</p><div class="mini"><img src="img/dry_filter.jpg" alt="집진필터 회수물" loading="lazy"><img src="img/dry_water.jpg" alt="물필터 회수물" loading="lazy"></div></article>
<article class="card pc rv" style="--d:.08s"><img class="cimg" src="img/wet_floor.jpg" alt="습식 청소 실제 작업" loading="lazy"><div class="ic">습식</div><h3>오염수 흡입</h3><p>물을 분사해 세정하고 오염수를 바로 흡입합니다. 맑은 물이 나올 때까지 반복합니다.</p><div class="mini one"><img src="img/wet_tool.jpg" alt="습식 청소 도구와 오염수" loading="lazy"></div></article>
<article class="card pc rv" style="--d:.16s"><img class="cimg" src="img/steam_mattress.jpg" alt="스팀 청소 실제 작업" loading="lazy"><div class="ic">스팀</div><h3>고온 스팀 케어</h3><p>고온 스팀으로 열을 더합니다. 가죽 소파는 스팀 대신 전용 관리로 진행해요.</p><div class="mini one"><img src="img/steam_sofa.jpg" alt="패브릭 소파 스팀 작업" loading="lazy"></div></article>
</div>
<h3 class="rv" style="margin:56px 0 8px;color:#fff;font-size:26px">무료 마무리 서비스</h3>
<div class="grid g2"><article class="card pc rv"><img class="cimg" src="img/uvc.jpg" alt="UVC 살균 관리" loading="lazy"><h3>UVC 살균 관리</h3><p>빛이 닿는 표면의 위생 관리를 보조합니다. 모든 작업에 기본으로 포함됩니다.</p></article>
<article class="card pc rv" style="--d:.08s"><img class="cimg" src="img/phyto.jpg" alt="피톤치드 연무" loading="lazy"><h3>피톤치드 연무</h3><p>청소 후 마무리로 피톤치드를 연무합니다. 기본으로 포함됩니다.</p></article></div>
</div></section>
<section><div class="wrap"><p class="eyebrow rv">BEFORE · AFTER</p><h2 class="rv">청소 전후 실제 사례</h2><p class="sub rv">같은 자리에서 찍은 실제 작업 전후 사진입니다. 가운데 손잡이를 밀어 직접 비교해 보세요.</p>
<h3 class="rv bh">매트리스</h3><div class="cmpg rv"><div class="cmp auto" role="group" aria-label="매트리스 청소 전후 사진 비교"><div class="pane b"><img src="img/mat1_before.jpg" alt="매트리스 청소 전" loading="lazy"></div><div class="pane a"><img src="img/mat1_after.jpg" alt="매트리스 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="매트리스 비교 슬라이더"></div><div class="cmp auto" role="group" aria-label="매트리스 청소 전후 사진 비교"><div class="pane b"><img src="img/mat2_before.jpg" alt="매트리스 청소 전" loading="lazy"></div><div class="pane a"><img src="img/mat2_after.jpg" alt="매트리스 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="매트리스 비교 슬라이더"></div></div>
<h3 class="rv bh">패브릭 소파</h3><div class="cmpg rv"><div class="cmp auto" role="group" aria-label="패브릭 소파 청소 전후 사진 비교"><div class="pane b"><img src="img/sofa_fab1_before.jpg" alt="패브릭 소파 청소 전" loading="lazy"></div><div class="pane a"><img src="img/sofa_fab1_after.jpg" alt="패브릭 소파 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="패브릭 소파 비교 슬라이더"></div><div class="cmp auto" role="group" aria-label="패브릭 소파 와인 얼룩 청소 전후 사진 비교"><div class="pane b"><img src="img/sofa_wine1_before.jpg" alt="패브릭 소파 와인 얼룩 청소 전" loading="lazy"></div><div class="pane a"><img src="img/sofa_wine1_after.jpg" alt="패브릭 소파 와인 얼룩 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="패브릭 소파 와인 얼룩 비교 슬라이더"></div></div>
<h3 class="rv bh">카페트</h3><div class="cmpg rv"><div class="cmp auto" role="group" aria-label="카페트 청소 전후 사진 비교"><div class="pane b"><img src="img/carpet_b1_before.jpg" alt="카페트 청소 전" loading="lazy"></div><div class="pane a"><img src="img/carpet_b1_after.jpg" alt="카페트 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="카페트 비교 슬라이더"></div></div>
<h3 class="rv bh">가죽 소파</h3><div class="ba one rv"><figure><img src="img/leather_ba.jpg" alt="가죽 소파 전후" loading="lazy"><figcaption>가죽 소파 전/후</figcaption></figure></div>
</div></section>
<section class="alt"><div class="wrap"><p class="eyebrow rv">CERTIFICATES</p><h2 class="rv">제공된 인증서와 제품 추천 자료</h2><p class="sub rv">사용 장비·제품 관련 인증 자료입니다. 인증 내용은 장비·제품에 대한 것이며 작업 결과를 보증하는 것은 아닙니다.</p>
<div class="certs"><figure class="rv"><img src="img/cert_zpmed.png" alt="ZPmed Cleanmax S-PLUS 독일 예방의학센터 인증서" loading="lazy"><figcaption>ZPmed · Cleanmax S-PLUS<br>독일 예방의학센터</figcaption></figure><figure class="rv"><img src="img/cert_ecarf.png" alt="ECARF Roboclean SPLUS 114K 알러지 친화 품질 인증서" loading="lazy"><figcaption>ECARF · Roboclean SPLUS 114K<br>유럽 알러지연구재단</figcaption></figure><figure class="rv"><img src="img/cert_atopy.png" alt="대한아토피협회 추천제품 마크" loading="lazy"><figcaption>대한아토피협회<br>추천제품 마크</figcaption></figure></div>
</div></section>
<section><div class="wrap"><p class="eyebrow rv">FAQ</p><h2 class="rv">자주 묻는 질문</h2><p class="sub rv">궁금한 주제를 골라 확인하세요.</p><div class="rv">{FAQHTML}</div></div></section>
{band()}'''
open('services.html','w').write(page('services.html','케어 공정 | 부산 매트리스 청소·소파 청소 클린솔루션','부산 매트리스 청소·부산 소파 청소 UV-C 살균·오염진단·건식·습식·고온 스팀·피톤치드 연무 6단계 케어 공정. 스팀 추가금 없는 정찰제.',sv,extra=ld(FAQLD)))

# ---------- pricing (tables from old index)
def _pcmp(n,f):
    return f'<div class="cmp auto pcmp" role="group" aria-label="{n} 청소 전후 사진 비교"><div class="pane b"><img src="img/{f}_before.jpg" alt="{n} 청소 전" loading="lazy"></div><div class="pane a"><img src="img/{f}_after.jpg" alt="{n} 청소 후" loading="lazy"></div><span class="lab l">청소 전</span><span class="lab r">청소 후</span><div class="hdl"></div><input type="range" min="0" max="100" value="50" aria-label="{n} 비교 슬라이더"></div>'
IMG={'매트리스':_pcmp('매트리스','mat2'),'패브릭 소파':_pcmp('패브릭 소파','sofa_wine1'),'가죽 소파':'<img class="pimg" src="img/leather_ba.jpg" alt="가죽 소파 청소 전후(한 면 왼쪽 전·오른쪽 후)" loading="lazy">','카페트 · 의자':_pcmp('카페트','carpet_b1')}
GUIDE_UNUSED=None
src=open('tools/old_index_src.html').read()
pts=re.findall(r'<div class="pt"><h3>(.*?)</h3><p class="cols">(.*?)</p>\s*<table><tbody>(.*?)</tbody></table>',src,re.S)
def tbl(rows,cols):
    rows=rows.replace('class="sub"','class="sb"')
    head=''
    if '/' in cols: a,b=[x.strip() for x in cols.split('/')];head=f'<thead><tr><th></th><th>{a}</th><th>{b}</th></tr></thead>'
    return f'<table>{head}<tbody>{rows}</tbody></table>'
names=['매트리스','패브릭 소파','가죽 소파','카페트 · 의자']
btn=''.join(f'<button role="tab">{n}</button>' for n in names)
panels=''.join(f'<div class="panel{" on" if i==0 else ""}"><div class="pbox">{IMG[names[i]]}<p class="meta">{c}</p>{tbl(r,c)}</div></div>' for i,(h,c,r) in enumerate(pts))
PR_QS=[('부산 매트리스 청소 가격은 얼마인가요?','건식+습식+스팀 기준 싱글·슈퍼싱글 80,000원, 퀸·더블 90,000원, 킹 100,000원, 라지킹 120,000원입니다. 후면 케어는 추가 선택(40,000~70,000원)입니다.'),
('부산 소파 청소 가격은 얼마인가요?','패브릭 소파 1인 60,000원, 2인 80,000원, 3인 100,000원, 4인 120,000원, 5인 140,000원, 6인 160,000원, 7인 180,000원, 8인 200,000원입니다. 가죽 소파는 보호크림 포함 70,000~210,000원입니다.'),
('카페트 청소 가격은 어떻게 정해지나요?','가장 긴 변 기준으로 1m 이내 70,000원, 2m 90,000원, 3m 110,000원, 4m 130,000원, 5m 150,000원이고 1인 의자는 25,000원입니다.'),
('스팀 추가금이 있나요?','없습니다. 고온 스팀은 추가금 0원 정찰제입니다.'),
('오염이 심하면 추가금이 있나요?','없습니다. 오염 정도에 따른 추가금은 받지 않습니다.'),
('출장비가 따로 있나요?','없습니다. 표의 금액은 출장비가 포함된 금액입니다.')]
PRQA=_qa_html(PR_QS,'부산 매트리스 청소·부산 소파 청소 가격, 한눈에 정리','PRICE ANSWER',short=True)
pr=f'''<section class="ph photo"><img class="hero-bg" src="img/steam_mattress.jpg" alt="매트리스 고온 스팀 케어"><div class="wrap st"><p class="eyebrow">PRICING</p><h1>투명한 <em>정찰제</em> 가격표</h1><p class="lead">부산 매트리스 청소·부산 소파 청소 2026년 기준 가격표입니다. 모든 작업에 UV-C 살균, 피톤치드 기본 제공.</p></div></section>
<section><div class="wrap"><p class="pnote rv">표의 금액은 <b>출장비 포함</b> 금액이며, <b>오염 정도에 따른 추가금은 없습니다.</b></p><div class="rv"><div class="tabs" role="tablist" data-tabs>{btn}</div>{panels}</div>
<div class="guide3">
<div class="card rv"><div class="ic" aria-hidden="true">📏</div><h3>소파 길이 재는 법</h3><p>팔걸이 <b>바깥쪽 끝에서 끝</b>까지 가장 넓은 가로 길이를 줄자로 재주세요.</p>
<ul class="gl"><li><b>카우치·코너형</b>: 본체 가로 + 튀어나온 부분(카우치) 길이를 합산한 길이로 안내드려요.</li><li>1인 ~0.8m · 2인 ~1.5m · 3인 ~2.0m · 4인 ~2.5m · 5인 ~3.0m · 6인 ~3.5m · 7인 ~4.0m · 8인 ~4.5m</li></ul></div>
<div class="card rv" style="--d:.08s"><div class="ic" aria-hidden="true">💧</div><h3>예상 건조 시간</h3><p>습식·고온 스팀 케어 후 잔여 수분을 최대한 회수해 드린 뒤 <b>자연 건조</b>합니다.</p>
<ul class="gl"><li>일반적으로 <b>반나절~하루</b> 정도 걸려요. (소재·실내 습도·계절에 따라 차이가 있습니다)</li><li>창문 환기, 선풍기·제습기를 함께 쓰시면 건조가 빨라져요.</li></ul></div>
<div class="card rv" style="--d:.16s"><div class="ic" aria-hidden="true">🧶</div><h3>카페트 길이 기준</h3><p>가격표의 <b>1m ~ 5m 이내</b>는 카페트의 <b>가장 긴 변</b> 기준으로 산정해요.</p>
<ul class="gl"><li>예) 가장 긴 변이 1.8m → <b>2m 이내</b> 요금</li><li>예) 가장 긴 변이 4.2m → <b>5m 이내</b> 요금</li><li>5m를 넘거나 모양이 특이하면 전화로 문의해 주세요.</li></ul></div>
</div>
<div class="guide" style="margin-top:22px"><div class="card feat rv"><h3>애매하면 연락 주세요</h3><p>측정이 어렵거나 구성이 특이하다면 연락 주세요. 사진을 문자로 보내주시면 크기와 오염 상태를 보고 견적을 안내해 드립니다.</p><div class="row" style="margin-top:18px"><a class="btn light" href="tel:{TELH}">전화 문의</a><a class="btn line" href="sms:{TELH}">문자로 사진견적</a></div></div></div></div></section>
{PRQA}
{band()}'''
def _offers():
    out=[]
    for h,c,r in pts:
        modes=[x.strip() for x in c.split('/')];last=''
        for cls,th,tds in re.findall(r'<tr( class="sub")?><th>(.*?)</th>(.*?)</tr>',r):
            nm=f'{last} {th}' if cls else th
            if not cls: last=th
            for i,v in enumerate(re.findall(r'<td>([\d,]+)원</td>',tds)):
                out.append({"@type":"Offer","name":f"{nm if '의자' in nm else h+' '+nm} ({modes[min(i,len(modes)-1)]})","price":v.replace(',',''),"priceCurrency":"KRW"})
    return out
OFFERLD={"@context":"https://schema.org","@type":"Service","name":"매트리스·소파·카페트 방문 스팀청소","serviceType":"가구 스팀 청소","provider":{"@type":"LocalBusiness","@id":"https://clean-solution.co.kr/#business","name":LB["name"],"url":LB["url"],"telephone":LB["telephone"]},"areaServed":LB["areaServed"],"offers":{"@type":"AggregateOffer","priceCurrency":"KRW","lowPrice":str(min(int(o["price"]) for o in _offers())),"highPrice":str(max(int(o["price"]) for o in _offers())),"offerCount":len(_offers()),"offers":_offers()}}
open('pricing.html','w').write(page('pricing.html','가격 안내 | 부산 매트리스 청소·소파 청소 클린솔루션','부산 매트리스 청소·부산 소파 청소·카페트 스팀청소 가격표. 스팀 추가금 없는 정찰제.',pr,extra=ld(OFFERLD)+ld(_faq_ld(PR_QS))))

# ---------- reviews
CHL=''.join((f'<a class="chan" href="{_h.escape(c["url"])}" target="_blank" rel="noopener">' if c.get('url') else '<a class="chan" style="opacity:.6">')+f'<span><b>{_h.escape(c["name"])}</b><small>{_h.escape(c.get("summary") or "후기 준비 중")}</small></span><span>{"→" if c.get("url") else ""}</span></a>' for c in REV['channels'])
def _rev_ld():
    out=[]
    for c in REV['channels']:
        for x in c.get('excerpts',[]):
            m=re.match(r'^“?(.*?)”?\s—\s(.+?)\s·\s(\d{4}-\d\d-\d\d)\s·\s★([\d.]+)',x)
            if m: out.append({"@type":"Review","reviewBody":m.group(1),"author":{"@type":"Person","name":m.group(2)},"datePublished":m.group(3),"reviewRating":{"@type":"Rating","ratingValue":m.group(4),"bestRating":"5"},"itemReviewed":{"@type":"LocalBusiness","name":LB["name"]}})
    return out
RVLD={"@context":"https://schema.org","@type":"LocalBusiness","name":LB["name"],"url":LB["url"],"image":LB["image"],"telephone":LB["telephone"],"address":LB["address"],"priceRange":LB["priceRange"],"areaServed":LB["areaServed"]}
rv=f'''<section class="ph photo"><img class="hero-bg" src="img/phyto.jpg" alt="피톤치드 연무 마무리"><div class="wrap st"><p class="eyebrow">REVIEWS</p><h1>고객이 남긴 <em>진짜 후기</em></h1><p class="lead">부산 매트리스 청소·부산 소파 청소 후기를 네이버·당근·숨고에서 한곳에 모았습니다.</p></div></section>
<section style="background:#fff;padding-bottom:64px"><div class="wrap"><p class="eyebrow rv">{len(reviews_all())} REVIEWS</p><h2 class="rv">한눈에 보는 후기</h2><p class="sub rv">네이버 플레이스 {_rvc('naver')}건, 네이버 블로그 {_rvc('blog')}건, 당근 {_rvc('daangn')}건, 숨고 {_rvc('soomgo')}건, 모두 <b>{len(reviews_all())}건</b>을 모았습니다. 후기 카드를 클릭하시면 <b class="hlg">실제 후기로 연결</b>됩니다.</p></div>{MQ}</section>
<section><div class="wrap"><div class="filters rv"><button class="on" data-f="all">전체 {len(reviews_all())}</button><button data-f="naver">네이버 {_rvc('naver')}</button><button data-f="blog">블로그 {_rvc('blog')}</button><button data-f="daangn">당근 {_rvc('daangn')}</button><button data-f="soomgo">숨고 {_rvc('soomgo')}</button></div>
<div class="grid g3" id="rlist">{''.join(rcard(x," rv in post",f' data-k="{x[0]}"') for x in reviews_all())}</div><nav class="pager" id="rpager" aria-label="후기 페이지"></nav>
<h2 style="margin-top:96px" class="rv">채널별 후기 바로가기</h2><div class="grid g3" id="chlinks" style="margin-top:24px">{CHL}</div></div></section>
{band()}'''
open('reviews.html','w').write(page('reviews.html','고객 후기 | 부산 매트리스 청소·소파 청소 클린솔루션','부산 매트리스 청소·부산 소파 청소 네이버 플레이스·당근·숨고 고객 후기 모음. 클린솔루션 실제 방문 후기.',rv))  # 2026-12-19 #35793: JSON-LD 2→1(page() 공통 LB 블록만, RVLD 중복 제거)

# ---------- news
NLIST=''.join(f'<a class="post" data-k="{_h.escape(p["kind"])}" href="{_h.escape(p["url"])}" target="_blank" rel="noopener"><span><b>{_h.escape(p["title"])}</b><small>{_h.escape(p["date"])}</small></span><span class="k">{_h.escape(p["kind"])}</span></a>' for p in ALLP)
import os as _os
NEWS_MODE=_os.environ.get('NEWS_MODE','merged')  # merged: 최신 글 목록 하나에 페이지 / both: 아래 '작업사례 전체' 칸도 유지
from collections import Counter as _C
_kc=_C(p['kind'] for p in ALLP)
KCHIPS='<div class="kchips" id="kchips" role="group" aria-label="품목별 보기" hidden><button type="button" class="on" data-k="" aria-pressed="true">전체</button>'+''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{k}</button>' for k in ('매트리스','패브릭소파','가죽소파','카페트') if _kc[k])+'</div>'
CLIST=''.join(f'<a class="post" data-k="{_h.escape(p["kind"])}" href="{_h.escape(p["url"])}" target="_blank" rel="noopener"><span><b>{_h.escape(p["title"])}</b><small>{_h.escape(p["date"])}</small></span><span class="k">{_h.escape(p["kind"])}</span></a>' for p in ALLP)
CASES=(f'''<div id="cases" style="margin-top:96px"><p class="eyebrow">ALL CASES</p><h2 style="font-size:30px">블로그 작업사례 <span id="ckind">전체</span> <small id="ccount" style="font-size:16px;color:var(--muted)">{len(ALLP)}편</small></h2><p class="sub">매트리스·소파·카페트 실제 작업 후기를 모두 모았어요. 제목을 누르면 블로그 글로 이동합니다.</p><div class="plist" id="clist" style="margin-top:24px">{CLIST}</div><nav class="pager" id="cpager" aria-label="작업사례 페이지"></nav></div>''' if NEWS_MODE=='both' else '')
# ---------- cases (대표 작업 사례 — data/cases.json, 블로그 원문 사실만 요약)
CS=json.load(open('data/cases.json',encoding='utf-8'))
def _chips(a):
    # 형원님 2026-12-12: '부산 ' 접두 생략, 괄호 지명은 별도 칩
    a=re.sub(r'^부산 ','',a); m=re.match(r'^(.*?)\s*\((.*)\)$',a)
    return [m.group(1),m.group(2)] if m else [a]
def _case(c):
    e=_h.escape
    steps=''.join(f'<li>{e(x)}</li>' for x in c['work'])
    return f"""<article class="card case rv" id="{e(c['id'])}"><p class="chips"><span class="chip k">{e(c['kind'])}</span>{''.join(f'<span class="chip">{e(x)}</span>' for x in _chips(c['area']))}</p><h2 style="font-size:24px;margin:0 0 14px">{e(c['title'])}</h2>
<h3 style="font-size:16px;margin:18px 0 6px">현장 상황</h3><p>{e(c['situation'])}</p>
<h3 style="font-size:16px;margin:18px 0 6px">작업 내용</h3><ul class="gl">{steps}</ul>
<h3 style="font-size:16px;margin:18px 0 6px">결과</h3><p>{e(c['result'])}</p>
<div style="margin-top:18px;padding:16px 18px;border-radius:12px;background:#f0fdf4"><h3 style="font-size:16px;margin:0 0 6px">Q. {e(c['q'])}</h3><p>{e(c['a'])}</p></div>
<a class="more" href="{e(c['url'])}" target="_blank" rel="noopener">사진과 함께 블로그 원문 보기 →</a></article>"""
CSLD={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":c['q'],"acceptedAnswer":{"@type":"Answer","text":c['a']}} for c in CS]}
nw=f'''<section class="ph photo"><img class="hero-bg" src="img/uvc.jpg" alt="UV-C 자외선 살균"><div class="wrap st"><p class="eyebrow">NEWS</p><h1>작업 <em>내역</em></h1><p class="lead">블로그의 최신 작업 후기와 인스타그램 릴스, 모든 채널을 한곳에서.</p></div></section>
<section id="best"><div class="wrap"><p class="eyebrow rv">BEST CASES</p><h2 class="rv">대표 작업 사례 {len(CS)}선</h2><p class="sub rv">실제로 케어한 현장을 오염 종류별로 정리했습니다.</p>
<div class="grid g2" style="gap:28px;align-items:start;margin-top:28px">{''.join(_case(c) for c in CS)}</div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid g2" style="grid-template-columns:1.5fr 1fr;gap:40px;align-items:start">
<div id="blog"><p class="eyebrow rv">BLOG</p><div class="nhead"><div class="tl2"><h2 class="rv" style="font-size:30px">블로그 최신 글</h2><a class="blk" href="{BLOGU}" target="_blank" rel="noopener">{NB_SVG}<span>블로그 바로가기 →</span></a></div>{KCHIPS}</div><p class="rvnote">카드를 누르시면 내용을 확인하실 수 있습니다.</p><div class="plist" id="nlist" style="margin-top:18px">{NLIST}</div><nav class="pager" id="npager" aria-label="블로그 글 페이지"></nav></div>
<div class="rv"><p class="eyebrow">INSTAGRAM</p><div class="reel"><h3>@119sofa</h3><p>인스타그램에서 최신 작업 릴스를 확인하세요.</p><a class="btn light" style="justify-self:start" href="https://www.instagram.com/119sofa/" target="_blank" rel="noopener">릴스 바로 보기 →</a></div></div></div>
{CASES}
<h2 class="rv" style="margin-top:96px">전 채널 바로가기</h2><div class="grid g3" style="margin-top:24px">
<a class="chan rv" href="https://blog.naver.com/home_care_solution" target="_blank" rel="noopener"><span><b>네이버 블로그</b><small>작업 사례와 후기</small></span>→</a>
<a class="chan rv" href="https://m.place.naver.com/place/2029701200/home" target="_blank" rel="noopener"><span><b>네이버 플레이스</b><small>리뷰·영업 정보</small></span>→</a>
<a class="chan rv" href="{BK}" target="_blank" rel="noopener"><span><b>네이버 예약</b><small>원하는 날짜와 시간 선택</small></span>→</a>
<a class="chan rv" href="https://www.instagram.com/119sofa/" target="_blank" rel="noopener"><span><b>인스타그램</b><small>@119sofa 작업 릴스</small></span>→</a>
<a class="chan rv" href="tel:01080486321"><span><b>전화 연결</b><small>바로 상담하기</small></span>→</a></div></div></section>
{band()}'''
nw=nw.replace('<div class="grid g2" style="grid-template-columns:1.5fr 1fr;','<div class="grid g2 nwg" style="grid-template-columns:1.5fr 1fr;')
open('news.html','w').write(page('news.html','작업 내역 | 부산 매트리스·소파 스팀청소 클린솔루션',f'클린솔루션 대표 작업 사례 {len(CS)}선과 블로그 최신 작업글, 인스타그램 릴스, 전 채널 바로가기.',nw,extra=ld(CSLD)))

open('cases.html','w',encoding='utf-8').write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>대표 작업 사례 | 클린솔루션</title><meta name="robots" content="noindex"><link rel="canonical" href="https://clean-solution.co.kr/news.html"><meta http-equiv="refresh" content="0;url=news.html#best"></head><body><p><a href="news.html#best">대표 작업 사례는 작업 내역 페이지로 옮겼습니다.</a></p></body></html>')

# ---------- privacy (개인정보처리방침, 형원님 지시 #27958·#27974)
pvp='''<section class="ph"><div class="wrap st"><p class="eyebrow">PRIVACY</p><h1>개인정보 <em>처리방침</em></h1><p class="lead">클린솔루션은 상담과 방문 케어에 필요한 최소한의 개인정보만 받고, 그 목적 안에서만 사용합니다.</p><p class="lead" style="font-size:15px">시행일 2026년 12월 13일</p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="policy">
<div class="pi"><h2>1. 수집하는 개인정보 항목과 방법</h2>
<p>홈페이지에는 회원가입이나 상담 신청 폼이 없습니다. 홈페이지를 둘러보는 것만으로는 이름·연락처 같은 개인정보를 수집하지 않습니다.</p>
<p>상담과 예약을 위해 아래 방법으로 문의하실 때 해당 정보를 받습니다.</p>
<ul><li><b>네이버 예약</b>: 예약자 이름, 연락처, 방문 주소, 예약 상품·일시, 요청사항 (네이버 예약 화면에서 입력)</li><li><b>전화·문자 상담</b>: 이름, 연락처, 방문 주소, 상담 내용, 견적을 위해 보내주신 사진</li></ul></div>
<div class="pi"><h2>2. 개인정보를 이용하는 목적</h2>
<ul><li>상담 응대와 예약 확인</li><li>방문 케어 진행과 방문 전 안내</li><li>작업 후 확인과 사후 문의 응대</li><li>견적 안내 — 문자로 보내주신 사진은 품목·크기·오염 상태를 확인하는 데만 사용합니다.</li></ul></div>
<div class="pi"><h2>3. 보관 기간과 파기</h2>
<p>수집한 개인정보는 이용 목적을 달성하면 지체 없이 파기합니다. 다만 관계 법령에 따라 보관해야 하는 기록은 해당 기간 동안 보관합니다.</p>
<ul><li>계약 또는 청약철회 등에 관한 기록: 5년</li><li>대금 결제 및 재화·서비스 공급에 관한 기록: 5년</li><li>소비자 불만 또는 분쟁처리에 관한 기록: 3년</li></ul>
<p>문자로 보내주신 사진은 견적 상담이 끝나면 보관하지 않는 것을 원칙으로 합니다.</p></div>
<div class="pi"><h2>4. 제3자 제공</h2>
<p>개인정보를 제3자에게 제공하지 않습니다. 다만 네이버 예약을 통해 예약하시는 경우, 예약 과정에서 입력한 정보는 네이버의 개인정보처리방침에 따라 처리됩니다.</p></div>
<div class="pi"><h2>5. 처리 위탁</h2>
<p>개인정보 처리를 다른 업체에 위탁하지 않습니다. 홈페이지는 정적 페이지로 GitHub Pages에서 호스팅되며, 홈페이지 자체에서는 개인정보를 저장하지 않습니다.</p></div>
<div class="pi"><h2>6. 이용자의 권리</h2>
<p>언제든지 자신의 개인정보 열람·정정·삭제를 요청하실 수 있습니다. 아래 연락처로 알려주시면 확인 후 처리해 드립니다.</p></div>
<div class="pi"><h2>7. 쿠키</h2>
<p>홈페이지는 자체적으로 쿠키를 사용해 개인정보를 수집하지 않습니다.</p></div>
<div class="pi"><h2>8. 개인정보 보호책임자</h2>
<ul><li>성명: 송형원 (대표)</li><li>연락처: <a href="tel:01080486321">010-8048-6321</a></li><li>사업장: 부산 강서구 명지국제7로 133</li></ul>
<p>개인정보와 관련한 문의는 위 연락처로 주시면 성실히 답변드립니다.</p></div>
<div class="pi"><h2>9. 방침의 변경</h2>
<p>이 방침이 바뀌면 홈페이지에 변경 내용과 시행일을 안내합니다.</p></div>
<p class="note" style="margin-top:32px">공고일 2026년 12월 13일 · 시행일 2026년 12월 13일</p>
</div></div></section>
'''+band()
open('privacy.html','w').write(page('privacy.html','개인정보처리방침 | 클린솔루션',
    '클린솔루션 개인정보처리방침. 홈페이지 자체 회원가입·폼 수집 없음, 네이버 예약·전화·문자 상담 시 상담과 방문 목적으로만 최소한의 정보를 이용합니다.',pvp))

# 이미지 경량화(형원님 결정 #27826, 2026-12-12): 인라인 data URI 폐기 → img/w/*.webp 외부 파일로 분리(HTML 경량화).
# 아이패드 사파리 차단기에서 사진이 막히는 리스크는 형원님이 감수. 원본 img/ 는 그대로(og:image·폴백).
import io, os, re as _re
from PIL import Image as _Im
os.makedirs('img/w', exist_ok=True)
_cache = {}
def _webp(path, hero=False):
    base, sep, qs = path.partition('?')  # ?v=... 캐시 버스팅 쿼리는 파일 경로에서 떼고 그대로 붙여 돌려준다
    if (base, hero) not in _cache:
        out = 'img/w/' + os.path.splitext(os.path.basename(base))[0] + ('-h' if hero else '') + '.webp'
        im = _Im.open(base)
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        im.thumbnail((1200, 1200) if hero else (800, 800))
        im.save(out, 'WEBP', quality=62)
        _cache[(base, hero)] = out
    return _cache[(base, hero)] + (sep + qs if sep else '')
def _imgattr(m):
    # 듀엣 P5-2: CLS 방지 width/height, 히어로 fetchpriority, 나머지 decoding=async
    t = m.group(0); s = _re.search(r'\ssrc="(img/w/[^"]+)"', t)
    if not s or ' width=' in t: return t
    with _Im.open(s.group(1).split('?', 1)[0]) as im: w, h = im.size
    return t[:4] + f' width="{w}" height="{h}"' + (' fetchpriority="high"' if 'hero-bg' in t else ' decoding="async"') + t[4:]
for _f in ('index.html', 'services.html', 'pricing.html', 'reviews.html', 'news.html', 'privacy.html'):
    _h = open(_f, encoding='utf-8').read()
    _h = _re.sub(r'(<img\b[^>]*?\ssrc=")(img/[^"]+)(")', lambda m: m.group(1) + _webp(m.group(2), 'hero-bg' in m.group(1)) + m.group(3), _h)
    _h = _re.sub(r'<img\b[^>]*>', _imgattr, _h)
    open(_f, 'w', encoding='utf-8').write(_h)
