#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""학습노트 HTML 한 개를 A4 PDF로 바꾼다 (Playwright + Chromium).

사용:
  python render_note_html.py <노트.html> [-o 출력.pdf]

출력을 안 주면 HTML과 같은 이름의 .pdf로 저장한다.
CSS의 @page 설정(A4, 여백)을 그대로 따르고, 배경색·박스 색을 인쇄에 포함한다.
웹폰트(Pretendard 등)와 KaTeX를 쓰는 노트는 인터넷 연결이 필요하다.
"""
import argparse
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def main():
    ap = argparse.ArgumentParser(description="학습노트 HTML을 A4 PDF로 변환")
    ap.add_argument("html", help="변환할 HTML 파일")
    ap.add_argument("-o", "--output", help="출력 PDF 경로 (기본: HTML 옆에 같은 이름.pdf)")
    a = ap.parse_args()

    src = Path(a.html).resolve()
    if not src.is_file():
        print(f"파일이 없어요: {src}")
        return 2
    out = Path(a.output).resolve() if a.output else src.with_suffix(".pdf")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(src.as_uri(), wait_until="networkidle")
        try:  # KaTeX를 쓰는 노트면 수식이 그려질 때까지 잠깐 기다린다
            page.wait_for_selector(".katex", timeout=2000)
        except Exception:
            pass
        page.wait_for_timeout(800)
        page.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        browser.close()
    print(f"저장: {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
