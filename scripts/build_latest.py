#!/usr/bin/env python3
"""최신판례·뉴스 목록(latest.json)을 만든다.

합치는 자료
  1) latest.txt        : 한 줄씩 직접 적는 목록 (날짜 | 구분 | 제목 | 링크 | 설명)
  2) posts/*.txt              : 「글쓰기」 화면(admin.html)에서 올린 최신 판례·뉴스
     posts/<칸>/*.txt         : 다른 칸에 올린 글. 칸 = results(승소사례) · cases(판례 해설) · media(기고·강의·기사) · latest
                                첫 줄 = 위와 같은 한 줄 형식, 둘째 줄부터 = 본문(선택)

이름이 _ 로 시작하는 파일과 # 으로 시작하는 줄은 무시한다.
외부 패키지 없이 표준 라이브러리만 쓴다.
"""
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "latest.json"

MAX_TITLE, MAX_SUMMARY, MAX_BODY = 200, 400, 6000


def parse_header(line):
    p = [s.strip() for s in line.split("|")]
    if len(p) < 3 or not p[2]:
        return None
    link = p[3] if len(p) > 3 else ""
    if not re.match(r"^https?://", link, re.I):
        link = ""
    return {
        "date": re.sub(r"[./]", "-", p[0]).strip("-"),
        "type": (p[1] or "소식")[:20],
        "title": p[2][:MAX_TITLE],
        "link": link,
        "summary": (p[4] if len(p) > 4 else "").strip()[:MAX_SUMMARY],
        "area": (p[5] if len(p) > 5 else "").strip()[:20],
        "body": "",
    }


def read_latest_txt():
    items = []
    f = ROOT / "latest.txt"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                it = parse_header(line)
                if it:
                    it["board"] = "latest"
                    items.append(it)
    return items


BOARDS = {"latest", "results", "cases", "media",
          "medical", "insurance", "stalking", "traffic", "industrial", "labor", "civil", "criminal", "family", "intl"}   # 뒤 10개 = 분야별 단독 페이지


def read_posts():
    items = []
    d = ROOT / "posts"
    if not d.is_dir():
        return items
    for f in sorted(d.rglob("*.txt")):
        if f.name.startswith("_"):
            continue
        board = f.parent.name if f.parent != d else "latest"
        if board not in BOARDS:
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        idx = next((i for i, l in enumerate(lines) if l.strip() and not l.strip().startswith("#")), None)
        if idx is None:
            continue
        it = parse_header(lines[idx].strip())
        if not it:
            continue
        it["body"] = "\n".join(lines[idx + 1:]).strip()[:MAX_BODY]
        # ★최신 뉴스 = 본문 없는 링크 카드(2026-12-22 lawmri님 지시) — 구분이 「뉴스」면 본문을 버린다.
        #   기사 본문·해설을 홈페이지에 싣지 않고, 별도 페이지(notes/)·사이트맵도 만들지 않는다.
        if it.get("type", "").replace(" ", "") == "뉴스":
            it["body"] = ""
        it["board"] = board
        it["id"] = re.sub(r"[^0-9A-Za-z_-]", "", f.stem)[:60] or ("p" + __import__("hashlib").md5(str(f.relative_to(d)).encode("utf-8")).hexdigest()[:12])
        items.append(it)
    return items


RESULTS_CAT_NO = 14   # 네이버 블로그 「주요 위임사건 결과」


def results_lognos():
    """「주요 위임사건 결과」 카테고리의 글 번호 전부. 못 읽으면 None(승소사례 관리자 글을 싣지 않음)."""
    nos, page = set(), 1
    try:
        while page <= 40:
            url = ("https://blog.naver.com/PostTitleListAsync.naver?blogId=dearhn&currentPage=%d"
                   "&categoryNo=%d&countPerPage=30" % (page, RESULTS_CAT_NO))
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            got = set(re.findall(r'"logNo":"(\d+)"', urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")))
            if not got - nos:
                break
            nos |= got
            page += 1
    except Exception as e:
        print("주요 위임사건 결과 목록을 읽지 못함:", e)
        return None
    return nos


def filter_results(items):
    """승소사례 칸에는 블로그 「주요 위임사건 결과」 카테고리 글만 싣는다(혼입 금지)."""
    if not any(it.get("board") == "results" for it in items):
        return items
    nos = results_lognos()
    out = []
    for it in items:
        if it.get("board") == "results":
            m = re.search(r"blog\.naver\.com/(?:dearhn/|PostView\.naver\?.*?logNo=)(\d+)", it["link"])
            if nos is None:          # 목록을 못 읽은 날은 제외하지 않는다(기존 게시 유지)
                out.append(it); continue
            if not (m and m.group(1) in nos):
                print("승소사례 제외(주요 위임사건 결과 글이 아님):", it["title"][:40])
                continue
        out.append(it)
    return out


SITE = "https://buganglaw.com/"
NOTES = ROOT / "notes"
AREA_NAME = {"medical": "의료", "insurance": "보험", "stalking": "스토킹·강제추행", "traffic": "음주운전·교통사고",
             "industrial": "산재·중대재해", "labor": "직장 내 괴롭힘·해고",
             "civil": "손해배상·민사", "criminal": "형사", "family": "이혼·재산분할·상속", "intl": "국제·출입국·외국인"}


AREA_ORDER = list(AREA_NAME)
CSS = """body{margin:0;font-family:"Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;background:#faf8f4;color:#1b2430;line-height:1.85;font-size:17px}
header{background:#0f1f3a;padding:14px 22px}header a{color:#fff;text-decoration:none;font-weight:700}header span{color:#ff9a3d}
main{max-width:760px;margin:0 auto;padding:30px 22px 60px}.tag{font-size:.8rem;font-weight:700;color:#8a6c3b}
.crumb{font-size:.85rem;color:#5d6a7c}.crumb a{color:#5d6a7c}
h1{font-family:"Noto Serif KR","Nanum Myeongjo",serif;color:#0f1f3a;font-size:1.6rem;line-height:1.45}
h2{font-family:"Noto Serif KR","Nanum Myeongjo",serif;color:#0f1f3a;font-size:1.15rem;margin:28px 0 6px}
.d{color:#8a6c3b;font-size:.9rem}.orig a,.nav a{color:#8a6c3b;font-weight:700}.cta{background:#0f1f3a;color:#fff;border-radius:6px;padding:22px;margin-top:30px}
.cta a{color:#f2dfb4;font-weight:700}.rel{margin-top:30px;border-top:1px solid #e3dccd;padding-top:10px}.rel a{display:block;color:#0f1f3a;margin:8px 0}
.rel small,.list small{color:#5d6a7c}.list a{display:block;color:#0f1f3a;margin:10px 0;text-decoration:none}.list a b{display:block}h2 a{color:inherit;text-decoration:none}.list a{background:#fff;border:1px solid #e3dccd;border-left:3px solid #b08d57;border-radius:4px;padding:14px 18px;margin:12px 0}.list a b{line-height:1.55}.list .ex{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:4;overflow:hidden;font-size:.92rem;line-height:1.7;color:#364152;margin:6px 0 4px}
footer{font-size:.8rem;color:#5d6a7c;max-width:760px;margin:0 auto;padding:0 22px 40px}
.cta b{display:block;font-size:1.1rem;margin-bottom:4px}.cta .bt{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.cta .bt a{border:1px solid #b08d57;border-radius:4px;padding:9px 16px;text-decoration:none}.cta .bt a:first-child{background:#8a6c3b;color:#fff}
.mbar{display:none}@media(max-width:800px){body{padding-bottom:58px}.mbar{display:grid;grid-template-columns:repeat(3,1fr);position:fixed;left:0;right:0;bottom:0;z-index:40;background:#0a1528}.mbar a{color:#fff;text-decoration:none;text-align:center;padding:15px 4px;font-size:.92rem;font-weight:600}.mbar a+a{border-left:1px solid rgba(255,255,255,.14)}.mbar a.call{background:#8a6c3b}}"""
MBAR = '''<div class="mbar" aria-label="빠른 상담"><a class="call" href="tel:0515073353">전화 상담</a><a href="https://talk.naver.com/W5TLFR" target="_blank" rel="noopener">네이버 톡톡</a><a href="https://pf.kakao.com/_pQZxlG/chat" target="_blank" rel="noopener">카카오톡</a></div>'''
# 상담 신청칸 「문의유형」과 글자가 같아야 자동 선택된다(index.html)
FORM_TYPE = {"medical": "의료·보건", "insurance": "보험", "stalking": "스토킹·강제추행", "industrial": "중대재해·산재", "traffic": "음주운전·교통사고·무면허",
             "civil": "손해배상·민사", "criminal": "형사", "family": "이혼·재산분할·상속", "labor": "노동(직장 내 괴롭힘·해고)", "intl": "국제·출입국·외국인"}


def apply_url(area, nid):
    q = {"from": nid}
    if area in FORM_TYPE: q["type"] = FORM_TYPE[area]
    return "../?" + html.escape(urllib.parse.urlencode(q)) + "#apply"
AUTHOR = {"@type": "Person", "name": "박행남", "jobTitle": "변호사", "worksFor": {"@type": "LegalService", "name": "법률사무소 부강", "url": SITE}}


def area_of_item(it):
    return it.get("area") if it.get("area") in AREA_NAME else (it["board"] if it["board"] in AREA_NAME else "")


def body_html(body):
    """「- 쟁점: …」·「실무 포인트: …」 줄은 소제목+문단으로, 「Q: …」/「A: …」 줄은 자주 묻는 질문으로 바꾼다."""
    e = html.escape
    out, faq, q = [], [], None
    for x in re.split(r"\n", body):
        x = x.strip()
        if not x:
            continue
        m = re.match(r"^(?:Q|질문)\s*[:：.]\s*(.+)$", x)
        if m:
            q = m.group(1); continue
        m = re.match(r"^(?:A|답변?)\s*[:：.]\s*(.+)$", x)
        if m and q:
            faq.append((q, m.group(1))); q = None; continue
        m = re.match(r"^-?\s*([가-힣 ]{2,16})\s*:\s*(.+)$", x)
        if m:
            out.append(f"<h2>{e(m.group(1).strip())}</h2><p>{e(m.group(2))}</p>"); continue
        out.append(f"<p>{e(x)}</p>")
    if faq:
        out.append("<h2>자주 묻는 질문</h2>" + "".join(f"<p><b>{e(a)}</b><br>{e(b)}</p>" for a, b in faq))
    return "".join(out), faq


# 2027-01-02 글부터 분야별 주소(<분야>/<id>.html)를 쓴다 — 그 전 글은 notes/ 주소를 그대로 둔다(주소를 옮기지 않음, 2027-01-01 lawmri님 지시)
AREA_URL_FROM = "2027-01-02"
# 같은 분야 글이 3건보다 적으면 가까운 분야 글로 채운다
NEAR = {"medical": ["insurance"], "insurance": ["medical", "traffic"], "stalking": ["criminal"], "traffic": ["criminal", "insurance"],
        "industrial": ["labor", "insurance"], "labor": ["industrial"], "civil": ["family", "insurance"], "criminal": ["stalking", "traffic"],
        "family": ["civil"], "intl": ["criminal", "civil"]}


def page_path(it):
    a = area_of_item(it)
    return f"{a}/{it['id']}.html" if a and it["date"][:10] >= AREA_URL_FROM else f"notes/{it['id']}.html"


def related_of(it, by_area):
    a = area_of_item(it)
    out = [r for r in by_area[a] if r is not it][:5]
    for b in NEAR.get(a, []):
        out += by_area.get(b, [])[:max(0, 3 - len(out))]
    return out


def note_page(it, related):
    """본문이 있는 글은 검색엔진이 읽을 수 있는 고정 페이지(notes/<id>.html)로 만든다."""
    e = html.escape
    paras, faq = body_html(it["body"])
    area = area_of_item(it)
    imgs = sorted((NOTES / "img").glob(f"{it['id']}-*.jpg")) if (NOTES / "img").is_dir() else []
    fig = lambda f, alt: (f'<figure style="margin:22px 0"><img src="../notes/img/{f.name}" alt="{e(alt)}" width="1080" height="608" '
                          f'loading="lazy" style="width:100%;height:auto;border-radius:6px"></figure>')
    if imgs:
        i = paras.find("</p>")
        paras = paras[:i + 4] + fig(imgs[0], it["title"]) + paras[i + 4:] if i >= 0 else fig(imgs[0], it["title"]) + paras
    if len(imgs) > 1:
        j = paras.find("<h2>실무 포인트</h2>")
        j = j if j >= 0 else paras.find("<h2>자주 묻는 질문</h2>")
        f2 = fig(imgs[1], it["title"] + " 핵심 정리")
        paras = paras[:j] + f2 + paras[j:] if j >= 0 else paras + f2
    img_urls = [SITE + "notes/img/" + f.name for f in imgs]
    url = SITE + page_path(it)
    desc = it["summary"] or re.sub(r"\s+", " ", it["body"])[:120]
    back = f'<a href="../{area}.html">{e(AREA_NAME[area])} 분야 안내 →</a> · ' if area else ""
    back += '<a href="../notes/">분야별 판례 해설 모아보기 →</a>'
    lab = ("판결 원문(국가법령정보센터) 보기" if "law.go.kr" in it["link"] else "기사 원문 보기" if "news.naver.com" in it["link"]
           else "자세한 해설은 블로그 원문에서 보기")
    orig = f'<p class="orig"><a href="{e(it["link"])}" target="_blank" rel="noopener">{lab} →</a></p>' if it["link"] else ""
    crumb_vis = '<p class="crumb"><a href="../">홈</a> › ' + (f'<a href="../{area}.html">{e(AREA_NAME[area])}</a> › ' if area else "") + '<a href="../notes/">판례 해설</a></p>'
    rel = ""
    if related:
        rel = '<div class="rel"><h2>' + ("같은 분야 다른 글" if all(area_of_item(r) == area for r in related) else "함께 보면 좋은 글") + '</h2>' + "".join(
            f'<a href="../{e(page_path(r))}">{e(r["title"])} <small>{e(r["date"])}</small></a>' for r in related) + "</div>"
    crumbs = [{"@type": "ListItem", "position": 1, "name": "홈", "item": SITE}]
    if area:
        crumbs.append({"@type": "ListItem", "position": 2, "name": AREA_NAME[area], "item": f"{SITE}{area}.html"})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": it["title"], "item": url})
    lds = [{"@context": "https://schema.org", "@type": "Article", "headline": it["title"][:110], "description": desc,
            "datePublished": it["date"], "dateModified": it["date"], "inLanguage": "ko-KR",
            "author": AUTHOR, "publisher": {"@type": "LegalService", "name": "법률사무소 부강", "url": SITE,
            "telephone": "+82-51-507-3353", "address": {"@type": "PostalAddress", "streetAddress": "법원로 20, 801호", "addressLocality": "연제구", "addressRegion": "부산", "addressCountry": "KR"}},
            "about": AREA_NAME.get(area, "법률"), "articleSection": it["type"], "mainEntityOfPage": url,
            **({"image": img_urls} if img_urls else {})},
           {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}]
    if faq:
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faq]})
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(it['title'])} | 법률사무소 부강</title>
<meta name="description" content="{e(desc)}"><meta name="author" content="박행남 변호사">
<meta property="og:type" content="article"><meta property="og:title" content="{e(it['title'])}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">{f'<meta property="og:image" content="{img_urls[0]}">' if img_urls else ""}<meta property="og:site_name" content="법률사무소 부강"><meta property="article:published_time" content="{e(it['date'])}">
<link rel="canonical" href="{url}"><link rel="alternate" type="application/rss+xml" title="법률사무소 부강 판례 해설" href="../rss.xml"><link rel="icon" type="image/png" href="../assets/favicon_G.png">
{ld}
<style>{CSS}</style></head>
<body><header><a href="../">법률사무소 부강<span>(阜江)</span></a></header>
<main>{crumb_vis}<span class="tag">{e(it['type'])}</span><h1>{e(it['title'])}</h1><p class="d">{e(it['date'])} · 변호사 박행남</p>
{paras}{orig}<p class="nav">{back}</p>{rel}
<div class="cta"><b>비슷한 일을 겪고 계십니까</b>상황을 간단히 남겨 주시면 변호사가 읽어 본 뒤 연락드립니다. 방문이 어려우시면 ZOOM 등 화상 상담도 가능합니다.<div class="bt"><a href="{apply_url(area, it['id'])}">온라인 상담신청</a><a href="tel:0515073353">051-507-3353</a><a href="https://pf.kakao.com/_pQZxlG/chat" target="_blank" rel="noopener">카카오톡</a><a href="https://talk.naver.com/W5TLFR" target="_blank" rel="noopener">네이버 톡톡</a></div></div></main>{MBAR}
<footer>이 글은 판결문을 바탕으로 정리한 일반적인 법률 정보이며, 구체적인 사건은 기록을 검토한 뒤에 말씀드릴 수 있습니다.</footer></body></html>
"""


def short_title(it):
    """목록용 제목 — 앞의 「○○변호사,」와 끝의 「(법원 사건번호)」를 떼어 2줄 안에 질문이 보이게 한다. 글 페이지 제목은 그대로."""
    t = re.sub(r"^[가-힣]{2,12}변호사,\s*", "", it["title"])
    m = re.search(r"\s*\(([^()]*(?:법원|지법|고법|지원)[^()]*\d)\)$", t)
    return (t[:m.start()], m.group(1)) if m else (t, "")


def excerpt(it, lo=170, hi=240):
    """목록에 3줄 이상 보이는 미리보기 — 한 줄 요약 + 본문 첫 문장들(소제목 말·Q/A 제외). 본문에 있는 글자만 쓴다."""
    out = it["summary"].strip()
    if out and out[-1] not in ".?!":
        out += "."
    for x in it["body"].splitlines():
        x = x.strip()
        if re.match(r"^(?:Q|A|질문|답변?)\s*[:：.]", x):
            break
        x = re.sub(r"^-?\s*[가-힣 ]{2,16}\s*:\s*", "", x)
        for s in re.split(r"(?<=[다요까]\.)\s+|(?<=\?)\s+", x):
            if len(out) >= lo:
                return out
            if s and re.search(r"[.?!]$", s):
                out = (out + " " + s).strip()
                if len(out) > hi:
                    return out[:hi].rstrip() + "…"
    return out


HOME_PER_AREA = 3


def write_home_cases(by_area):
    """index.html 「판례 해설」 — 분야별로 최근 글 제목 2줄·미리보기 3줄(2027-01-01 lawmri님 지시)."""
    e = html.escape
    idx = ROOT / "index.html"
    boxes = []
    for a in AREA_ORDER:
        lst = by_area.get(a) or []
        if not lst:
            continue
        rows = ""
        for it in lst[:HOME_PER_AREA]:
            t, src = short_title(it)
            rows += (f'<a class="cn" href="{e(page_path(it))}"><b>{e(t)}</b><span class="ex">{e(excerpt(it))}</span>'
                     f'<small>{e(src + " · " if src else "")}{e(it["date"])}</small></a>')
        boxes.append(f'<div class="cbox"><h3><a href="notes/#{a}">{e(AREA_NAME[a])}</a><a class="all" href="notes/#{a}">전체 {len(lst)}건 →</a></h3>{rows}</div>')
    s = idx.read_text(encoding="utf-8")
    n = re.sub(r"<!-- CASENOTES:START -->.*?<!-- CASENOTES:END -->",
               lambda m: '<!-- CASENOTES:START --><div class="cboxes">' + "\n".join(boxes) + "</div><!-- CASENOTES:END -->", s, flags=re.S)
    if n != s:
        idx.write_text(n, encoding="utf-8")


def hub_page(by_area):
    """notes/index.html — 분야별 판례 해설 모아보기(검색엔진이 따라갈 수 있는 정적 링크)."""
    e = html.escape
    secs, items_ld, n = [], [], 0
    for a in AREA_ORDER + [""]:
        lst = by_area.get(a) or []
        if not lst:
            continue
        name = AREA_NAME.get(a, "기타")
        head = f'<h2 id="{a}"><a href="../{a}.html">{e(name)}</a></h2>' if a else f"<h2>{e(name)}</h2>"
        secs.append(head + '<div class="list">' + "".join(
            f'<a href="../{e(page_path(it))}"><b>{e(it["title"])}</b><span class="ex">{e(excerpt(it))}</span><small>{e(it["date"])}</small></a>' for it in lst) + "</div>")
        for it in lst:
            n += 1
            items_ld.append({"@type": "ListItem", "position": n, "url": SITE + page_path(it), "name": it["title"]})
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "분야별 판례 해설 | 법률사무소 부강",
          "url": SITE + "notes/", "author": AUTHOR, "mainEntity": {"@type": "ItemList", "itemListElement": items_ld}}
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>분야별 판례 해설 | 법률사무소 부강</title>
<meta name="description" content="박행남 변호사가 판결문을 바탕으로 정리한 의료·보험·형사 등 분야별 판례 해설 모음입니다.">
<link rel="canonical" href="{SITE}notes/"><link rel="icon" type="image/png" href="../assets/favicon_G.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head>
<body><header><a href="../">법률사무소 부강<span>(阜江)</span></a></header>
<main><p class="crumb"><a href="../">홈</a> › 판례 해설</p><h1>분야별 판례 해설</h1>
<p>박행남 변호사가 판결문을 직접 읽고 쟁점, 법원 판단, 실무 포인트를 정리한 글입니다.</p>
{"".join(secs)}
<div class="cta">상담이 필요하시면 <a href="../#apply">온라인 상담신청</a> 또는 <a href="tel:0515073353">051-507-3353</a></div></main>
<footer>각 글은 일반적인 법률 정보이며, 구체적인 사건은 기록을 검토한 뒤에 말씀드릴 수 있습니다.</footer></body></html>
"""


def area_block(area, lst):
    """분야 페이지(<area>.html)에 넣는 정적 목록 — 자바스크립트 없이도 검색엔진이 읽는다."""
    e = html.escape
    if not lst:
        return ""
    cards = "".join(f'<a class="apost" href="{e(page_path(it))}"><span class="tag">{e(it["type"])}</span><b>{e(short_title(it)[0])}</b>'
                    f'<small>{e(excerpt(it))}</small><small class="d">{e((short_title(it)[1] + " · ").lstrip(" ·") + it["date"])}</small></a>' for it in lst[:9])
    return (f'\n<section><div class="wrap"><h2>{e(AREA_NAME[area])} 판례 해설</h2><div class="aposts">{cards}</div>'
            f'<p class="links" style="margin-top:16px"><a href="notes/">분야별 판례 해설 모아보기 →</a></p></div></section>\n')


def write_area_blocks(by_area):
    for a in AREA_ORDER:
        f = ROOT / f"{a}.html"
        if not f.exists():
            continue
        s = f.read_text(encoding="utf-8")
        if "<!-- AREA_NOTES:START -->" not in s:
            continue
        n = re.sub(r"<!-- AREA_NOTES:START -->.*?<!-- AREA_NOTES:END -->",
                   lambda m: "<!-- AREA_NOTES:START -->" + area_block(a, by_area.get(a, [])) + "<!-- AREA_NOTES:END -->", s, flags=re.S)
        if n != s:
            f.write_text(n, encoding="utf-8")


def write_notes(items):
    NOTES.mkdir(exist_ok=True)
    keep = {}
    notes = sorted([it for it in items if it.get("body") and it.get("id")], key=lambda x: x["date"], reverse=True)
    by_area = {}
    for it in notes:
        by_area.setdefault(area_of_item(it), []).append(it)
    for it in notes:
        it["page"] = page_path(it)
        f = ROOT / it["page"]
        if not f.parent.exists():      # 분야 폴더 — 주소창에 /family/ 만 쳐도 분야 페이지로 간다
            f.parent.mkdir()
            a = f.parent.name
            (f.parent / "index.html").write_text(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{AREA_NAME[a]}</title><link rel="canonical" href="{SITE}{a}.html"><meta http-equiv="refresh" content="0;url=../{a}.html"></head><body><a href="../{a}.html">{AREA_NAME[a]} 분야 안내</a></body></html>\n', encoding="utf-8")
        f.write_text(note_page(it, related_of(it, by_area)), encoding="utf-8")
        keep[it["page"]] = it["date"]
    for f in [x for d in ["notes"] + AREA_ORDER for x in (ROOT / d).glob("*.html")]:
        if f.name != "index.html" and f"{f.parent.name}/{f.name}" not in keep:
            f.unlink()
    if notes:
        (NOTES / "index.html").write_text(hub_page(by_area), encoding="utf-8")
    write_area_blocks(by_area)
    write_home_cases(by_area)
    write_rss(notes)
    sm = ROOT / "sitemap.xml"
    if sm.exists():
        s = sm.read_text(encoding="utf-8")
        s = re.sub(r"\s*<!-- NOTES:START -->.*?<!-- NOTES:END -->", "", s, flags=re.S)
        urls = (f"\n<url><loc>{SITE}notes/</loc><lastmod>{max(keep.values())}</lastmod><changefreq>weekly</changefreq><priority>0.7</priority></url>" if keep else "")
        urls += "".join(f"\n<url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in sorted(keep.items()))
        s = s.replace("</urlset>", f"<!-- NOTES:START -->{urls}\n<!-- NOTES:END -->\n</urlset>")
        sm.write_text(s, encoding="utf-8")


def write_rss(notes):
    """rss.xml — 네이버 서치어드바이저 RSS 제출용(2026-12-19 lawmri님 지시: 검색 노출 개선). 최근 50건, 본문 전체+그림(절대주소)."""
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    e = html.escape
    kst = timezone(timedelta(hours=9))
    def pub(d):
        try:
            return format_datetime(datetime.strptime(d[:10], "%Y-%m-%d").replace(hour=9, tzinfo=kst))
        except Exception:
            return format_datetime(datetime.now(kst))
    rows = []
    for it in notes[:50]:
        url = SITE + page_path(it)
        paras, _ = body_html(it["body"])
        imgs = sorted((NOTES / "img").glob(f"{it['id']}-*.jpg")) if (NOTES / "img").is_dir() else []
        head = "".join(f'<p><img src="{SITE}notes/img/{f.name}" alt="{e(it["title"])}"></p>' for f in imgs[:1])
        rows.append(f"<item><title>{e(it['title'])}</title><link>{url}</link><guid isPermaLink=\"true\">{url}</guid>"
                    f"<category>{e(AREA_NAME.get(area_of_item(it), '법률'))}</category><author>박행남 변호사</author>"
                    f"<pubDate>{pub(it['date'])}</pubDate><description><![CDATA[{head}{paras}]]></description></item>")
    last = pub(notes[0]["date"]) if notes else pub("")
    x = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
         f'<title>법률사무소 부강 판례 해설</title><link>{SITE}</link><description>부산 법률사무소 부강 박행남 변호사의 분야별 판례 해설</description>'
         f'<language>ko</language><lastBuildDate>{last}</lastBuildDate><atom:link href="{SITE}rss.xml" rel="self" type="application/rss+xml"/>'
         + "".join(rows) + "</channel></rss>\n")
    f = ROOT / "rss.xml"
    if not f.exists() or f.read_text(encoding="utf-8") != x:
        f.write_text(x, encoding="utf-8")


def read_faq():
    """faq.txt — 빈 줄로 나눈 묶음(Q:/A:/분야:/대표:/숨김:). 번호 = 파일 안 순서(고정, 숨김도 번호를 차지)."""
    f = ROOT / "faq.txt"
    if not f.exists():
        return []
    items, cur = [], {}
    for line in f.read_text(encoding="utf-8").splitlines() + [""]:
        line = line.strip()
        if line.startswith("#"):
            continue
        if not line:
            if cur.get("q") and cur.get("a"):
                cur["no"] = len(items) + 1; items.append(cur)
            cur = {}; continue
        m = re.match(r"^(Q|A|분야|대표|숨김)\s*[:：]\s*(.*)$", line)
        if m:
            k = {"Q": "q", "A": "a", "분야": "area", "대표": "top", "숨김": "hide"}[m.group(1)]
            cur[k] = (cur.get(k, "") + " " + m.group(2)).strip() if k == "a" else m.group(2).strip()
        elif cur.get("a"):
            cur["a"] += " " + line
    return items


def write_faq():
    """index.html 의 FAQ 칸(대표 12개 2칸 + 나머지 접기)과 FAQPage 구조화 데이터를 만든다."""
    e = html.escape
    items = [x for x in read_faq() if not str(x.get("hide", "")).startswith("예")]
    idx = ROOT / "index.html"
    if not items or not idx.exists():
        return
    top = [x for x in items if str(x.get("top", "")).startswith("예")][:12]
    rest_pool = [x for x in items if x not in top]
    if len(top) < 12:                                  # 대표가 모자라면 최근 질문으로 채운다
        fill = sorted(rest_pool, key=lambda x: -x["no"])[:12 - len(top)]
        top += fill; rest_pool = [x for x in rest_pool if x not in fill]
    rest = sorted(rest_pool, key=lambda x: -x["no"])   # 최근 추가 순
    qa = lambda x: (f'<details class="qa" id="q{x["no"]}"><summary><span class="qn">Q{x["no"]}</span><span class="qa-t">{e(x["q"])}</span></summary>'
                    f'<p>{e(x["a"])}</p></details>')
    h = f'<div class="faq"><p class="faq-cnt">질문 {len(items)}개 · 매일 더합니다</p><div class="faq2">' + "".join(qa(x) for x in top) + "</div>"
    if rest:
        h += f'<details class="faq-more"><summary>질문 더 보기 ({len(rest)}개) ▾</summary><div class="faq2">' + "".join(qa(x) for x in rest) + "</div></details>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in items]}
    h += f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></div>'
    s = idx.read_text(encoding="utf-8")
    n = re.sub(r"<!-- FAQ:START -->.*?<!-- FAQ:END -->", lambda m: "<!-- FAQ:START -->" + h + "<!-- FAQ:END -->", s, flags=re.S)
    if n != s:
        idx.write_text(n, encoding="utf-8")


def main():
    write_faq()
    items = filter_results(read_latest_txt() + read_posts())
    write_notes(items)
    items.sort(key=lambda x: x["date"], reverse=True)
    new = json.dumps(items, ensure_ascii=False, indent=1) + "\n"
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if new == old:
        print(f"변경 없음 ({len(items)}건)")
        return
    OUT.write_text(new, encoding="utf-8")
    print(f"latest.json 갱신 ({len(items)}건)")


if __name__ == "__main__":
    main()
