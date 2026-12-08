---
name: academic-lecture-pipeline
description: Use when generating college lecture notes, study packs, or exam prep guides by cross-referencing voice recordings/transcripts (raw/records/) and slides/textbooks (raw/notes/). Enforces the v2 study note standard (HTML/CSS + Playwright PDF) with zero hallucination, strict timestamp grounding, skipped/deferred scope separation, and exam-aligned recall cards.
---

# Academic Lecture Pipeline v2 (대학 강의 학습노트 v2 전주기 오케스트레이션 표준)

## 📌 개요
본 스킬은 대학 전공 수업을 듣는 학습자를 위한 **[전주기 범과목 강의 학습노트 v2 제작 파이프라인]**입니다.

단일 자체 완결형 HTML(`<MM.DD>_학습노트_v2.html`)을 쓰고, Playwright로 A4 PDF로 변환하는 방식으로 표준화합니다. PDF 변환은 이 스킬의 `scripts/render_note_html.py`를 씁니다.

LLM이 자주 저지르는 세 가지 결함을 막는 것이 목적입니다.
- **녹음본에 없는 외부 지식·인용을 지어내는 것(Hallucination)**
- **수업에서 다루지 않은 교재 전체를 다룬 것처럼 요약하는 진도 왜곡**
- **시험 문제와 정답이 한곳에 섞여 자가 점검을 방해하는 구성**

---

## 📁 폴더 구조 (이 스킬이 기대하는 모양)

```text
<학기 폴더>/
└── <과목>/
    ├── raw/
    │   ├── records/        녹음 전사본 (.txt/.md). 파일명이나 하위 폴더명에 날짜(MM.DD)가 들어가야 한다
    │   ├── notes/<날짜>/   슬라이드·교재 발췌·판서 사진 등 배부 자료
    │   └── assets/         그 밖의 첨부 (LMS 자료 등)
    ├── exam-info.md        시험 날짜·형식·배점·범위(직접 적어 둔 메모). 노트의 시험 배너는 이 파일을 그대로 옮긴다
    ├── <MM.DD>/
    │   ├── <MM.DD>_학습노트_v2.html
    │   └── <MM.DD>_학습노트_v2.pdf
    ├── index.md            회차별 링크 목록
    └── log.md              작업 기록 (처리한 회차, 남긴 경고와 이유, 대기 중인 회차)
```

전사본 폴더 이름은 `raw/records/`가 기본이고 `raw/record/`도 검사기가 함께 읽는다.

---

## 🚫 5대 불변 제약 사항 (Hard Invariants — Zero-Tolerance Rules)

### 1. 무단 날조 0% 및 녹음본 엄격 접지 (Zero-Hallucination & Strict Grounding Invariant)
- **담당 교수가 수업 중 직접 발언하지 않은 내용을 '교수님 설명'이나 '수업 내용'으로 쓰는 행위를 전면 금지**한다.
- 교수의 구두 설명, 핵심 강조, 현실 비유를 인용할 때는 반드시 전사본(`raw/records/`)의 **타임스탬프(`<span class="ts">MM:SS</span>` 또는 `1:23:45`)를 100% 병기**한다.
- 녹음본에서 확인되지 않는 추측성 발언은 단 한 줄도 작성하지 않는다.
- **따옴표("…") 안 = 전사 원문 그대로.** 허용되는 손질은 명백한 STT 오타 수정과 생략(…)뿐이다. 문장을 매끄럽게 다듬거나, 수사("아주 잔인하게", "팍팍", "기계적으로 박아두세요")를 붙이거나, 여러 발언을 합쳐 한 문장으로 만들면 그것은 인용이 아니다 → 따옴표 없이 `요지:`로 쓴다.
- **수업 예시·숫자도 같은 규칙.** '교수님 예시'로 적는 숫자 예시(가격·환율·비율)는 슬라이드나 전사에 실제로 있는 것만. 직접 만든 예시는 `.box.ext`(외부보충)에 '설명용 예시'로 표시한다.
- **완료 조건은 자기 선언이 아니라 검사기 결과다**: 아래 '인용 대조 검사'를 통과하기 전에는 log.md에 "Grounding Invariant 준수"라고 쓰지 않는다.

### 2. 수업 진도 팩트체크 및 스킵/이월 분리 (Scope & Skip Separation Invariant)
- 교재나 슬라이드 전체를 교수가 다 나간 것으로 가정하고 기계적으로 전부 요약하는 행위를 엄격히 금지한다.
- 반드시 녹음본 타임라인을 대조하여:
  1. **당일 실제 집중 강독 페이지**: 본문 주제 카드로 상세 복원.
  2. **수업 미진도 / 스킵 영역 ("안 나와요 / 넘어가세요")**: 1쪽 요약의 `.box.ex` 및 본문에 출제 제외로 명시.
  3. **차기 강의 이월 영역 (Deferred)**: 다음 수업으로 연계 명시.
- 날짜가 다른 수업의 내용을 임의로 끌어와 특정 날짜에 뒤섞지 않는다.

### 3. 외부 보충의 엄격한 격리 (`<span class="tag t-ext">외부보충</span>` & `.box.ext`)
- 수업 밖의 학술 배경지식, 판례 상세, 최신 정책/사건 업데이트는 **수업 내용과 절대 뒤섞지 않는다.**
- 외부 지식은 반드시 `<div class="box ext"><h4><span class="tag t-ext">외부보충</span>...</h4></div>` 박스로 격리하여, 학습자가 시험 대비 시 "수업 발언"과 "외부 참고"를 바로 분별할 수 있도록 한다.

### 4. 슬라이드/수업 발언 vs 공식 팩트 불일치 정직 표기 (`<span class="tag t-warn">불일치</span>` & `.box.warn`)
- 교수의 구두 착오(연도 오기, 사건 명칭 혼동, 통계 수치 오차)나 슬라이드의 오탈자를 임의로 묵인하거나 슬그머니 고쳐 쓰지 않는다.
- 슬라이드 표기와 외부 검증 팩트가 다를 경우:
  - 1쪽 요약의 `.box.warn` ("슬라이드와 실제가 다른 곳")에 명시.
  - 본문 해당 카드 내에 `<div class="row trap"><div class="lb">함정</div><div>... <span class="tag t-warn">불일치</span></div></div>`로 명시.

### 5. 시험 문제와 정답의 별도 페이지 강제 분리 (Active Recall Split Invariant)
- 학습자의 인출 연습(Active Recall) 및 자가 채점을 위해, **연습 문제(OX / 약술형 / 계산형)와 정답·채점 기준은 반드시 서로 다른 페이지(`page-break-after: always;`)로 분리**한다.
- 문제를 풀 때 정답이 시야에 노출되는 배치를 엄격히 금지한다.

---

## 🏛️ 학습노트 v2 표준 아키텍처 (Standard 5-Page System)

```mermaid
flowchart TD
    P1["【PAGE 1 : 1쪽 요약 (Executive Summary)】<br>• 상단 헤더 & 시험 정보 배너 (.examline)<br>• 오늘의 결론 5~6줄 (.verdict)<br>• 시험 포인트 (.box.hit) vs 출제 제외 (.box.ex)<br>• 슬라이드-실제 불일치 (.box.warn) & MAP 체계도"]
    P2["【PAGE 2~N : 주제 카드 (Thematic Concept Cards)】<br>• 카드 헤더: 주제명, 슬라이드 번호, 타임스탬프<br>• 행 그리드: 정의 / 배경 / 전개 / 의의 / 교수님 / 함정<br>• 외부 보충 격리 박스 (.box.ext)"]
    P3["【PAGE N+1 : 셀프 테스트 실전 문제 (Exam Section)】<br>• 과목별 시험 형식 1:1 맞춤 (OX / 약술형 / 계산형)<br>• OMR 기입란 또는 5~8줄 답안 작성 공간"]
    P4["【PAGE N+2 : 정답 & 채점 기준 (Answer & Rubric)】<br>• 문제와 완전히 분리된 별도 페이지<br>• OX 정답 및 타임스탬프 근거 / 약술형 채점 키워드 & 답안 골격"]
    P5["【FINAL PAGE : 5분 암기 카드 & 검증 출처】<br>• 시험 직전 5분 2열 플래시카드 (.fc)<br>• 외부 검증 출처 목록 (.src) 및 근거 파일"]

    P1 --> P2 --> P3 --> P4 --> P5
```

---

## 💻 표준 HTML / CSS 조판 규격 (Template Specification)

모든 학습노트는 단일 `.html` 파일로 작성하며, 아래 규격을 따릅니다.

### 1. 헤더 및 CSS 전역 변수
```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>[과목명] MM.DD 학습노트 v2</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<!-- 일본어·중국어 등 외국어 과목이면 해당 Noto Sans 웹폰트를 추가로 임베드 -->
<style>
:root{
  --ink:#1d2330; --sub:#5b6474; --line:#dde2ea; --bg:#f6f8fb;
  --navy:#1f3a68; --navy-soft:#e8eef8;
  --hit:#b45309; --hit-bg:#fff4e0; --hit-line:#f2b65e;
  --ex:#6b7280; --ex-bg:#f2f3f5;
  --ext:#0f766e; --ext-bg:#e6f5f3; --ext-line:#7cc8bf;
  --warn:#b42318; --warn-bg:#fdecea;
  --ok:#15803d; --ok-bg:#e8f6ec;
}
@page{size:A4;margin:14mm 13mm 15mm 13mm}
*{box-sizing:border-box}
body{font-family:'Pretendard','Malgun Gothic',sans-serif;color:var(--ink);font-size:9.6pt;line-height:1.6;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1,h2,h3,h4{margin:0;line-height:1.3}
p{margin:.25em 0}
ul,ol{margin:.2em 0 .2em 1.15em;padding:0}
li{margin:.12em 0}
.page{page-break-after:always}
.page:last-child{page-break-after:auto}
.small{font-size:8.4pt;color:var(--sub)}
b.k{color:var(--navy)}

/* Header */
.top{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2.5px solid var(--navy);padding-bottom:6px;margin-bottom:10px}
.top .ttl{font-size:17pt;font-weight:800;color:var(--navy);letter-spacing:-.3px}
.top .meta{font-size:8.3pt;color:var(--sub);text-align:right;line-height:1.45}
.kicker{font-size:8.3pt;font-weight:700;color:var(--hit);letter-spacing:.5px}

/* Section titles */
h2.sec{font-size:12.5pt;color:var(--navy);margin:14px 0 7px;padding-left:9px;border-left:4px solid var(--navy);break-after:avoid}
h2.sec .n{color:var(--sub);font-weight:600;margin-right:6px}

/* Tags & Badges */
.tag{display:inline-block;font-size:7.6pt;font-weight:700;padding:0 6px;border-radius:3px;line-height:1.6;vertical-align:1px;margin-right:3px;white-space:nowrap}
.t-hit{background:var(--hit-bg);color:var(--hit);border:1px solid var(--hit-line)}
.t-ex{background:var(--ex-bg);color:var(--ex);border:1px dashed #b8bdc6}
.t-ext{background:var(--ext-bg);color:var(--ext);border:1px solid var(--ext-line)}
.t-warn{background:var(--warn-bg);color:var(--warn);border:1px solid #f1a7a0}
.t-ok{background:var(--ok-bg);color:var(--ok);border:1px solid #9fd3ae}
.ts{display:inline-block;font-size:7.4pt;font-family:Consolas,'Pretendard',monospace;color:#475569;background:#eef1f5;border-radius:3px;padding:0 4px;margin-left:2px;white-space:nowrap}

/* Summary Blocks */
.verdict{background:var(--navy);color:#fff;border-radius:8px;padding:10px 14px;margin-bottom:10px}
.verdict h3{font-size:10pt;font-weight:700;opacity:.85;margin-bottom:4px}
.verdict ol{margin-left:1.2em}
.verdict li{margin:.18em 0;font-size:9.6pt}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.box{border:1px solid var(--line);border-radius:7px;padding:8px 10px;background:#fff;break-inside:avoid}
.box h4{font-size:9.6pt;margin-bottom:4px}
.box.hit{border-color:var(--hit-line);background:var(--hit-bg)}
.box.hit h4{color:var(--hit)}
.box.ex{border:1px dashed #b8bdc6;background:var(--ex-bg)}
.box.ex h4{color:var(--ex)}
.box.ext{border-color:var(--ext-line);background:var(--ext-bg)}
.box.ext h4{color:var(--ext)}
.box.warn{border-color:#f1a7a0;background:var(--warn-bg)}
.box.warn h4{color:var(--warn)}
.examline{display:flex;gap:10px;align-items:center;background:var(--bg);border:1px solid var(--line);border-radius:7px;padding:7px 11px;margin-bottom:9px;font-size:9pt}
.examline .big{font-size:15pt;font-weight:800;color:var(--navy)}

/* Concept Card */
.card{border:1px solid var(--line);border-radius:8px;margin:9px 0;break-inside:avoid;background:#fff}
.card .ch{display:flex;justify-content:space-between;align-items:center;background:var(--bg);border-bottom:1px solid var(--line);padding:6px 11px;border-radius:8px 8px 0 0}
.card .ch .t{font-size:10.6pt;font-weight:800;color:var(--navy)}
.card .ch .r{font-size:8pt;color:var(--sub)}
.card .cb{padding:7px 11px}
.row{display:grid;grid-template-columns:62px 1fr;gap:8px;padding:4px 0;border-bottom:1px dotted var(--line)}
.row:last-child{border-bottom:0}
.row .lb{font-size:8pt;font-weight:700;color:var(--sub);padding-top:1px}
.row.prof .lb{color:var(--hit)}
.row.trap .lb{color:var(--warn)}
.quote{border-left:3px solid var(--hit-line);padding:1px 0 1px 8px;margin:2px 0;color:#3b3226}
.keep{break-inside:avoid}

/* Flashcards & Source List */
.fc{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.fc div{border:1px solid var(--line);border-radius:6px;padding:6px 9px;break-inside:avoid;font-size:8.8pt}
.fc .q{font-weight:700;color:var(--navy)}
.src{font-size:7.8pt;color:var(--sub);word-break:break-all;margin-left:1.9em}
.src li{margin:.1em 0}
.foot{margin-top:8px;font-size:7.6pt;color:var(--sub);border-top:1px solid var(--line);padding-top:4px}
</style>
</head>
```

---

## 🎯 과목 유형별 평가 형식 맞춤 가이드

> **시험 정보(날짜·형식·배점)는 반드시 그 과목의 `exam-info.md`(또는 LMS 공지)를 그대로 옮긴다.** 아래 표는 형식별 구성 요령일 뿐이고, 실제 시험 형식은 과목마다 다르다. 서로 다른 과목의 형식을 한 칸에 묶어 쓰지 않는다(예: 서술형 과목 노트에 약술형 4문제를 넣는 실수).

| 과목 유형 | 예시 | 시험 형식 (1쪽 배너 & 실전 문제) | 핵심 구성 포인트 |
|---|---|---|---|
| **법학 / 규제** | 경쟁법, 민법 등 | **OX 20~25문제** (OMR 카드 대비, O/X 박스) | 국가·법체계 간 법리 비교표, 판례 선고일·사건번호, 교수가 강조한 요건 |
| **정치 (약술형)** | 정치학·지역정치 과목 | **주관식 약술형 4문제** (5~8줄 답안) | 키워드 중심 채점 기준, 교수 고유 개념어, 인과 체계 |
| **외교 / 안보 (서술형)** | 국제정치·안보 과목 | **서술형 논술** (문항 수는 공지 확인 전까지 쓰지 않음) + 수시과제 | 논점 구조(주장-근거-반론), 교수 해석 vs 교재 해석 구분 |
| **정량 / 경제학** | 거시·미시 경제학 원론, 통계 | **선다형 + 단답형 계산 문제** | KaTeX 분수식, 공식/그래프/직관 카드, 단계별 풀이 (별도 쪽) |
| **어학 / 문법** | 외국어 중급 과목 | **어휘/문법 변형 암기 및 실전 독해** | 해당 언어 웹폰트, 교수 강조 예문, 발음 및 뉘앙스 함정 |

---

## 🛠️ 실행 및 PDF 빌드 절차

1. **원천 자료 준비** (없으면 그 회차는 만들지 않고 log.md에 '대기'로만 남긴다):
   - 녹음 전사본: `<과목>/raw/records/` (파일명이나 하위 폴더명에 날짜. 예: `<과목> MM.DD.txt`, `MM.DD/…`, `YYYY. M. D. …`. 확장자 .txt 또는 .md)
   - 배부 자료: `<과목>/raw/notes/<날짜>/`, LMS 첨부 `<과목>/raw/assets/`
   - 시험 정보: `<과목>/exam-info.md`
2. **HTML 학습노트 작성**:
   - `<과목>/<날짜>/<날짜>_학습노트_v2.html`
3. **인용 대조 검사 (필수, PDF 전에)**:
   ```bash
   python <스킬 폴더>/scripts/check_note_quotes.py <과목 폴더> <MM.DD>
   ```
   - 판정 '각색' / '녹음에서 못 찾음' / '시각 틀림'이 0이 될 때까지 고친다: 원문으로 교체 → 안 되면 따옴표 빼고 `요지:` → 근거가 없으면 삭제 또는 외부보충. 슬라이드·영상 자막·교재 문구는 출처를 그렇게 표시(교수 발언 아님).
   - 남기는 경고(STT가 심하게 깨진 진짜 인용 등)는 log.md에 이유와 함께 적는다.
   - 이 검사기는 HTML 학습노트의 `.row.prof`, `.quote`, '교수'가 들어간 문단 안의 큰따옴표 인용을 전사본과 글자 3-그램 겹침으로 비교한다. 보고만 하고 파일은 고치지 않는다.
4. **요약-본문 일관성 점검**: 1쪽 결론·시험 포인트·OX 정답·암기 카드의 방향(상승/하락, 증가/감소, O/X)이 본문 카드·슬라이드와 같은지 마지막에 한 번 더 대조한다(본문은 맞는데 요약만 방향이 반대인 실수가 실제로 자주 나온다).
5. **Playwright PDF 렌더링**:
   ```bash
   python <스킬 폴더>/scripts/render_note_html.py <과목>/<날짜>/<날짜>_학습노트_v2.html
   ```
6. **검증**:
   - 생성된 `<날짜>_학습노트_v2.pdf`를 열어 페이지 넘김, 박스 잘림, 문제-정답 분리 여부 확인.
   - `log.md` 및 `index.md` 최신화.

---

## ⚠️ 흔히 나오는 실패 유형 (다시 나오면 안 됨)
자동으로 여러 회차를 한꺼번에 만든 노트를 검사기로 돌려 보면 아래 유형이 반복해서 나온다. (예시는 설명용 가상 사례다.)
- **각색 인용**: 녹음 "이 요건이 빠지면 성립이 어렵습니다" → 노트 "이 요건 없으면 절대 안 됩니다, 무조건 외우세요". 뜻이 비슷해도 따옴표 안에 넣으면 안 된다.
- **지어낸 예시 + 교수님 박스**: 슬라이드·녹음 어디에도 없는 숫자 예시를 만들고 거기에 교수님 인용까지 붙이는 경우.
- **요약 방향 반대**: 본문은 맞는데 1쪽 요약만 "상승 → 증가"가 "하락 → 증가"로 뒤바뀌는 경우.
- **다른 과목 형식 섞임**: 서술형 과목 노트에 다른 과목의 '약술형 4문제' 배너가 들어가는 경우.
- **자기 선언**: log.md에 'Grounding Invariant 준수'를 반복해서 적었지만 검사는 돌리지 않은 경우.

## 🤖 모델 메모
- 무인(야간) 자동 실행에서 가볍고 빠른 모델은 그럴듯한 교수님 말투를 만들어 내는 경향이 있다. 가능하면 상위 모델로 돌리되, **어떤 모델이든 '인용 대조 검사' 통과가 완료 조건**이다.
- 한 번에 여러 회차를 몰아 만들 때 특히 각색이 늘어난다. 회차마다 전사본을 처음부터 읽고, 회차별로 검사기를 돌린다.

---

## 📋 학습노트 공통 필수 규칙 (8개)
1. **교재·단원·회차 번호는 LMS 공지 표기를 그대로 쓴다.** 자체 번호를 만들지 않는다.
2. **시작 전에 LMS 공지에서 시험 범위·제외 공지를 먼저 찾는다.** ("기말과 관계없다", "건너뛴다", "시험에 안 낸다")
3. **교수 발언·교수 해석으로 쓰는 문장은 전사본에서 화자를 확인한다.** 다큐·영상 내레이션, 학생 발언, 토론 발표자 대상 조언은 교수 해석이 아니다. 교수가 "개인적으로", "제 사견"이라고 한 것은 그렇게 표시한다.
4. **노트·녹음에 없는 예시·세부·수치를 넣지 않는다.** '감점', '필수', '강조', '시험에 나온다' 같은 말은 녹음에 그 표현이 있을 때만 쓴다.
5. **모의고사는 직접 풀어서 정답이 하나뿐인지 확인한다.** 아직 안 배운 문법은 쓰지 않고, 문제지의 괄호 힌트로 정답이 드러나지 않게 한다.
6. **출제 유형은 교수가 말한 유형을 빠짐없이 넣는다.** (예: 어학 과목이면 한자·단어 읽기, 반대 유형, 번역, 문법, 독해, 작문)
7. **문항 수가 공지되기 전에는 '7선'처럼 문항 수로 읽힐 표현도 피한다.**
8. **검수자(사람·AI)의 지적도 녹음으로 확인한 뒤 반영한다.** (예: 문법상 맞는 표현이라도 교수가 수업 녹음에서 금지했다면 녹음 기준을 따른다.)

---

## 🎨 시각 구성 (v3, 선택) — 줄글 대신 그림으로

읽는 사람이 연도·인물·장소·인과를 한눈에 보게 하는 것이 목표다. **내용 기준(5대 불변 제약)은 그대로이고, HTML/시각 모양만 이 절을 따른다.** v2 파일은 덮어쓰지 않고 새 파일은 `<MM.DD>_학습노트_v3.html`로 만든다.

1. **공용 시각 부품은 이 저장소에 들어 있지 않다.** 타임라인·지도·인물 카드를 그리는 자체 CSS/JS 모음(`data-viz` 블록)을 갖고 있다면 `<head>`/`</body>`에서 불러 쓰면 되고, 없으면 같은 역할을 하는 표·인라인 SVG·CSS 도식으로 대신한다. PDF 변환은 v2와 같은 `render_note_html.py`를 쓴다.
2. **쪽 밀도·연속 흐름·태블릿 가독성**:
   - 본문(문제·모범답안 페이지 제외)은 **쪽당 1,300자 이하(목표 1,200자 이하)** 를 유지한다. 넘치면 줄글을 표·연표·도식으로 바꾼다.
   - 본문 주제 카드 사이는 이어서 흐르게 두고(반쯤 빈 페이지 금지), 강제 쪽 나눔은 **문제(Q) · 정답(A) · 암기카드·출처(R/S) 앞**에만 둔다. 표·행·도식에는 `break-inside: avoid`로 중간 잘림만 막는다.
   - 가장 작은 글자도 **약 7.5pt 아래로 내려가지 않게** 한다.
3. **형식 고르기**:
   - 연도 3개 이상 → 연표(`timeline`)
   - 인물 3명 이상 → 인물 줄/카드(`people`)
   - 비교 대상 2개 이상 → 비교표 또는 2×2 매트릭스(`compare`/`matrix`)
   - 원인→결과 3단계 이상 → 흐름도(`flow`)
   - 승계·계보 → `lineage`
   - 장소·영토·기지·전선이 핵심 → 지도(`map`)
4. **과목 유형별 기본 세트**:
   | 과목 유형 | 기본 세트 |
   |---|---|
   | 정치·역사 | 시대별 연표(오늘 구간 강조), 인물 줄/카드, 세력·계보도, 노선 2×2 |
   | 외교·안보 | 지도 장면, 국제질서 흐름도, 주요 문서 연표, 논술 구조 비교 |
   | 경제·정량 | 그래프 SVG(이동 단계 ①②③ 번호), 공식 카드, 학파 연표, 비교표 |
   | 법학 | 판례 연표(국가별 줄), 판단 흐름도(당연위법 vs 합리의 원칙 등), 비교표 |
   | 어학 | 활용표, 예문 카드 (지도·사진 없음) |
5. **데이터 먼저 (선택, `<과목>/data/*.json`)**: 시각 부품을 JSON으로 부르는 방식을 쓴다면 연도·인물·장소를 먼저 `<과목>/data/`(`timeline.json`, `people.json`, `places.json`, `map_scenes.json`)에 `source`(`{ "kind": "transcript"|"text"|"slide"|"external", "ref": "..." }`)와 함께 추가하고 HTML에서 그 `id`로 부른다. 출처 없는 항목은 금지, 수업 밖 지식은 `source.kind="external"`로 구분한다.
6. **사진 규칙**: 자동 실행에서는 인물 사진을 새로 내려받지 않는다. 사전에 없는 인물은 `photo: null`(이니셜 아바타)로 두고 `log.md`에 '사진 필요'로 적는다.
7. **타임스탬프 각주**: 타임스탬프(`.ts`)는 카드 머리(`.ch .r`)나 문단 끝 각주(`.ts-foot`)에 둔다. 문장 중간에 끼워 호흡을 끊지 않는다.
8. **완료 조건**:
   ```bash
   python <스킬 폴더>/scripts/check_note_quotes.py <과목 폴더> <MM.DD> --v3
   python <스킬 폴더>/scripts/check_note_visuals.py <과목 폴더> <MM.DD> --v3
   ```
   둘 다 경고 0이 될 때까지 고친다(남긴 경고는 이유와 함께 `log.md`). `check_note_visuals.py`는 주제 카드에 시각 부품이 있는지, `data-viz` 블록이 참조하는 id가 `data/*.json`에 있는지, 전사 출처의 타임스탬프가 전사본 범위 안인지, (PyMuPDF가 있으면) 쪽당 글자 수를 점검한다. 연도가 `timeline.json`에 등록됐는지까지 보려면 `--years-in-timeline` 옵션을 켠다.

---

## 📚 더 읽을 것
- 단계별 상세 절차(전사본 분류, 진도 대조, 마스터팩 집필, 병합): `references/pipeline-phases.md`
- 과목 유형별 시각화·시험 대비 가이드: `references/subject-archetypes.md`
- 마크다운 마스터팩을 PDF로 만들고 여러 회차를 북마크 포함 한 권으로 병합: `scripts/render_lecture_pack.py --help`
