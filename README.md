# korean-student-skills

<sub>Three agent skills for Korean university students: lecture notes from recordings, law-course OX drills, and 자기소개서 review. Works with Claude Code and Antigravity.</sub>

<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="녹음은 원문대로, 자소서는 사실대로. 강의 노트, 법학 OX, 자소서 첨삭 스킬 3종. 오른쪽은 가상 예시로, 녹음에 있는 문장은 원문 확인, 녹음에서 못 찾은 문장은 빨간 펜으로 표시하는 인용 검사 화면이에요.">
</p>

<p align="center">
  AI가 쓴 공부 노트와 자소서에서 가장 위험한 건 <b>그럴듯하게 지어낸 말</b>이에요.<br>
  이 스킬 3개는 AI가 <b>녹음에 없는 교수님 말, 내가 하지 않은 경험</b>을 쓰지 못하게 절차와 검사기로 막아 줘요.
</p>

## 들어 있는 스킬

| 스킬 | 하는 일 |
|---|---|
| [`academic-lecture-pipeline`](skills/academic-lecture-pipeline) | 녹음 전사본 + 슬라이드로 학습노트(HTML → A4 PDF) 만들기. 수업을 녹음해서 시험 노트를 만들 때 |
| [`law-pack`](skills/law-pack) | 슬라이드 없는 법학 수업용 애드온: OX 모의시험과 판례 확인. 구두 강의만 있는 법학·경쟁법 과목에 |
| [`jasoseo-review`](skills/jasoseo-review) | 자소서 쓰기·첨삭 절차와 바이트·블라인드 점검 스크립트. 인턴·공채·장학금 지원서에 |

세 스킬은 따로 써도 되고, `law-pack`만은 `academic-lecture-pipeline`과 같이 설치해야 해요(노트 틀과 검사기를 가져다 써요).

## 1. academic-lecture-pipeline: 녹음과 자료에서 학습노트

<p align="center">
  <img src="./assets/readme/pipeline.svg" width="100%" alt="녹음 전사본과 슬라이드·교재를 읽어 HTML 노트를 쓰고, 인용 검사기가 교수 인용이 녹음에 있는지 확인해요. 걸리면 고치고 다시 검사하고, 통과하면 A4 PDF로 만들어요.">
</p>

- **다섯 가지 규칙을 못 어기게 해요.** 녹음 밖 내용 날조 금지, 수업에서 안 나간 범위는 '출제 제외·이월'로 분리, 외부 지식은 `외부보충` 박스로 격리, 슬라이드와 사실이 다르면 숨기지 않고 `불일치`로 표시, 문제와 정답은 서로 다른 쪽.
- **따옴표 안은 녹음 원문이어야 해요.** `check_note_quotes.py`가 노트 속 교수 인용을 전사본과 글자 단위로 비교해서 `원문 / 각색 / 녹음에서 못 찾음 / 시각 틀림`으로 알려 줘요. 노트는 고치지 않고 보고만 해요.
- **과목 유형별 틀이 있어요.** OX, 약술형, 서술형, 계산형, 어학 과목에 맞는 시험 대비 구성과 시각화 가이드가 들어 있어요.
- **PDF는 Playwright로 만들어요.** `render_note_html.py`가 노트 HTML 한 개를 A4 PDF로 바꿔 줘요. 마크다운 마스터팩을 만들어 한 권으로 병합하는 `render_lecture_pack.py`도 있어요.

**폴더 구조** (과목마다 이렇게 두면 돼요)

```text
<학기 폴더>/<과목>/
├── raw/
│   ├── records/      녹음 전사본 (.txt/.md, 파일명에 날짜 MM.DD)
│   └── notes/<날짜>/  슬라이드, 교재 발췌, 판서 사진
├── exam-info.md      시험 날짜·형식·범위를 직접 적어 둔 메모
└── <MM.DD>/
    ├── <MM.DD>_학습노트_v2.html
    └── <MM.DD>_학습노트_v2.pdf
```

**예시 프롬프트**

```text
<과목>/raw/records/의 11.06 전사본과 raw/notes/11.06/ 자료로 학습노트 만들어 줘.
academic-lecture-pipeline 규칙대로 쓰고, PDF 만들기 전에 인용 검사부터 돌려 줘.
```

## 2. law-pack: 슬라이드 없는 법학 수업

<p align="center">
  <img src="./assets/readme/law.svg" width="100%" alt="수업 녹음, 판서 사진, 도서관 판례 DB 세 가지를 합쳐 노트를 만들고, OX 문제 쪽과 정답 쪽을 다른 페이지로 나눠요. 정답 쪽에는 전사 시각과 사건번호를 적고, 확인 못 한 것은 확인 필요로 남겨요.">
</p>

- 교재도 슬라이드도 없는 법학·경쟁법 수업을 **녹음 + 판서 사진 + 판례 원문** 세 가지로 복원해요.
- 교수님이 "외우세요"라고 한 것, "안 나와요"라고 한 것, 수업과 실제 판례가 다른 곳을 1쪽 요약에서 세 칸으로 나눠 보여 줘요.
- **셀프 테스트 OX 20~25문항**을 만들고, 정답은 반드시 다음 쪽에 둬요. 정답마다 전사 시각과 사건번호를 달아요.
- 판례는 학교 도서관이 구독하는 판례 DB(케이스노트, 로앤비 등)와 국가법령정보센터에서 확인해요. 로그인은 직접 해야 하고, 확인하지 못한 사건번호는 쓰지 않아요.

**폴더 구조**: `academic-lecture-pipeline`과 같고, 판서 사진은 `raw/notes/<MM.DD>/`에 넣어요.

**예시 프롬프트**

```text
law-pack으로 11.13 수업 노트 만들어 줘.
전사본은 raw/records/에, 칠판 사진은 raw/notes/11.13/에 있어.
판례는 사건번호를 판례 DB에서 확인한 것만 쓰고, 모르면 "확인 필요"라고 적어 줘.
```

## 3. jasoseo-review: 자소서 쓰기와 첨삭

<p align="center">
  <img src="./assets/readme/jaso.svg" width="100%" alt="자소서 첨삭의 다섯 단계: 조건 확인, 재료 모으기, 뼈대 검수, 문장 검수, 기계 점검. 기계 점검은 jaso_check.py가 바이트와 블라인드 단어를 확인해요.">
</p>

- **사실만 써요.** 기록이나 본인 말로 확인된 경험만 쓰고, 다른 AI가 제안한 "그럴듯한 사실"도 본인이 말한 적 없으면 넣지 않아요.
- **큰 가닥 먼저, 문장은 나중.** 도입이 모든 문단을 덮는지, '왜 이 회사'와 '미래'가 같은 대상을 가리키는지 먼저 보고 나서 문장을 다듬어요.
- **고친 안은 후보로.** 본문은 승인한 뒤에만 바꾸고, 이전 버전은 남겨요. 제출·로그인·비밀번호는 사용자가 직접 해요.
- **`jaso_check.py`로 숫자를 확인해요.** 바이트(회사 계산 방식), 문단 비중, 블라인드 단어, 긴 문장, 반복어, 다른 글과의 겹침, 이전 버전 대비 변경률을 보여 줘요.

**예시 프롬프트**

```text
OO기업 청년인턴 자소서 봐 줘. 공고는 1문항 3000byte고, 초안은 draft.txt야.
jasoseo-review 순서대로 조건 확인부터 하고, 큰 구조 문제를 먼저 알려 줘.
```

```bash
python -I skills/jasoseo-review/scripts/jaso_check.py draft.txt --limit 3000 --blind 학교명,학과명
```

## 설치

스킬은 폴더 하나예요. 쓰려는 폴더를 AI 앱이 스킬을 읽는 자리로 복사하면 끝이에요.

| 앱 | 복사할 곳 |
|---|---|
| Claude Code | `~/.claude/skills/` (프로젝트 안이면 `.claude/skills/`) |
| Antigravity | `~/.gemini/config/skills/` 또는 프로젝트의 `.agents/skills/` |

```bash
# 저장소를 내려받은 뒤, 예: Claude Code에 세 스킬 모두 설치
cp -r skills/academic-lecture-pipeline skills/law-pack skills/jasoseo-review ~/.claude/skills/
```

Windows 파워셸이면 `Copy-Item -Recurse skills\* $HOME\.claude\skills\`처럼 하면 돼요. 복사한 뒤 AI 앱을 새 대화로 열면 스킬 이름이 목록에 나와요.

## 필요한 것

- Python 3.11 이상
- `pip install beautifulsoup4 markdown playwright` 그리고 `playwright install chromium` (PDF 만들기)
- 선택: `pip install pymupdf` (쪽당 글자 수 점검, 여러 회차 PDF 병합)
- 노트 글꼴(Pretendard)과 수식(KaTeX)은 웹에서 불러와서, PDF를 만들 때 인터넷이 필요해요.
- `jasoseo-review`의 점검 스크립트는 표준 라이브러리만 써요.

## 알아 둘 것

- **한국 대학 수업과 한국어 자소서에 맞춰 만들었어요.** 시험 형식 예시(OX, 약술형 등)와 문구가 한국 수업 기준이에요.
- **AI가 만든 결과는 꼭 확인하세요.** 인용 검사기는 글자 겹침으로 비슷한 정도를 보는 도구라서 완벽하지 않아요. 판례·법령·숫자는 시험이나 제출 전에 원자료와 직접 맞춰 보세요.
- **인용을 지어내지 않는 게 이 저장소의 기준이에요.** 녹음에 없는 말은 교수님 말로 쓰지 않고, 확인 못 한 사실은 "확인 필요"로 남겨요.
- 수업 녹음은 학교와 교수님의 규칙을 지켜서 하고, 자료는 개인 학습 범위에서만 쓰세요.
- 예시 프롬프트와 그림 속 문장은 모두 가상이에요. 실제 수업 내용이 아니에요.

## 라이선스

[MIT](LICENSE)
