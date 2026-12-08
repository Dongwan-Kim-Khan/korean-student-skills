# -*- coding: utf-8 -*-
"""학습노트 v2의 '교수님' 인용이 녹음 전사본에 실제로 있는지 기계적으로 확인한다 (보고만, 파일은 안 고침).

왜: 자동 생성 노트의 교수님 인용 상당수가 녹음 원문을 극적으로 각색했거나 녹음·슬라이드 어디에도 없는 예시·인용이었다.
    스킬 규칙만으로는 못 막아서 검사 단계를 둔다.

무엇을 보나:
  - 교수님 인용 = .row.prof 칸, .quote 블록, '교수'가 들어간 문단 안의 큰따옴표 15자 이상
  - 인용에 붙은 타임스탬프(.ts 또는 MM:SS, H:MM:SS, A~B) 앞 3분~뒤 4분 전사본 안에서, 인용 길이만 한 구간을 밀어 가며
    글자 3-그램이 가장 많이 겹치는 곳의 비율(구간 전체와 비교하면 지어낸 문장도 우연히 통과함)
  - 겹침 0.45↑ 원문 / 0.25~0.45 각색(원문으로 바꿀 것) / 0.25↓ 녹음에서 못 찾음(지우거나 원문으로) / 타임스탬프 없음
  - 근처엔 없는데 전사본 전체에선 높으면 '시각 틀림'
사용: python check_note_quotes.py <과목폴더> [MM.DD ...]   (예: python check_note_quotes.py ./2학기/과목A 11.06)
      --v3           노트를 <MM.DD>_학습노트_v3.html에서 읽기 (기본은 _v2)
      --md <파일>    결과를 마크다운으로도 저장
      --from <폴더>  노트를 <폴더>/MM.DD_학습노트_v2.html에서 읽기(수정 전 백업과 비교할 때)
전사본 위치: <과목폴더>/raw/records/ (또는 raw/record/) 아래, 파일명·폴더명에 MM.DD가 들어간 .txt/.md
필요: pip install beautifulsoup4
"""
import os, re, sys, glob
try:
    from bs4 import BeautifulSoup
except ImportError:
    if any(a in ('-h', '--help') for a in sys.argv[1:]):
        BeautifulSoup = None
    else:
        sys.exit('beautifulsoup4가 필요해요: pip install beautifulsoup4')
try:  # 자동 실행에서 -X utf8 없이 불러도 한글·일본어 출력이 깨지지 않게
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

OK, PARA = 0.45, 0.25
TS_RE = re.compile(r"(?<![\d:])(\d{1,2}:\d{2}(?::\d{2})?)(?:\s*[~\-–]\s*(\d{1,2}:\d{2}(?::\d{2})?))?(?![\d:])")
Q_RES = [re.compile(r"“([^“”]*)”"), re.compile(r'"([^"“”]*)"')]  # 짧은 인용도 일단 짝을 맞춰 잡고 길이로 거른다(짝 어긋남 방지)
SKIP_RE = re.compile(r"^\s*(답안 ?골격|채점|정답|모범 ?답안)")
def find_quotes(txt):
    return [q for r in Q_RES for q in r.findall(txt) if len(q) >= 15]
norm = lambda s: re.sub(r"[^가-힣0-9A-Za-z぀-ヿ一-鿿]", "", s)

def sec(t):
    p = [int(x) for x in t.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]

def grams(s, n=3):
    s = norm(s)
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}

def transcripts(subj, mmdd):
    """그 날짜의 전사본들: raw/record(s)/ 아래 파일명이나 폴더명에 MM.DD 또는 'YYYY. M. D.'가 들어간 txt·md"""
    m, d = mmdd.split(".")
    pats = [mmdd, f"{int(m)}. {int(d)}."]
    out = []
    for root in ("raw/records", "raw/record"):
        for f in glob.glob(os.path.join(subj, root, "**", "*.*"), recursive=True):
            if not f.lower().endswith((".txt", ".md")): continue
            rel = os.path.relpath(f, os.path.join(subj, root))
            if any(p in rel for p in pats): out.append(f)
    return sorted(set(out))

def blocks(path):
    """[(시작초, 문단)] — 다글로식 'MM:SS' 줄 다음 문단, 'MM:SS 참석자 1' 줄 다음 문단, '[MM:SS] 문장' 줄을 읽는다"""
    out, cur_t, buf = [], 0, []
    for line in open(path, encoding="utf-8", errors="ignore"):
        s = line.strip()
        m = re.match(r"^\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*(.*)$", s)
        if m and (not m.group(2) or s.startswith("[") or re.fullmatch(r"(참석자|화자|Speaker)\s*\d+", m.group(2))):  # '00:01 참석자 1' 줄도 시각 줄
            if buf: out.append((cur_t, " ".join(buf)))
            cur_t, buf = sec(m.group(1)), ([m.group(2)] if m.group(2) else [])
        elif s:
            buf.append(s)
    if buf: out.append((cur_t, " ".join(buf)))
    return out

def quotes(html):
    soup = BeautifulSoup(html, "html.parser")
    seen, out = set(), []
    def add(text, el):
        q = text.strip()
        if len(norm(q)) < 12 or q in seen or SKIP_RE.match(q): return
        seen.add(q)
        ts_text = " ".join(t.get_text(" ") for t in el.select(".ts"))
        if not ts_text:
            parent = el.parent
            if parent:
                ts_text = " ".join(t.get_text(" ") for t in parent.select(":scope > .ts-foot .ts"))
            if not ts_text:
                card = el.find_parent(class_="card")
                if card:
                    ts_text = " ".join(t.get_text(" ") for t in card.select(".ch .ts, .ts-foot .ts"))
            if not ts_text:
                ts_text = el.get_text(" ")
        ts = [(sec(a), sec(b) if b else sec(a)) for a, b in TS_RE.findall(ts_text)]
        out.append((q, ts))
    for el in soup.select(".row.prof, .quote"):
        txt = el.get_text(" ")
        found = find_quotes(txt)
        if found:
            for q in found: add(q, el)
        elif el.select(".ts") or "prof" in (el.get("class") or []):   # 따옴표 없는 인용 블록은 타임스탬프가 붙었거나 '교수님' 칸일 때만
            body = TS_RE.sub(" ", txt).replace("교수님", "", 1)
            if re.match(r"^\s*(\(여담\)\s*)?요지\s*:", body): continue   # '요지:'는 일부러 풀어 쓴 요약(인용 아님)
            add(body, el)
    for el in soup.find_all(["li", "p", "td"]):
        txt = el.get_text(" ")
        if "교수" in txt:
            for q in find_quotes(txt): add(q, el)
    return out

def best_local(q, text):
    """인용 길이 1.6배 창을 밀어 가며 가장 많이 겹치는 곳의 비율.
    긴 구간 전체와 비교하면 흔한 글자 3-그램이 우연히 맞아 지어낸 문장도 통과했다(11/21 )."""
    g = grams(q)
    tn = norm(text)
    if not g or not tn: return 0.0
    L = max(40, int(len(norm(q)) * 1.6))
    if len(tn) <= L: return len(g & grams(tn)) / len(g)
    step, best = max(5, len(norm(q)) // 6), 0.0
    for i in range(0, len(tn) - L + step, step):
        sc = len(g & grams(tn[i:i + L])) / len(g)
        if sc > best:
            best = sc
            if best >= 0.95: break
    return best

FROM = None   # --from <폴더>: 노트를 <폴더>/MM.DD_학습노트_v2.html에서 읽음(백업 비교용)
SUFFIX = "_v2"

def check(subj, mmdd):
    html_path = os.path.join(FROM, f"{mmdd}_학습노트{SUFFIX}.html") if FROM else os.path.join(subj, mmdd, f"{mmdd}_학습노트{SUFFIX}.html")
    if not os.path.exists(html_path): return None
    trs = transcripts(subj, mmdd)
    bl = [b for f in trs for b in blocks(f)]
    whole = " ".join(t for _, t in bl)
    rows = []
    for q, ts in quotes(open(html_path, encoding="utf-8").read()):
        g = grams(q)
        if not g: continue
        if ts:
            score = max(best_local(q, " ".join(t for t0, t in bl if a - 180 <= t0 <= b + 240)) for a, b in ts)
            glob_score = score if score >= OK else best_local(q, whole)
        else:
            score = glob_score = best_local(q, whole)
        if not bl: verdict = "전사본 없음"
        elif score >= OK: verdict = "원문"
        elif ts and glob_score >= OK: verdict = "시각 틀림"
        elif score >= PARA: verdict = "각색"
        else: verdict = "녹음에서 못 찾음"
        if not ts and verdict == "원문": verdict = "원문(타임스탬프 없음)"
        rows.append((mmdd, round(score, 2), verdict, ", ".join(f"{a // 60}:{a % 60:02d}" for a, _ in ts[:2]) or "-", q))
    return rows, trs

def main():
    if len(sys.argv) < 2 or any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    global FROM, SUFFIX
    SUFFIX = "_v3" if "--v3" in sys.argv else "_v2"
    md = sys.argv[sys.argv.index("--md") + 1] if "--md" in sys.argv else None
    if md in args: args.remove(md)
    FROM = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else None
    if FROM in args: args.remove(FROM)
    subj = args[0]
    dates = args[1:] or sorted(d for d in os.listdir(subj) if re.fullmatch(r"\d\d\.\d\d", d))
    lines, total, bad = [], 0, 0
    for d in dates:
        r = check(subj, d)
        if r is None: continue
        rows, trs = r
        n_bad = sum(1 for x in rows if x[2] in ("각색", "녹음에서 못 찾음", "시각 틀림"))
        total += len(rows); bad += n_bad
        print(f"{d}: 인용 {len(rows)}개, 확인 필요 {n_bad}개, 전사본 {len(trs)}개", flush=True)
        for mmdd, sc, v, ts, q in rows:
            if v.startswith("원문"): continue
            print(f"   [{v} {sc}] {ts}  {q[:90]}")
            lines.append(f"| {mmdd} | {v} | {sc} | {ts} | {q[:160].replace('|', '/')} |")
    print(f"합계: 인용 {total}개 중 확인 필요 {bad}개")
    if md:
        with open(md, "w", encoding="utf-8") as f:
            f.write(f"# 교수님 인용 대조 — {os.path.basename(subj.rstrip('/'))}\n\n| 날짜 | 판정 | 겹침 | 시각 | 인용 |\n|---|---|---|---|---|\n" + "\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
