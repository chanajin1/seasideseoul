"""posts/*.json 을 읽어 news/ 페이지, 첫 화면 소식, sitemap.xml 을 만든다. 저장소 맨 위에서 실행: python3 tools/build_news.py"""
import json,os,re,shutil,glob,html,sys
B='https://chanajin1.github.io/seasideseoul/'
KK='https://open.kakao.com/o/s2FvSD7h'
PLACE='https://map.naver.com/p/search/%EC%94%A8%EC%82%AC%EC%9D%B4%EB%93%9C%EC%84%9C%EC%9A%B8'
PER=20
BAN=['발렛','무제한','미안해','케이터링으로','최고의','특별한 순간','소중한 추억','잊지 못할','선사','따로 안 구하','아이폰 스냅','제휴','—','·','100%','보장']
def prices():
    s={98000,78000,39000,200000,150000,300000,770000,440000,330000,250000,70000,100000,52000,55000,110000,222000,1950000,1620000,140000}
    for n in range(1,121):
        m,l=n*98000,n*78000; rm=200000 if n<=10 else 150000 if n<20 else 0; rl=300000 if n<50 else 0
        s|={m,n*39000}
        for d in(770000,440000,200000): s|={m+rm+d}
        if n>=30:
            s|={l}
            for d in(770000,440000,200000): s|={l+rl+d}
    return s
def load(root='.'):
    out=[]
    for f in sorted(glob.glob(f'{root}/posts/*.json'),reverse=True):
        p=json.load(open(f,encoding='utf-8')); p['file']=os.path.basename(f); p['date']=p['file'][:10]; out.append(p)
    return out
def check(P):
    ok=prices(); err=[]; seen={}
    for p in P:
        f=p['file']; say=lambda m:err.append(f'{f}: {m}')
        if not re.fullmatch(r'\d{4}-\d\d-\d\d-\d\d-[a-z0-9-]+\.json',f): say('파일 이름은 2027-01-02-01-slug.json 형식')
        for k in('slug','keyword','title','seo_title','desc','image','alt','lead','sections'):
            if not p.get(k): say(f'{k} 없음')
        if err and err[-1].startswith(f) and '없음' in err[-1]: continue
        if not f.endswith('-'+p['slug']+'.json'): say('slug 와 파일 이름이 다름')
        for k in('slug','title','seo_title','desc'):
            if (k,p[k]) in seen: say(f'{k} 중복: {seen[k,p[k]]}')
            seen[k,p[k]]=f
        if len(p['seo_title'])>38: say('seo_title 38자 초과')
        if not 50<=len(p['desc'])<=95: say(f'desc {len(p["desc"])}자 (50~95)')
        if p['keyword'] not in p['seo_title']: say('seo_title 에 keyword 없음')
        if not os.path.exists('img/'+p['image']): say('이미지 없음')
        body=' '.join([p['title'],p['seo_title'],p['desc'],p['lead'],p['alt']]+[s['h']+' '+s['html'] for s in p['sections']]); t=re.sub('<[^>]+>',' ',body)
        for w in BAN:
            if w in t: say(f'쓰지 않는 표현: {w}')
        for x in re.findall(r'([\d,]+)\s*원',t):
            if int(x.replace(',','') or 0) not in ok: say(f'확인되지 않은 금액: {x}원')
        if re.search(r'\d\s*만\s*원',t): say('금액은 200,000원처럼 숫자로')
        if len(t)<700: say(f'내용이 짧음 ({len(t)}자, 700자 이상)')
        if t.count(p['keyword'])>9: say('keyword 가 너무 많이 반복됨')
        bad=set(re.findall(r'</?([a-z0-9]+)',body))-set('p ul ol li table thead tbody tr th td div b a'.split())
        if bad: say(f'허용하지 않는 태그 {bad}')
        if re.search(r'<(script|style)|\son\w+=',body): say('스크립트 금지')
    return err
CSS='''<style>.top{border-bottom:1px solid var(--line)}.top .w{display:flex;align-items:center;gap:22px;height:72px}.logo{margin-right:auto;text-decoration:none;font:500 20px var(--kr);letter-spacing:-.03em;display:flex;align-items:center;gap:11px;white-space:nowrap}.logo img{height:32px;width:auto}.top a.m{font-size:15.5px;text-decoration:none;padding:10px 0;white-space:nowrap}.top a.m:hover{text-decoration:underline;text-underline-offset:8px}
.art{max-width:760px;margin:auto;padding:36px 22px 110px}.cr{font-size:14.5px;color:var(--soft)}.cr a{display:inline-block;padding:8px 0}.art h1{font-weight:300;font-size:clamp(30px,4.4vw,46px);line-height:1.45;letter-spacing:-.05em;margin-top:30px}.art .lead{font-size:18px;margin-top:20px}.art time{display:block;color:var(--soft);font-size:14.5px;margin-top:18px}.art>img{width:100%;aspect-ratio:3/2;object-fit:cover;margin-top:36px}
.art h2{font-size:clamp(23px,2.7vw,28px);font-weight:400;margin:58px 0 16px}.art p+p,.art ol+p,.art ul+p{margin-top:14px}.art ul,.art ol{margin:14px 0 0;padding-left:1.3em}.art ul{list-style:disc}.art li{margin-top:7px;padding-left:4px}.tb{overflow-x:auto}.tb+p{margin-top:16px;color:var(--soft)}table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.6}th,td{border-bottom:1px solid var(--line);padding:13px 16px 13px 0;text-align:left;vertical-align:top;font-weight:400}thead th{color:var(--soft);font-size:14.5px}tbody th{font-weight:500;min-width:4.5em;max-width:11em}
.cta{background:var(--linen);padding:38px clamp(22px,5vw,44px);margin-top:70px}.cta h2{margin:0 0 8px}.cta div{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}.kk{background:#FEE500!important;border-color:#FEE500!important;color:#191600!important}.rel a,.ls a{display:block;padding:18px 0;border-bottom:1px solid var(--line);text-decoration:none}.rel a:hover,.ls a:hover h2{text-decoration:underline;text-underline-offset:6px;text-decoration-thickness:1px}
.ls a{display:grid;grid-template-columns:180px 1fr;gap:28px;align-items:center;padding:28px 0}.ls img{width:100%;aspect-ratio:4/3;object-fit:cover}.ls h2{margin:0;font-size:22px}.ls p{color:var(--soft);font-size:15.5px;margin-top:6px}.ls time{margin:0 0 4px}.pg{display:flex;gap:8px;margin-top:34px}.pg a,.pg b{display:grid;place-items:center;min-width:44px;height:44px;text-decoration:none;font-weight:400}.pg b{background:var(--linen)}footer{border-top:1px solid var(--line);padding:34px 0 60px;font-size:14.5px;color:var(--soft)}
.top .btn{min-height:44px;padding:0 20px;font-size:15px;white-space:nowrap}@media(max-width:640px){.ls a{grid-template-columns:104px 1fr;gap:18px}.ls h2{font-size:18px}.ls p{display:none}.top .w{height:64px;gap:14px}.top .btn{padding:0 14px}.cta .btn{width:100%}th,td{font-size:15px;padding-right:10px}}</style>'''
e=lambda s:html.escape(s,quote=True)
day=lambda d:f'{int(d[:4])}년 {int(d[5:7])}월 {int(d[8:10])}일'
def bc(*x): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":B+p} for i,(n,p) in enumerate(x)]}
ORG={"@type":"Organization","name":"씨사이드서울","url":B,"logo":{"@type":"ImageObject","url":B+"img/logo.png"}}
def page(src,path,title,desc,img,ld,body,kind='article'):
    u=B+path; font=''.join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>',src)); base=re.search(r'<style>\n/\* 통창.*?</style>',src,re.S)[0]
    ver=''.join(re.findall(r'<meta name="(?:naver|google)-site-verification"[^>]*>',src))
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | 씨사이드서울</title>
<meta name="description" content="{e(desc)}">{ver}
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{u}">
<meta property="og:type" content="{kind}"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="씨사이드서울"><meta property="og:url" content="{u}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{B}img/{img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="../img/logo.png">
{font}
{base}
{CSS}
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":ld},ensure_ascii=False).replace("</","<\\/")}</script>
</head><body>
<header class="top"><div class="w"><a class="logo" href="../"><img src="../img/logo.png" alt="" width="31" height="32">씨사이드서울</a><a class="m" href="./">소식</a><a class="btn kk" href="{KK}" target="_blank" rel="noopener">카톡 예약문의</a></div></header>
{body}
<footer><div class="w">씨사이드서울, 경기 김포시 고촌읍 아라육로152번길 210-22<br><a href="{PLACE}" target="_blank" rel="noopener">네이버 플레이스</a>, <a href="{KK}" target="_blank" rel="noopener">카톡 예약문의</a>, <a href="https://www.instagram.com/seaside_seoul/" target="_blank" rel="noopener">인스타그램</a>, 전화 <a href="tel:010-9852-5589">010-9852-5589</a><br>일부 사진 속 인물은 개인정보 보호를 위해 AI로 바꾼 이미지입니다.</div></footer>
</body></html>
'''
def home(P,pre=''):
    return '''<style>.col a{display:block;text-decoration:none}.col .hd{display:flex;justify-content:space-between;align-items:end;gap:20px}.col .hd a{text-decoration:underline;text-underline-offset:6px;padding:10px 0;white-space:nowrap}.col ul{display:grid;grid-template-columns:repeat(3,1fr);gap:54px clamp(24px,3vw,44px);margin-top:52px}.col img{width:100%;aspect-ratio:3/2;object-fit:cover}.col h3{margin-top:18px}.col time{color:var(--soft);font-size:14.5px}.col li a:hover h3{text-decoration:underline;text-underline-offset:6px;text-decoration-thickness:1px}@media(max-width:900px){.col ul{grid-template-columns:1fr 1fr;gap:36px 18px}.col h3{font-size:18px}}@media(max-width:520px){.col ul{grid-template-columns:1fr;gap:0;margin-top:30px}.col li a{display:grid;grid-template-columns:112px 1fr;gap:18px;align-items:center;padding:14px 0;border-bottom:1px solid var(--line)}.col h3{margin:0;font-size:17px}}</style>
<section class="col band" id="news"><div class="w"><div class="hd"><h2>씨사이드서울 소식</h2><a href="'''+pre+'''news/">전체 보기</a></div><ul>'''+''.join(f'<li><a href="{pre}news/{p["slug"]}.html"><img src="img/{p["image"]}" alt="{e(p["alt"])}" loading="lazy" width="600" height="400"><div><h3>{e(p["title"])}</h3><time datetime="{p["date"]}">{day(p["date"])}</time></div></a></li>' for p in P[:6])+'</ul></div></section>'
def main():
    P=load(); err=check(P)
    if err: print('\n'.join(err)); sys.exit(1)
    src=open('index.html',encoding='utf-8').read(); assert src.count('<!--news-->')==1==src.count('<!--/news-->')
    a,z=src.index('<!--news-->')+11,src.index('<!--/news-->'); src=src[:a]+home(P)+src[z:]; open('index.html','w',encoding='utf-8').write(src)
    shutil.rmtree('news',ignore_errors=True); os.makedirs('news')
    for i,p in enumerate(P):
        path=f'news/{p["slug"]}.html'; rel=[P[(i+j)%len(P)] for j in range(1,min(5,len(P)))]
        body=f'<main class="art"><nav class="cr" aria-label="현재 위치"><a href="../">홈</a> &gt; <a href="./">소식</a></nav><h1>{e(p["title"])}</h1><p class="lead">{e(p["lead"])}</p><time datetime="{p["date"]}">{day(p["date"])}</time><img src="../img/{p["image"]}" alt="{e(p["alt"])}">'+''.join(f'<section><h2>{e(s["h"])}</h2>{s["html"]}</section>' for s in p['sections'])+f'<div class="cta"><h2>돌잔치 예약문의</h2><p>희망 날짜와 인원을 카톡으로 보내주세요. 견적은 홈페이지에서 바로 확인하실 수 있어요.</p><div><a class="btn kk" href="{KK}" target="_blank" rel="noopener">카톡 예약문의</a><a class="btn" href="../#quote">견적 바로 보기</a><a class="btn o" href="{PLACE}" target="_blank" rel="noopener">네이버 플레이스</a></div></div><section class="rel"><h2>다른 소식</h2>'+''.join(f'<a href="{r["slug"]}.html">{e(r["title"])}</a>' for r in rel)+'</section></main>'
        ld=[{"@type":"BlogPosting","headline":p['title'],"description":p['desc'],"image":f'{B}img/{p["image"]}',"datePublished":p['date'],"dateModified":p.get('updated',p['date']),"inLanguage":"ko","keywords":p['keyword'],"mainEntityOfPage":B+path,"author":ORG,"publisher":ORG},bc(('홈',''),('소식','news/'),(p['title'],path))]
        open(path,'w',encoding='utf-8').write(page(src,path,p['seo_title'],p['desc'],p['image'],ld,body))
    N=(len(P)+PER-1)//PER; fn=lambda k:'index.html' if k==1 else f'page{k}.html'
    for k in range(1,N+1):
        path='news/' if k==1 else 'news/'+fn(k)
        pg='' if N==1 else '<nav class="pg" aria-label="페이지">'+''.join(f'<b aria-current="page">{j}</b>' if j==k else f'<a href="{"./" if j==1 else fn(j)}">{j}</a>' for j in range(1,N+1))+'</nav>'
        body='<main class="art"><nav class="cr" aria-label="현재 위치"><a href="../">홈</a> &gt; 소식</nav><h1>씨사이드서울 소식</h1><p class="lead">돌잔치 비용, 준비 순서, 오시는 길을 정리해서 올려요.</p><div class="ls">'+''.join(f'<a href="{p["slug"]}.html"><img src="../img/{p["image"]}" alt="" loading="lazy"><div><time datetime="{p["date"]}">{day(p["date"])}</time><h2>{e(p["title"])}</h2><p>{e(p["desc"])}</p></div></a>' for p in P[(k-1)*PER:k*PER])+'</div>'+pg+'</main>'
        open('news/'+fn(k),'w',encoding='utf-8').write(page(src,path,'돌잔치 소식, 비용과 준비 방법'+(f' {k}쪽' if k>1 else ''),'김포돌잔치 비용, 소규모돌잔치 준비, 마곡, 강서구, 일산, 검단에서 오시는 길까지 돌잔치 준비에 필요한 내용을 올려요.','og.jpg',[{"@type":"CollectionPage","name":"씨사이드서울 소식","url":B+path,"inLanguage":"ko"},bc(('홈',''),('소식','news/'))],body,'website'))
    im=''.join(f'<image:image><image:loc>{B}{f}</image:loc></image:image>' for f in sorted(glob.glob('img/*.jpg'))); last=P[0]['date']
    U=[('',last,im),('news/',last,'')]+[(f'news/{p["slug"]}.html',p.get('updated',p['date']),'') for p in P]
    open('sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(f'<url><loc>{B}{u}</loc><lastmod>{d}</lastmod>{x}</url>\n' for u,d,x in U)+'</urlset>\n')
    print(f'OK 글 {len(P)}개, 목록 {N}쪽')
if __name__=='__main__': main()
