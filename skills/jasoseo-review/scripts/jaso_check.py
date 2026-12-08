"""자소서 기계 점검: 바이트, 문단 비중, 블라인드 단어, 연결어미 뒤 쉼표, 긴 문장, 반복어, 다른 글과 겹침, 변경률.

사용 (반드시 python -I):
  python -I jaso_check.py 본문.txt [--limit 3000] [--blind 학교명,학과명,출신지역]
                          [--compare 다른지원자.txt] [--prev 이전버전.txt] [--watch 숫자,함께]

바이트 계산은 기본으로 "U+00FF를 넘는 글자 2, 나머지(영문·숫자·공백·줄바꿈) 1"이다
(많은 지원서 페이지의 글자수 계산 함수와 같은 방식). 지원 회사의 계산 방식이 다르면 지원서 화면에서 먼저 확인하고,
CP949 기준(한글 2바이트, 줄바꿈 등은 1~2바이트)이면 --mode cp949 를 쓴다.
"""
import argparse
import difflib
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

CONN_COMMA = re.compile(r"(고|며|지만|면서|아서|어서|여서|하여|해서|으나|는데|도록|기보다|않고)\s*,")
STOP = set("그리고 그러나 하지만 그래서 그런데 저는 제가 있습니다 했습니다 합니다 습니다 것을 것이 것은 수 있는 하는 했고 되었습니다 있었습니다 없었습니다".split())


def nbytes(text, mode):
    if mode == "cp949":
        return len(text.encode("cp949", errors="replace"))
    return sum(2 if ord(c) > 0xFF else 1 for c in text)


def ngrams(text, n=7):
    s = re.sub(r"\s", "", text)
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--limit", type=int, default=3000)
    ap.add_argument("--mode", choices=["msglen", "cp949"], default="msglen")
    ap.add_argument("--blind", default="")
    ap.add_argument("--compare")
    ap.add_argument("--prev")
    ap.add_argument("--watch", default="")
    a = ap.parse_args()

    t = open(a.file, encoding="utf-8").read().rstrip("\n")
    total = nbytes(t, a.mode)
    print(f"[분량] {total:,} / {a.limit:,}byte ({total / a.limit * 100:.1f}%), 여유 {a.limit - total}byte" + ("  ⚠️ 초과" if total > a.limit else ""))

    odd = sorted({c for c in t if 0x80 <= ord(c) <= 0xFF})
    if odd:
        print(f"[주의] 계산 방식에 따라 다르게 셀 수 있는 문자: {odd}")

    print("[문단 비중]")
    for para in t.split("\n\n"):
        head = para.split("\n")[0]
        name = head if head.startswith("[") else head[:20] + "…"
        print(f"  {name:30s} {nbytes(para, a.mode):5d}B {nbytes(para, a.mode) / total * 100:4.0f}%")

    if a.blind:
        hits = {w: t.count(w) for w in a.blind.split(",") if w and w in t}
        print(f"[블라인드 단어] {hits or '없음'}")

    commas = CONN_COMMA.findall(t)
    print(f"[연결어미 뒤 쉼표] {len(commas)}곳 {commas if commas else ''}  (인용문 안이면 괜찮다)")

    sents = [s.strip() for s in re.findall(r"[^.\n]+[.]", t)]
    longs = [s for s in sents if len(s) >= 70]
    print(f"[문장] {len(sents)}개, 평균 {sum(map(len, sents)) / max(1, len(sents)):.0f}자, 70자 넘는 문장 {len(longs)}개")
    for s in longs:
        print(f"   - ({len(s)}자) {s}")

    toks = [w for w in re.findall(r"[가-힣A-Za-z0-9%]{2,}", t) if w not in STOP]
    rep = [(w, c) for w, c in Counter(toks).most_common(15) if c >= 4]
    print(f"[4번 이상 나온 말] {rep or '없음'}  (한 단어가 두 뜻으로 쓰였는지 확인)")
    if a.watch:
        print(f"[지켜볼 말] { {w: t.count(w) for w in a.watch.split(',') if w} }")

    print(f"[큰따옴표 인용] {len(re.findall(chr(34) + '[^' + chr(34) + ']+' + chr(34), t))}개 (실제로 한 말만)")

    if a.compare:
        other = open(a.compare, encoding="utf-8").read()
        common = sorted(ngrams(t) & ngrams(other))
        print(f"[다른 글과 7글자 겹침] {len(common)}개 {common[:30]}")

    if a.prev:
        prev = open(a.prev, encoding="utf-8").read().rstrip("\n")
        rate = (1 - difflib.SequenceMatcher(None, prev, t).ratio()) * 100
        print(f"[이전 버전 대비 문자 변경률] {rate:.1f}%")


if __name__ == "__main__":
    main()
