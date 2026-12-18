#!/usr/bin/env python3
"""분야별 단독 페이지의 「이 분야 최신 글」 목록(area_posts.json)을 만든다.

- 네이버·구글 블로그 피드의 새 글을 제목 키워드로 분야에 나눈다(한 글이 여러 분야에 들어갈 수 있음).
- 관리자 글쓰기로 분야에 올린 글(latest.json 의 board=분야)은 페이지의 assets/area.js 가 합친다.
- 발행 후 48시간이 지난 글만, 제목·짧은 요약·링크만 싣는다(update_cards.py 와 같은 기준).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_cards as uc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "area_posts.json"
PER_AREA = 6

AREAS = {
    "medical":    ["의료", "의료인", "의사 면허", "병원", "진료", "수술", "간호", "한의", "약사", "요양", "환자", "의료광고", "의료분쟁"],
    "insurance":  ["보험", "실손", "공제", "약관", "백내장", "고지의무"],
    "stalking":   ["스토킹", "강제추행", "성범죄", "추행", "성폭력", "불법촬영", "카메라등이용촬영"],
    "traffic":    ["음주운전", "음주측정", "교통사고", "무면허운전", "무면허 운전", "뺑소니", "도주치상", "운전면허"],
    "industrial": ["산재", "중대재해", "산업재해", "업무상 재해", "업무상재해", "공무상", "산업안전", "유족급여"],
    "civil":      ["손해배상", "전세", "임대차", "보증금", "부동산", "제조물", "구상금", "지급명령", "청구이의"],
    "criminal":   ["형사", "무죄", "무혐의", "불송치", "기소유예", "구속", "공소", "양형"],
    "family":     ["이혼", "재산분할", "양육", "상속", "유류분", "한정승인"],
    "intl":       ["외국인", "출입국", "체류", "비자", "난민", "해상", "선박", "국제", "다문화"],
    "labor":      ["괴롭힘", "해고", "징계", "노동위원회", "임금", "퇴직금", "갑질"],
}


def topic(title):
    """대괄호 머리말·「○○변호사(가) 본」 같은 필자 소개를 떼고 주제어만 남긴다."""
    t = uc.re.sub(r"^\[[^\]]*\]\s*", "", title)
    t = uc.re.sub(r"^\S*변호사(의|가)?\s*(본|소개)?\s*", "", t)
    t = uc.re.sub(r"[가-힣]*전문\s?변호사", "", t)
    return t


def area_of(text):
    text = topic(text)
    return [a for a, kws in AREAS.items() if any(k in text for k in kws)]


def naver_all(raw, cutoff):
    out = []
    for it in ET.fromstring(raw).iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pub = it.findtext("pubDate")
        cats = " ".join((c.text or "") for c in it.findall("category"))
        if not (title and link and pub) or title.startswith(uc.EXCLUDE_TITLE_PREFIXES) or uc.BOOK_TITLE_WORD in title \
                or set(cats.split()) & set(" ".join(uc.EXCLUDE_NAVER_CATEGORIES).split()):
            continue
        when = uc.parsedate_to_datetime(pub)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        if when > cutoff:
            continue
        m = uc.re.search(r"blog\.naver\.com/dearhn/(\d+)", link) or uc.re.search(r"logNo=(\d+)", link)
        url = f"https://blog.naver.com/dearhn/{m.group(1)}" if m else link.split("?")[0]
        out.append(dict(when=when, title=title, link=url, summary=uc.clean(it.findtext("description"), title=title),
                        src="네이버 블로그", key=title))
    return out


def google_all(raw, cutoff):
    out = []
    A = uc.ATOM
    for e in ET.fromstring(raw).findall(f"{A}entry"):
        title = (e.findtext(f"{A}title") or "").strip()
        link = next((l.get("href") for l in e.findall(f"{A}link") if l.get("rel") == "alternate"), None)
        pub = e.findtext(f"{A}published")
        if not (title and link and pub) or title.startswith(uc.EXCLUDE_TITLE_PREFIXES):
            continue
        when = datetime.fromisoformat(pub.replace("Z", "+00:00"))
        if when > cutoff:
            continue
        labels = " ".join(c.get("term", "") for c in e.findall(f"{A}category"))
        body = e.findtext(f"{A}content") or e.findtext(f"{A}summary") or ""
        out.append(dict(when=when, title=title, link=link, summary=uc.clean(body, title=title),
                        src="구글 블로그(판례 해설)", key=title))
    return out


def main():
    cutoff = datetime.now(timezone.utc) - timedelta(hours=uc.DELAY_HOURS)
    posts = []
    raw_n, raw_g = uc.fetch(uc.NAVER_FEED), uc.fetch(uc.GOOGLE_FEED)
    if (not raw_n or not raw_g) and OUT.exists():
        print("피드 하나 이상을 읽지 못해 기존 목록을 유지합니다.")
        return
    if raw_n:
        posts += naver_all(raw_n, cutoff)
    if raw_g:
        posts += google_all(raw_g, cutoff)
    if not posts and OUT.exists():
        print("피드를 읽지 못해 기존 목록을 유지합니다.")
        return
    posts.sort(key=lambda p: p["when"], reverse=True)
    result = {a: [] for a in AREAS}
    for p in posts:
        for a in area_of(p["key"]):
            if len(result[a]) < PER_AREA:
                result[a].append({"date": p["when"].strftime("%Y-%m-%d"), "title": p["title"], "link": p["link"],
                                  "summary": p["summary"], "src": p["src"]})
    new = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if new == old:
        print("변경 없음", {a: len(v) for a, v in result.items()})
        return
    OUT.write_text(new, encoding="utf-8")
    print("area_posts.json 갱신", {a: len(v) for a, v in result.items()})


if __name__ == "__main__":
    main()
