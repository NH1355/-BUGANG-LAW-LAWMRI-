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
import json
import re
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
        "summary": " | ".join(p[4:]).strip()[:MAX_SUMMARY],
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


BOARDS = {"latest", "results", "cases", "media"}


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
        items.append(it)
    return items


def main():
    items = read_latest_txt() + read_posts()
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
