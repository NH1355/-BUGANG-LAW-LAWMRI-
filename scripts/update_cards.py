#!/usr/bin/env python3
"""블로그 새 글을 홈페이지 카드로 자동 반영한다.

원칙 (블로그 중복 문서 위험 방지)
  - 전문을 가져오지 않는다. 제목 + 짧은 요약 + 원문 링크만 쓴다.
  - 발행 후 DELAY_HOURS 시간이 지난 글만 올린다 (블로그가 먼저 색인되도록).
  - 「주요 위임사건 결과」 카테고리 글은 「주요 위임사건 결과」 영역(AUTO:RESULTS)에 따로 반영한다.
    (변호사 지시 2026-12-17: 위임사건 결과도 자동 게시). 이미 수동 카드로 있는 글은 중복해서 넣지 않는다.
  - 피드를 못 읽으면 기존 카드를 그대로 두고 끝낸다 (빈 화면 방지).

외부 패키지 없이 표준 라이브러리만 쓴다.
"""
import html
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent / "index.html"

DELAY_HOURS = 48          # 발행 후 이 시간이 지난 글만 게시
SUMMARY_CHARS = 80        # 요약 글자 수 (짧게 유지)
GOOGLE_COUNT = 8
NAVER_COUNT = 6
RESULTS_COUNT = 40   # 2026-12-18 lawmri님 「가급적 많은 사건 노출」 — 카드는 5줄로 접혀 있음

GOOGLE_FEED = "https://lawmri.blogspot.com/feeds/posts/default?max-results=30"
NAVER_FEED = "https://rss.blog.naver.com/dearhn.xml"

# 위임사건 결과 카테고리 (별도 영역에 반영)
RESULTS_CATEGORY = "주요 위임사건 결과"

# 자동 게시에서 제외할 네이버 카테고리 (공지·홍보성 글)
EXCLUDE_NAVER_CATEGORIES = {
    "공지사항", "상담 및 위임 방법", "☎️ 사무소 안내",
    "독서·BOOKS", "방송·강의·기고·학회",
}
# 자동 게시에서 제외할 제목 머리말 (외부 기사 공유 등)
EXCLUDE_TITLE_PREFIXES = ("[공유]",)

ATOM = "{http://www.w3.org/2005/Atom}"


def fetch(url):
    last = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (blog-card-updater)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(3)
    print(f"[경고] 피드를 읽지 못했습니다: {url} ({last})")
    return None


def _norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def clean(text, limit=SUMMARY_CHARS, title=""):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"[​\xa0]", " ", text)
    text = re.sub(r"https?://\S+", " ", text)   # 요약에 주소 문자열이 그대로 나오지 않게
    text = _norm(text)
    # 본문이 제목으로 시작하면 제목 부분을 떼어 요약에 제목이 반복되지 않게 한다
    t = _norm(title)
    if t and text.startswith(t):
        text = text[len(t):].lstrip(" -–—:·|")
    # 블로그 글머리 라벨(핵심 3줄 등) 정리
    for _ in range(3):   # 「핵심 3줄 쟁점:」처럼 겹친 머리말도 모두 뗀다
        text = re.sub(r"^(핵심 ?3줄|쟁점|요약)\s*[:：]?\s*", "", text)
    return (text[:limit].rstrip() + "…") if len(text) > limit else text


def parse_google(raw, cutoff):
    items = []
    root = ET.fromstring(raw)
    for e in root.findall(f"{ATOM}entry"):
        title = (e.findtext(f"{ATOM}title") or "").strip()
        link = next((l.get("href") for l in e.findall(f"{ATOM}link") if l.get("rel") == "alternate"), None)
        pub = e.findtext(f"{ATOM}published")
        if not (title and link and pub):
            continue
        when = datetime.fromisoformat(pub.replace("Z", "+00:00"))
        if when > cutoff or title.startswith(EXCLUDE_TITLE_PREFIXES):
            continue
        body = e.findtext(f"{ATOM}content") or e.findtext(f"{ATOM}summary") or ""
        items.append((when, title, link, clean(body, title=title)))
    items.sort(reverse=True)
    return items[:GOOGLE_COUNT]


BOOK_TITLE_WORD = "출간"   # 제목에 이 단어가 있으면 저서 소식으로 본다 (카테고리 무관)
BOOKS_COUNT = 4


MEDIA_CATEGORY = "방송·강의·기고·학회"
MEDIA_COUNT = 6


def media_tag(title):
    """제목 키워드로 강의 / 기고 / 기사 / 소식 구분."""
    if title.startswith("[공유]"):
        return "기사"
    if re.search(r"기고", title):
        return "기고"
    if re.search(r"강의|출강|특강|연수|세미나|교육", title):
        return "강의"
    return "소식"


def parse_naver(raw, cutoff, mode="normal"):
    """mode: 'normal'(일반 글) / 'results'(주요 위임사건 결과) / 'books'(저서 출간 소식)
    / 'media'(강의·기고·기사)."""
    results = mode == "results"
    items = []
    root = ET.fromstring(raw)
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pub = it.findtext("pubDate")
        cats = {(c.text or "").strip() for c in it.findall("category")}
        if not (title and link and pub):
            continue
        is_book = BOOK_TITLE_WORD in title
        is_media = (MEDIA_CATEGORY in cats) or title.startswith("[공유]")
        if mode == "media":
            if is_book or not is_media:
                continue
        elif title.startswith(EXCLUDE_TITLE_PREFIXES):
            continue
        elif mode == "books":
            if not is_book:
                continue
        else:
            if is_book:
                continue
            if cats & EXCLUDE_NAVER_CATEGORIES:
                continue
            if (RESULTS_CATEGORY in cats) != results:
                continue
        when = parsedate_to_datetime(pub)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        if when > cutoff:
            continue
        m = re.search(r"blog\.naver\.com/dearhn/(\d+)", link) or re.search(r"logNo=(\d+)", link)
        url = f"https://blog.naver.com/dearhn/{m.group(1)}" if m else link.split("?")[0]
        items.append((when, title, url, clean(it.findtext("description"), title=title)))
    items.sort(reverse=True)
    limit = {"results": RESULTS_COUNT, "books": BOOKS_COUNT, "media": MEDIA_COUNT}.get(mode, NAVER_COUNT)
    return items[:limit]


def render(items, label):
    out = []
    for when, title, url, summary in items:
        t, u, s = html.escape(title), html.escape(url, quote=True), html.escape(summary)
        cls = "post case" if label == "results" else "post"
        tag = {"results": '<span class="tag">위임사건 결과</span>',
               "books": '<span class="tag">저서 소식</span>'}.get(label, "")
        if label == "media":
            tag = f'<span class="tag">{html.escape(media_tag(title))}</span>'
        out.append(
            f'      <a class="{cls}" href="{u}" target="_blank" rel="noopener" data-date="{when.strftime("%Y-%m-%d")}">'
            f"{tag}<b>{t}</b>" + (f"<small>{s}</small>" if s else "") + "</a>"
        )
    return "\n".join(out)


def outside_hrefs(text, name):
    """AUTO:<name> 블록 밖(수동 카드 등)에 이미 있는 링크 주소 모음 — 중복 방지."""
    outside = re.sub(rf"<!-- AUTO:{name}:START -->.*?<!-- AUTO:{name}:END -->", "", text, flags=re.S)
    return set(re.findall(r'href="([^"]+)"', outside))


def replace_block(text, name, new_inner):
    pat = re.compile(rf"(<!-- AUTO:{name}:START -->)(.*?)(<!-- AUTO:{name}:END -->)", re.S)
    if not pat.search(text):
        print(f"[경고] index.html 에 AUTO:{name} 표시가 없습니다.")
        return text
    return pat.sub(lambda m: f"{m.group(1)}\n{new_inner}\n      {m.group(3)}", text)


ARCHIVE = HOME.parent / "blog.html"
ARCHIVE_FEED = "https://lawmri.blogspot.com/feeds/posts/default?max-results=150"


def write_archive(raw):
    """blog.html — 구글 블로그 공개 글 전체 목록(제목·날짜·링크만, 2026-12-23 lawmri님 「보완해」).
    서치 콘솔 실측(색인 3 · 「발견됨-미색인」 42)에 따라, 구글이 이미 색인한 홈페이지에서
    블로그 글 전부로 가는 링크 길을 둔다. 본문은 옮기지 않는다(중복 문서 방지). 못 읽으면 기존 파일 유지."""
    rows = []
    for e in ET.fromstring(raw).findall(f"{ATOM}entry"):
        title = (e.findtext(f"{ATOM}title") or "").strip()
        link = next((l.get("href") for l in e.findall(f"{ATOM}link") if l.get("rel") == "alternate"), None)
        pub = (e.findtext(f"{ATOM}published") or "")[:10]
        if title and link and pub and not title.startswith(EXCLUDE_TITLE_PREFIXES):
            rows.append((pub, title, link))
    if not rows:
        return False
    rows.sort(reverse=True)
    esc = html.escape
    lis = "\n".join(f'<li><a href="{esc(u)}">{esc(t)}</a> <small>{d.replace("-", ". ")}.</small></li>' for d, t, u in rows)
    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>판례 해설 블로그 전체 글 목록 | 법률사무소 부강 박행남 변호사</title>
<meta name="description" content="법률사무소 부강 박행남 변호사가 판결문을 읽고 정리한 판례 해설 블로그(lawmri.blogspot.com) 전체 글 목록입니다. 의료·보험·형사·노동·행정 판례.">
<link rel="canonical" href="https://buganglaw.com/blog.html">
<link rel="icon" type="image/png" href="assets/favicon_G.png">
<style>
  body{{margin:0;font-family:"Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;color:#1b2430;background:#faf8f4;line-height:1.8;font-size:16px}}
  header{{background:#0f1f3a;color:#fff}}
  header .in{{max-width:820px;margin:0 auto;padding:16px 22px;display:flex;align-items:center;gap:10px}}
  header img{{width:34px;height:34px;border-radius:50%}}
  header a{{margin-left:auto;color:#d6dded;text-decoration:none;font-size:.9rem}}
  main{{max-width:820px;margin:0 auto;padding:34px 22px 70px}}
  h1{{font-family:"Noto Serif KR","Nanum Myeongjo","Batang",serif;color:#0f1f3a;font-size:1.6rem}}
  p,li{{color:#364152}} ol{{padding-left:1.4em}} li{{margin:6px 0}}
  li a{{color:#0f1f3a}} small{{color:#8a8f98;white-space:nowrap}}
</style>
</head>
<body>
<header><div class="in"><img src="assets/emblem_G.png" alt=""><b>법률사무소 부강(阜江)</b><a href="./">홈페이지로 →</a></div></header>
<main>
<h1>판례 해설 블로그 전체 글</h1>
<p>박행남 변호사가 판결문을 읽고 정리한 판례 해설입니다(최신순 {len(rows)}건). 제목을 누르면 블로그 원문으로 이동합니다.</p>
<ol>
{lis}
</ol>
<p><a href="https://blog.naver.com/dearhn">네이버 블로그 바로가기</a> · <a href="./">홈페이지로</a></p>
</main>
</body>
</html>
"""
    old = ARCHIVE.read_text(encoding="utf-8") if ARCHIVE.exists() else ""
    if old != page:
        ARCHIVE.write_text(page, encoding="utf-8")
        print(f"blog.html 갱신 ({len(rows)}건)")
    return True


def main():
    cutoff = datetime.now(timezone.utc) - timedelta(hours=DELAY_HOURS)
    raw_all = fetch(ARCHIVE_FEED)
    if raw_all:
        try:
            write_archive(raw_all)
        except ET.ParseError as e:
            print(f"[경고] 전체 목록 피드 해석 실패: {e}")
    text = HOME.read_text(encoding="utf-8")
    before = text

    raw = fetch(GOOGLE_FEED)
    if raw:
        g = parse_google(raw, cutoff)
        if g:
            text = replace_block(text, "GOOGLE", render(g, "google"))
            print(f"구글 블로그 카드 {len(g)}건")

    raw = fetch(NAVER_FEED)
    if raw:
        n = parse_naver(raw, cutoff)
        if n:
            text = replace_block(text, "NAVER", render(n, "naver"))
            print(f"네이버 블로그 카드 {len(n)}건")

        have = outside_hrefs(text, "RESULTS")
        r = [x for x in parse_naver(raw, cutoff, mode="results") if x[2] not in have]
        if r:
            text = replace_block(text, "RESULTS", render(r, "results"))
            print(f"위임사건 결과 카드 {len(r)}건 (수동 카드와 중복 제외)")

        have_m = outside_hrefs(text, "MEDIA")
        md = [x for x in parse_naver(raw, cutoff, mode="media") if x[2] not in have_m]
        if md:
            text = replace_block(text, "MEDIA", render(md, "media"))
            print(f"강의·기고·기사 카드 {len(md)}건 (수동 카드와 중복 제외)")

        b = parse_naver(raw, cutoff, mode="books")
        if b:
            text = replace_block(text, "BOOKS", render(b, "books"))
            print(f"저서 소식 카드 {len(b)}건")

    if text == before:
        print("변경 없음")
        return 0
    HOME.write_text(text, encoding="utf-8")
    print("index.html 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main())
