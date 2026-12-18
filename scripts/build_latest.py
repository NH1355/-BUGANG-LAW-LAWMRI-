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


def note_page(it):
    """본문이 있는 글은 검색엔진이 읽을 수 있는 고정 페이지(notes/<id>.html)로 만든다."""
    e = html.escape
    paras = "".join(f"<p>{e(x)}</p>" for x in re.split(r"\n\s*\n|\n", it["body"]) if x.strip())
    area = it.get("area") if it.get("area") in AREA_NAME else (it["board"] if it["board"] in AREA_NAME else "")
    back = f'<a href="../{area}.html">{e(AREA_NAME[area])} 분야 안내 →</a>' if area else '<a href="../#cases">판례 해설 더 보기 →</a>'
    orig = f'<p class="orig"><a href="{e(it["link"])}" target="_blank" rel="noopener">자세한 해설은 블로그 원문에서 보기 →</a></p>' if it["link"] else ""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": it["title"], "datePublished": it["date"],
          "author": {"@type": "Person", "name": "박행남", "jobTitle": "변호사"},
          "publisher": {"@type": "LegalService", "name": "법률사무소 부강", "url": SITE},
          "mainEntityOfPage": SITE + "notes/" + it["id"] + ".html"}
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(it['title'])} | 법률사무소 부강</title>
<meta name="description" content="{e(it['summary'] or it['body'][:120])}">
<link rel="canonical" href="{SITE}notes/{it['id']}.html"><link rel="icon" type="image/png" href="../assets/favicon_G.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>body{{margin:0;font-family:"Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;background:#faf8f4;color:#1b2430;line-height:1.85;font-size:17px}}
header{{background:#0f1f3a;padding:14px 22px}}header a{{color:#fff;text-decoration:none;font-weight:700}}header span{{color:#ff9a3d}}
main{{max-width:760px;margin:0 auto;padding:36px 22px 60px}}.tag{{font-size:.8rem;font-weight:700;color:#8a6c3b}}
h1{{font-family:"Noto Serif KR","Nanum Myeongjo",serif;color:#0f1f3a;font-size:1.6rem;line-height:1.45}}
.d{{color:#8a6c3b;font-size:.9rem}}.orig a,.nav a{{color:#8a6c3b;font-weight:700}}.cta{{background:#0f1f3a;color:#fff;border-radius:6px;padding:22px;margin-top:30px}}
.cta a{{color:#f2dfb4;font-weight:700}}footer{{font-size:.8rem;color:#5d6a7c;max-width:760px;margin:0 auto;padding:0 22px 40px}}</style></head>
<body><header><a href="../">법률사무소 부강<span>(阜江)</span></a></header>
<main><span class="tag">{e(it['type'])}</span><h1>{e(it['title'])}</h1><p class="d">{e(it['date'])} · 변호사 박행남</p>
{paras}{orig}<p class="nav">{back}</p>
<div class="cta">상담이 필요하시면 <a href="../#apply">온라인 상담신청</a> 또는 <a href="tel:0515073353">051-507-3353</a> · 방문이 어려우시면 ZOOM 등 화상 상담도 가능합니다.</div></main>
<footer>이 글은 판결문을 바탕으로 정리한 일반적인 법률 정보이며, 구체적인 사건은 기록을 검토한 뒤에 말씀드릴 수 있습니다.</footer></body></html>
"""


def write_notes(items):
    NOTES.mkdir(exist_ok=True)
    keep = set()
    for it in items:
        if it.get("body") and it.get("id"):
            (NOTES / f"{it['id']}.html").write_text(note_page(it), encoding="utf-8")
            it["page"] = f"notes/{it['id']}.html"
            keep.add(it["page"])
    for f in NOTES.glob("*.html"):
        if f"notes/{f.name}" not in keep:
            f.unlink()
    sm = ROOT / "sitemap.xml"
    if sm.exists():
        s = sm.read_text(encoding="utf-8")
        s = re.sub(r"\s*<!-- NOTES:START -->.*?<!-- NOTES:END -->", "", s, flags=re.S)
        urls = "".join(f"\n<url><loc>{SITE}{p}</loc></url>" for p in sorted(keep))
        s = s.replace("</urlset>", f"<!-- NOTES:START -->{urls}\n<!-- NOTES:END -->\n</urlset>")
        sm.write_text(s, encoding="utf-8")


def main():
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
