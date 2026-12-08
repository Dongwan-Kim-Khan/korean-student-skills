---
name: law-pack
description: Use when generating lecture notes, study packs, or OX exam prep guides for Korean law/competition-law courses taught without slides or a textbook (oral lectures only). Enforces the v2 study note standard (HTML/CSS + Playwright PDF) with strict oral transcript grounding, 20-25 OX self-tests with split answer keys, and case citation verification against the school library's case database.
---

# Law Pack v2 (슬라이드 없는 법학·경쟁법 강의용 학습노트 v2 표준)

> 이 스킬은 `academic-lecture-pipeline`의 **애드온**이다. HTML 골격·CSS 변수·PDF 렌더링·인용 대조 검사기는 `academic-lecture-pipeline`의 것을 그대로 쓰고, 여기서는 법학 과목에 필요한 차이만 정의한다. 두 스킬을 같은 폴더(`skills/`)에 함께 설치한다.

## 📌 과목 특성 및 개요
본 스킬은 **공식 강의 슬라이드나 교재가 없고, LMS에도 강의자료가 올라오지 않는** 법학 전공 강의(예: 경쟁법, 공정거래법, 규제법)를 위한 학습노트 제작 절차입니다. 자료실에 슬라이드가 없는 것을 오류로 취급하지 않습니다.

다음 **3축 원천 데이터(Tri-Source Pipeline)**를 결합해 강의록을 복원하고, **OX 문제(OMR 카드 형식, O=1번, X=2번)** 시험을 대비합니다.
1. **음성 녹음 전사본 (`<과목>/raw/records/`)**: 교수의 구두 설명, 판례 해석, 현실 비유, 시험 출제/제외 포인트.
2. **현장 촬영 칠판/스크린 사진 (`<과목>/raw/notes/<MM.DD>/`)**: 수업 중 직접 찍어 폴더에 넣어 둔 필기·판서 사진.
3. **학교 도서관이 제공하는 판례 DB**: 수업에서 언급된 실제 판례 전문, 사실관계, 판결요지, 하급심 추이의 교차 검증. (예: 케이스노트, 로앤비 등. 학교마다 구독하는 DB가 다르다.)

---

## 🔑 판례 DB 접근 (학교 도서관 이용)

판례 검증은 블로그 요약 같은 2차 자료에 기대지 않고, **학교 도서관이 구독하는 판례 DB의 판결문 원문**과 **국가법령정보센터(`law.go.kr`)의 현행 조문**으로 한다.

1. **학교 도서관 사이트에 접속**한다. 로그인은 학교 계정으로 사용자가 직접 한다. (비밀번호를 대화나 파일에 적지 않는다. 자동완성이 켜져 있으면 승인만 누른다.)
2. **학술 DB 목록에서 판례 DB를 찾는다.** 검색창에 `casenote`, `로앤비`, `판례` 등을 넣어 보고, 학교가 구독 중인 DB를 연다.
3. **새 창에서 로그인이 끝나면** 사건번호나 사건명으로 검색한다.
4. 브라우저 도구(있다면)를 쓰는 경우에도 로그인·인증 단계는 사용자가 직접 한다.

### 판례 수거 및 분석 지침
- **검색 키워드**: 교수가 구두로 언급한 공식 사건번호(예: `2002두8626`) 또는 기업명·사건명.
- **필수 추출 항목**:
  1. **사건 기본정보**: 대법원/고등법원/행정기관 의결, 선고일자, 공식 사건명.
  2. **사실관계(Facts)**: 당사자의 지위, 시장 상황, 문제된 행위.
  3. **판결요지 및 법리**: 지배적 지위 인정 여부, 부당성·경쟁제한성 판단 기준(합리의 원칙 vs 당연위법), 입증책임 분배.
  4. **다수의견 vs 반대의견/별개의견**: 법리적 대립 쟁점 (OX 함정 출제 포인트).

---

## 🎯 5대 핵심 불변식 (The 5 Golden Invariants)

### 1. 무자료 구두 발언 100% 엄격 접지 (Oral Grounding Invariant)
- 교재가 없으므로 모든 개념·사례·교수님 견해는 `raw/records/*.txt` 전사 파일의 구두 발언에 **사실 접지(Fact-Grounded)**되어야 한다.
- 교수님의 모든 구두 인용과 시험 강조 발언에는 **녹음 타임스탬프(`<span class="ts">MM:SS</span>` 또는 `1:23:45`)를 필수 표기**한다.
- 녹음본에 없는 교수 발언을 상상하거나 꾸며내는 행위는 시험 대비를 교란하는 치명적 오류다. 따옴표 안은 전사 원문 그대로, 아니면 `요지:`로 쓴다. 완료 조건은 `academic-lecture-pipeline/scripts/check_note_quotes.py` 통과다.

### 2. 판례 DB 기반 판례·법령 교차 검증 및 불일치 표기 (Legal Verification Loop)
- 구두 강의 특성상 약칭이나 구어체로 언급된 판례·법령·사건은 판례 DB와 공식 법령으로 공식 명칭과 판시사항을 교차 검증한다:
  - **대법원 판례**: 공식 사건번호, 선고일자, 다수의견 요지 확인.
  - **해외 경쟁법**(수업에서 다룬 경우): 미국 셔먼법·클레이튼법, 주요 판결(예: Trinko, Kodak, Brooke Group), EU 판례(예: AKZO, Huawei v ZTE) 등은 공식 판결문으로 확인한다.
- **판서나 교수 발언이 공식 판례 팩트와 다를 경우**: 슬그머니 고쳐 쓰지 말고, 1쪽 요약의 `.box.warn` ("수업과 실제가 다른 곳")과 본문 카드의 `<div class="row trap"><div class="lb">함정</div><div>... <span class="tag t-warn">불일치</span></div></div>`로 대조 표기한다.
- 검증하지 못한 사건번호·선고일은 쓰지 않고 "확인 필요"로 남긴다.

### 3. OX 시험 3계층 분류 (3-Tier OX Exam Strategy)
OX 문제 중심 시험은 암기 우선순위가 당락을 가른다. 1쪽 요약에서 세 박스로 나눈다:
1. **⭐ 시험 포인트 (`.box.hit`)**: 교수가 수업 중 직접 *"외우세요"*, *"핵심"*, *"이것만 이해하시면"*이라고 말한 쟁점과 타임스탬프.
2. **🚫 출제 제외 (`.box.ex`)**: 교수가 *"이거 시험에 안 나옵니다"*, *"넘어가세요"*, *"모르셔도 됩니다"*라고 밝힌 쟁점과 타임스탬프.
3. **⚠️ 수업-실제 불일치 (`.box.warn`)**: 연도 오기, 선고일자 차이, 용어 차이 등 외부 판례 검증으로 바로잡은 사실.

### 4. 외부 최신 사례 및 학설의 격리 (`<span class="tag t-ext">외부보충</span>`)
- 교수가 스쳐 지나가듯 언급한 최신 사례나 판례 DB에서 찾은 보충 지식은 반드시 `<div class="box ext"><h4><span class="tag t-ext">외부보충</span>...</h4></div>`로 격리해, 시험 범위(수업 내용)와 외부 참고를 바로 구분할 수 있게 한다.

### 5. 셀프 테스트 OX 20~25문항 및 정답 별도 쪽 강제 분리 (Active Recall Split)
- 실제 시험 형식과 같은 **셀프 테스트 OX 20~25문항**을 수록한다. (실제 문항 수는 그 과목 `exam-info.md`나 공지를 따른다.)
- **정답 및 해설은 반드시 다음 페이지(`page-break-after: always;`)로 분리**해 문제 풀이 중 정답이 보이지 않게 한다.
- 정답 해설에는 판례 사건번호와 전사본 타임스탬프를 명기한다.
- 직접 풀어 보고 정답이 하나로 떨어지는지 확인한다. 지문이 판례의 '결론'만이 아니라 '이유'를 묻는지, 부분만 틀린 함정인지도 점검한다.

---

## 📁 3축 합본 제작 워크플로 (Tri-Source Consolidation Workflow)

```mermaid
flowchart LR
    A["① 수업 녹음 전사본<br>(raw/records/*.txt)"] --> D["합본 & 교차검증<br>(타임스탬프+판서+판례)"]
    B["② 칠판/스크린 촬영 사진<br>(raw/notes/&lt;MM.DD&gt;/*.jpg)"] --> D
    C["③ 판례 DB 판결문<br>(학교 도서관 구독 DB)"] --> D
    D --> E["단일 HTML 조판<br>(&lt;MM.DD&gt;_학습노트_v2.html)"]
    E --> F["Playwright PDF 렌더링<br>(render_note_html.py)"]
    F --> G["A4 PDF<br>(&lt;MM.DD&gt;_학습노트_v2.pdf)"]
```

1. **원천 자료 준비 (미구비 시 생성 보류)**:
   - 전사문: `<과목>/raw/records/<과목> MM.DD.txt`
   - 수업 촬영 사진: `<과목>/raw/notes/<MM.DD>/` 이미지를 전수 판독해 판서 키워드·강조 표시를 추출한다. (**사진이 아직 없으면 학습노트를 임의로 만들지 않고 `log.md`에 '대기'로 남긴다.**)
   - 법령·판례 교차 검증: 전사본·사진에 등장하는 법령·판례를 식별한 뒤, 브라우저 도구(있다면) 또는 직접 `law.go.kr`와 학교 도서관 판례 DB에서 현행 조문·사건번호·선고일·판시사항을 확인한다.
2. **HTML 학습노트 작성**: `<과목>/<MM.DD>/<MM.DD>_학습노트_v2.html` (모양은 아래 골격, 시각 부품을 더 쓰려면 `academic-lecture-pipeline`의 '시각 구성' 절)
3. **인용 대조 검사**:
   ```bash
   python <skills 폴더>/academic-lecture-pipeline/scripts/check_note_quotes.py <과목 폴더> <MM.DD>
   ```
4. **Playwright PDF 렌더링**:
   ```bash
   python <skills 폴더>/academic-lecture-pipeline/scripts/render_note_html.py <과목>/<MM.DD>/<MM.DD>_학습노트_v2.html
   ```
5. **검증 및 기록 갱신**: PDF 쪽수, OX 문제-정답 분리 여부를 확인하고 `index.md`, `log.md`를 갱신한다.

---

## 💻 표준 HTML 조판 골격 (법학 v2)

CSS 변수와 컴포넌트 스타일은 `academic-lecture-pipeline/SKILL.md`의 '표준 HTML / CSS 조판 규격'과 같다. 아래는 본문 골격이다.

```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>[과목명] MM.DD 학습노트 v2</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
/* academic-lecture-pipeline의 v2 표준 CSS를 그대로 붙여 넣는다 */
</style>
</head>
<body>

<!-- PAGE 1 : 1쪽 요약 -->
<section class="page">
  <div class="top">
    <div>
      <div class="kicker">[과목명] · 담당 교수 · N주차</div>
      <div class="ttl">MM.DD [주제명]</div>
    </div>
    <div class="meta">수업일 · 녹음 X시간 Y분<br>판서 사진 N장 + 판례 DB 대조 · 외부 검증일</div>
  </div>

  <div class="examline">
    <div><span class="big">OX N문제</span></div>
    <div>시험 일정은 exam-info.md 그대로 · OMR 카드 (O=1번, X=2번)<br>
    <span class="small">시험 형식에 맞춰 위법성 판단 기준 등 교수가 강조한 쟁점을 묻는 지문을 대비하세요.</span></div>
  </div>

  <div class="verdict">
    <h3>오늘의 결론 6줄</h3>
    <ol>
      <li>오늘 강의의 핵심 법리 결론...</li>
    </ol>
  </div>

  <div class="grid2">
    <div class="box hit">
      <h4>시험 포인트 — 교수님이 "외우세요 / 핵심"이라고 한 것</h4>
      <ul>
        <li>쟁점 <span class="ts">MM:SS</span></li>
      </ul>
    </div>
    <div>
      <div class="box ex" style="margin-bottom:8px">
        <h4>출제 제외 — "안 나와요 / 넘어가세요"</h4>
        <ul>
          <li>제외 쟁점 <span class="ts">MM:SS</span></li>
        </ul>
      </div>
      <div class="box warn">
        <h4>수업/판서와 실제 판례가 다른 곳 (판례 DB 검증)</h4>
        <ul>
          <li>판서 오기/축약 → 공식 사건번호 및 판시 사실</li>
        </ul>
      </div>
    </div>
  </div>

  <h2 class="sec"><span class="n">MAP</span>오늘 배운 판례 체계도</h2>
  <div class="map">...</div>
</section>

<!-- PAGE 2~N : 주제별 상세 판례 카드 -->
<section class="page">
  <h2 class="sec"><span class="n">1</span>사건명 (사건번호) <span class="ts">MM:SS</span></h2>
  <div class="card">
    <div class="ch"><span class="t">판례 명칭 및 핵심 법리</span><span class="r">판례 DB 검증 완료</span></div>
    <div class="cb">
      <div class="row"><div class="lb">사실관계</div><div>...</div></div>
      <div class="row"><div class="lb">판시</div><div>...</div></div>
      <div class="row prof"><div class="lb">교수님</div><div><div class="quote">"전사 원문 그대로의 인용" <span class="ts">MM:SS</span></div></div></div>
      <div class="row trap"><div class="lb">함정</div><div>시험 함정 포인트 <span class="tag t-warn">불일치</span></div></div>
    </div>
  </div>
  <div class="box ext">
    <h4><span class="tag t-ext">외부보충</span>판례 DB 심층 분석</h4>
    <p>하급심 판결 추이 및 해외 경쟁법 비교...</p>
  </div>
</section>

<!-- PAGE N+1 : 셀프 테스트 OX 문제 -->
<section class="page">
  <h2 class="sec"><span class="n">Q</span>셀프 테스트 OX 20~25문항 <span class="small">— 정답은 다음 쪽</span></h2>
  <div class="ox">
    <!-- 문제들 -->
  </div>
</section>

<!-- PAGE N+2 : 정답 및 해설 (강제 분리) -->
<section class="page">
  <h2 class="sec"><span class="n">A</span>OX 정답과 판례 근거 한 줄 해설</h2>
  <!-- 정답 및 타임스탬프/사건번호 해설 -->
</section>

<!-- FINAL PAGE : 암기 카드 & 판례 출처 -->
<section class="page">
  <h2 class="sec"><span class="n">R</span>암기 카드 — 시험 전날 5분</h2>
  <div class="fc">...</div>

  <h2 class="sec" style="margin-top:12px"><span class="n">S</span>판례·법령 출처</h2>
  <ol class="src">
    <li>대법원 YYYY. M. D. 선고 사건번호 판결 (판례 DB에서 확인)</li>
  </ol>
  <div class="foot">이 노트의 수업 내용은 녹음(raw/records)과 현장 판서 사진에 근거하며, 판례는 학교 도서관 판례 DB와 국가법령정보센터로 확인했습니다.</div>
</section>

</body>
</html>
```

---

## 📋 공통 필수 규칙 (요약)
1. **교재·단원·회차 번호는 LMS 공지 표기를 그대로 쓴다.** 자체 번호를 만들지 않는다.
2. **시작 전에 LMS 공지에서 시험 범위·제외 공지를 먼저 찾는다.**
3. **교수 발언으로 쓰는 문장은 전사본에서 화자를 확인한다.** 학생 발언이나 영상 내레이션은 교수 해석이 아니다.
4. **노트·녹음에 없는 예시·세부·수치를 넣지 않는다.** '감점', '필수', '시험에 나온다' 같은 말은 녹음에 그 표현이 있을 때만 쓴다.
5. **모의 OX는 직접 풀어서 정답이 하나뿐인지 확인한다.**
6. **문항 수가 공지되기 전에는 문항 수로 읽힐 표현을 피한다.**
7. **검수자(사람·AI)의 지적도 녹음과 판례 원문으로 확인한 뒤 반영한다.**
8. **판례 정보는 확인한 것만 쓴다.** 확인하지 못했다면 "확인 필요"라고 적는다. 판결문에 없는 문장을 판결 인용처럼 쓰지 않는다.
