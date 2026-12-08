"""Visual and data-integrity checker for v2/v3 study notes (학습노트 시각·데이터 점검).

Usage:
  python check_note_visuals.py <과목폴더> [MM.DD ...] [--v3] [--years-in-timeline]

  --v3                  <MM.DD>_학습노트_v3.html/.pdf를 점검 (기본은 _v2)
  --years-in-timeline   본문에 나온 연도가 <과목폴더>/data/timeline.json에 등록돼 있는지도 점검

점검 항목: 쪽당 글자 수(PyMuPDF가 있을 때), 주제 카드의 시각 부품 유무,
data/*.json의 출처(source)와 전사본 타임스탬프 범위, data-viz 블록이 참조하는 id.
필요: pip install beautifulsoup4 (선택: pymupdf)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup

try:  # Windows 콘솔에서도 한글이 깨지지 않게
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

TS_RE = re.compile(r"(\d{1,2}:\d{2}(?::\d{2})?)\s*(?:[~-]\s*(\d{1,2}:\d{2}(?::\d{2})?))?")
YEAR_RE = re.compile(r"(?<!\d)(18[5-9]\d|19\d\d|20[0-2]\d|2030)(?!\d)")
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DATE_DIR_RE = re.compile(r"^\d{2}\.\d{2}$")

MAX_PAGE_CHARS = 1300


def parse_sec(ts: str) -> int:
    """Convert MM:SS or HH:MM:SS into seconds."""
    parts = [int(p) for p in ts.strip().split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return -1


def load_transcript_bounds(course_dir: Path) -> dict[str, tuple[int, int]]:
    """Scan raw/record(s)/ transcripts and return {filename: (min_sec, max_sec)}."""
    bounds: dict[str, tuple[int, int]] = {}
    for sub in ("raw/record", "raw/records"):
        rec_dir = course_dir / sub
        if not rec_dir.is_dir():
            continue
        for p in rec_dir.glob("*.txt"):
            text = p.read_text(encoding="utf-8", errors="ignore")
            secs: list[int] = []
            for m in TS_RE.finditer(text):
                s1 = parse_sec(m.group(1))
                if s1 >= 0:
                    secs.append(s1)
                if m.group(2):
                    s2 = parse_sec(m.group(2))
                    if s2 >= 0:
                        secs.append(s2)
            if secs:
                bounds[p.name] = (min(secs), max(secs))
            else:
                bounds[p.name] = (0, 0)
    return bounds


def extract_years_from_timeline(data: Any) -> set[int]:
    """Collect 4-digit years covered in timeline.json events."""
    years: set[int] = set()
    if isinstance(data, list):
        events = data
    elif isinstance(data, dict):
        events = data.get("events") or data.get("items") or []
    else:
        events = []
    for ev in events:
        if not isinstance(ev, dict):
            continue
        for key in ("date", "year", "end_date", "end_year"):
            val = ev.get(key)
            if val is None:
                continue
            for m in YEAR_RE.findall(str(val)):
                years.add(int(m))
    return years


def extract_ids_from_json(filename: str, data: Any) -> set[str]:
    """Extract declared entity IDs from a course data/*.json file."""
    ids: set[str] = set()
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and item.get("id"):
                ids.add(str(item["id"]))
        return ids
    if not isinstance(data, dict):
        return ids
    for key in ("events", "people", "places", "scenes", "lineages", "comparisons", "items", "nodes"):
        val = data.get(key)
        if isinstance(val, list):
            for item in val:
                if isinstance(item, dict) and item.get("id"):
                    ids.add(str(item["id"]))
    if data.get("id"):
        ids.add(str(data["id"]))
    return ids


def validate_source(
    src: Any,
    label: str,
    transcript_bounds: dict[str, tuple[int, int]],
    warnings: list[tuple[str, str]],
) -> None:
    """Validate source object and transcript timestamp bounds."""
    if not isinstance(src, dict) or not src.get("kind"):
        warnings.append(("출처 누락", f"{label}: source 또는 source.kind 누락"))
        return
    if src.get("kind") == "transcript":
        fname = src.get("file")
        ts_val = src.get("ts")
        if (not fname or not ts_val) and src.get("ref"):
            m_ref = re.match(
                r"^\s*(.+?\.txt)\s+(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[~-]\s*\d{1,2}:\d{2}(?::\d{2})?)?)\s*$",
                str(src["ref"]),
            )
            if m_ref:
                fname = fname or m_ref.group(1).strip()
                ts_val = ts_val or m_ref.group(2).strip()
        if not fname or not ts_val:
            warnings.append(("전사 시각 없음", f"{label}: transcript 출처에 file 또는 ts 누락"))
            return
        fname_base = Path(str(fname)).name
        if fname_base not in transcript_bounds:
            warnings.append(("전사 시각 없음", f"{label}: 전사 파일 없음 ({fname_base})"))
            return
        min_s, max_s = transcript_bounds[fname_base]
        matches = TS_RE.findall(str(ts_val))
        if not matches:
            warnings.append(("전사 시각 없음", f"{label}: ts 형식 오류 ({ts_val})"))
            return
        for a, b in matches:
            sa = parse_sec(a)
            sb = parse_sec(b) if b else sa
            if sa < 0 or sb < sa or sb > max_s + 30 or sa < max(0, min_s - 60):
                warnings.append(
                    ("전사 시각 없음", f"{label}: {fname_base} 범위({min_s}s~{max_s}s) 밖 시각 ({ts_val})")
                )


def load_course_data(
    course_dir: Path,
    transcript_bounds: dict[str, tuple[int, int]],
    warnings: list[tuple[str, str]],
    notices: list[str],
) -> tuple[dict[str, set[str]], set[int]]:
    """Load [course]/data/*.json, validate sources, and collect IDs/years/photo notices."""
    data_dir = course_dir / "data"
    id_map: dict[str, set[str]] = {
        "timeline": set(),
        "people": set(),
        "places": set(),
        "map_scenes": set(),
        "all": set(),
    }
    timeline_years: set[int] = set()
    if not data_dir.is_dir():
        return id_map, timeline_years

    for jf in sorted(data_dir.glob("*.json")):
        try:
            raw = json.loads(jf.read_text(encoding="utf-8"))
        except Exception as exc:
            warnings.append(("출처 누락", f"{jf.name}: JSON 파싱 실패 ({exc})"))
            continue

        ids = extract_ids_from_json(jf.name, raw)
        stem = jf.stem
        if stem in id_map:
            id_map[stem].update(ids)
        id_map["all"].update(ids)

        if stem == "timeline":
            timeline_years.update(extract_years_from_timeline(raw))

        # Validate items
        items: list[dict[str, Any]] = []
        if isinstance(raw, list):
            items = [x for x in raw if isinstance(x, dict)]
        elif isinstance(raw, dict):
            for key in ("events", "people", "places", "scenes", "lineages", "comparisons", "items"):
                if isinstance(raw.get(key), list):
                    items.extend(x for x in raw[key] if isinstance(x, dict))

        for item in items:
            item_id = item.get("id") or item.get("name") or item.get("title") or "?"
            validate_source(item.get("source"), f"{jf.name}[{item_id}]", transcript_bounds, warnings)
            if stem == "people":
                if not item.get("photo"):
                    notices.append(f"people.json[{item_id}]: photo 없음(null) — 이니셜 원 표시")
                elif item.get("photo_checked") is False:
                    notices.append(f"people.json[{item_id}]: photo_checked=false (검수 대기)")

    return id_map, timeline_years


def is_qa_page(text: str) -> bool:
    """Detect whether a PDF page is a Q/A / self-check / answer-key page."""
    head = text[:260]
    markers = (
        "스스로 확인", "확인 문제", "예상 문제", "예상문제",
        "약술형 채점", "서술형 채점", "서술형 예상", "실전 예상 약술형",
        "모범 답안", "모범답안", "채점 키워드", "정답 · 해설", "정답·해설", "OX 퀴즈",
    )
    if any(m in head for m in markers):
        return True
    if re.search(r"(?:^|\n)\s*[QA]\s+(?:기말|약술형|서술형|예상|채점)", head):
        return True
    if re.search(r"(?:^|\n)\s*Q\d+[.:]", head):
        return True
    return False


def is_qa_card(card: Any) -> bool:
    """Detect whether a .card element is a Q/A, quiz, or recap card rather than a topic card."""
    classes = set(card.get("class") or [])
    if classes & {"qa", "quiz", "exam", "recap", "checklist", "qa-card"}:
        return True
    ch = card.select_one(".ch, h2, h3")
    if ch:
        title = ch.get_text(" ", strip=True)
        if re.search(r"^문제\s*\d+|확인\s*문제|예상\s*문제|예상문제|정답|해설|OX|자가\s*점검|모범\s*답안|모범답안|채점", title):
            return True
    return False


def check_note(
    course_dir: Path,
    date_dir: Path,
    use_v3: bool,
    id_map: dict[str, set[str]],
    timeline_years: set[int],
    transcript_bounds: dict[str, tuple[int, int]],
    warnings: list[tuple[str, str]],
    check_years: bool = False,
) -> tuple[bool, int]:
    """Check one date directory's HTML and PDF; returns (checked_ok, viz_count)."""
    suffix = "_v3" if use_v3 else "_v2"
    html_path = date_dir / f"{date_dir.name}_학습노트{suffix}.html"
    pdf_path = date_dir / f"{date_dir.name}_학습노트{suffix}.pdf"
    if not html_path.exists():
        return False, 0

    tag = f"{date_dir.name}"
    html = html_path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")

    # 1. PDF char limit check
    if pdf_path.exists() and fitz is not None:
        try:
            doc = fitz.open(pdf_path)
            for idx, page in enumerate(doc, start=1):
                txt = page.get_text("text")
                if is_qa_page(txt):
                    continue
                char_count = len(re.sub(r"\s+", " ", txt).strip())
                if char_count > MAX_PAGE_CHARS:
                    warnings.append(
                        ("글자수 초과", f"{tag} p.{idx}: {char_count}자 (> {MAX_PAGE_CHARS}자)")
                    )
            doc.close()
        except Exception as exc:
            warnings.append(("글자수 초과", f"{tag}: PDF 읽기 실패 ({exc})"))

    # 2. Topic card visual component check
    for idx, card in enumerate(soup.select(".card"), start=1):
        if is_qa_card(card):
            continue
        has_viz = bool(card.select("script[data-viz], [data-viz], table, svg"))
        if not has_viz:
            ch = card.select_one(".ch, h2, h3")
            label = ch.get_text(" ", strip=True)[:30] if ch else f"card#{idx}"
            warnings.append(("시각 부품 없음", f"{tag} [{label}]"))

    # 3. Body years check (for timeline-enabled courses)
    if check_years:
        body_soup = BeautifulSoup(html, "html.parser")
        for sel in (".meta", ".examline", ".src", ".foot", ".hdr", "header", "script", "style"):
            for el in body_soup.select(sel):
                el.decompose()
        body_text = body_soup.get_text(" ")
        body_text = ISO_DATE_RE.sub(" ", body_text)
        found_years = {int(y) for y in YEAR_RE.findall(body_text)}
        missing_years = sorted(y for y in found_years if y not in timeline_years)
        if missing_years:
            yr_str = ", ".join(str(y) for y in missing_years)
            warnings.append(("연도 누락", f"{tag}: timeline.json 미등록 연도 [{yr_str}]"))

    # 4, 5, 6. Inline <script type="application/json" data-viz="...">
    viz_scripts = soup.select("script[data-viz]")
    for vidx, sc in enumerate(viz_scripts, start=1):
        kind = sc.get("data-viz", "")
        raw_txt = (sc.string or sc.get_text() or "").strip()
        if not raw_txt:
            continue
        try:
            payload = json.loads(raw_txt)
        except Exception as exc:
            warnings.append(("참조 ID 없음", f"{tag} data-viz#{vidx}({kind}): JSON 파싱 실패 ({exc})"))
            continue

        if not isinstance(payload, dict):
            continue

        # Check referenced IDs against course data/*.json
        if payload.get("scene"):
            sid = str(payload["scene"])
            if sid not in id_map["map_scenes"] and sid not in id_map["all"]:
                warnings.append(("참조 ID 없음", f"{tag} data-viz#{vidx}({kind}): scene '{sid}' 없음"))

        ref_checks = [
            ("ids", id_map["all"]),
            ("itemIds", id_map["timeline"] or id_map["all"]),
            ("sceneIds", id_map["map_scenes"] or id_map["all"]),
            ("event_ids", id_map["timeline"] or id_map["all"]),
            ("people_ids", id_map["people"] or id_map["all"]),
            ("person_ids", id_map["people"] or id_map["all"]),
            ("place_ids", id_map["places"] or id_map["all"]),
        ]
        for key, pool in ref_checks:
            vals = payload.get(key)
            if isinstance(vals, list):
                for rid in vals:
                    if str(rid) not in pool and str(rid) not in id_map["all"]:
                        warnings.append(("참조 ID 없음", f"{tag} data-viz#{vidx}({kind}): {key} '{rid}' 없음"))

        # In map/people/timeline inline refs, also allow payload["people"]=[id,...] or payload["events"]=[id,...]
        for key, pool in (("people", id_map["people"]), ("events", id_map["timeline"]), ("places", id_map["places"])):
            vals = payload.get(key)
            if isinstance(vals, list):
                for entry in vals:
                    if isinstance(entry, str) and entry not in pool and entry not in id_map["all"]:
                        warnings.append(("참조 ID 없음", f"{tag} data-viz#{vidx}({kind}): {key} '{entry}' 없음"))

        # Check inline item sources when inline objects are defined
        block_src = payload.get("source")
        if block_src is not None:
            validate_source(block_src, f"{tag} data-viz#{vidx}({kind})", transcript_bounds, warnings)
        for key in ("events", "people", "places", "items", "nodes", "scenes"):
            vals = payload.get(key)
            if isinstance(vals, list):
                for idx_i, item in enumerate(vals):
                    if isinstance(item, dict):
                        item_src = item.get("source") or block_src
                        item_label = f"{tag} data-viz#{vidx}({kind}).{key}[{idx_i}]"
                        validate_source(item_src, item_label, transcript_bounds, warnings)

    return True, len(viz_scripts)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or any(a in ("-h", "--help") for a in argv[1:]):
        print(__doc__)
        return 0 if len(argv) >= 2 else 2

    use_v3 = "--v3" in argv[2:]
    check_years = "--years-in-timeline" in argv[2:]
    date_filters = [a for a in argv[2:] if not a.startswith("--")]

    course_dir = Path(argv[1]).resolve()
    if not course_dir.is_dir():
        print(f"과목 폴더 없음: {course_dir}")
        return 2

    transcript_bounds = load_transcript_bounds(course_dir)
    data_warnings: list[tuple[str, str]] = []
    notices: list[str] = []
    id_map, timeline_years = load_course_data(course_dir, transcript_bounds, data_warnings, notices)

    if date_filters:
        date_dirs = [course_dir / d for d in date_filters if (course_dir / d).is_dir()]
    else:
        date_dirs = sorted(
            p for p in course_dir.iterdir()
            if p.is_dir() and DATE_DIR_RE.match(p.name)
        )

    note_warnings: list[tuple[str, str]] = []
    checked_notes = 0
    total_viz = 0
    for ddir in date_dirs:
        ok, vcnt = check_note(
            course_dir, ddir, use_v3, id_map, timeline_years, transcript_bounds, note_warnings, check_years
        )
        if ok:
            checked_notes += 1
            total_viz += vcnt

    all_warnings = data_warnings + note_warnings
    print(f"=== 시각/데이터 점검: {course_dir.name} ({'v3' if use_v3 else 'v2'}) ===")
    print(f"점검 노트: {checked_notes}개 | data-viz 블록: {total_viz}개 | 전사 파일: {len(transcript_bounds)}개")
    if data_warnings:
        print(f"[데이터 무결성 경고: {len(data_warnings)}건]")
        for kind, msg in data_warnings:
            print(f"  [{kind}] {msg}")
    else:
        print("[데이터 무결성 경고: 0건]")

    if note_warnings:
        by_kind: dict[str, list[str]] = {}
        for kind, msg in note_warnings:
            by_kind.setdefault(kind, []).append(msg)
        print(f"[노트 경고: {len(note_warnings)}건]")
        for kind, msgs in by_kind.items():
            print(f"  * {kind} ({len(msgs)}건):")
            for m in msgs:
                print(f"    - {m}")
    else:
        print("[노트 경고: 0건]")

    if notices:
        print(f"[참고: 사진 미확인/미확보 {len(notices)}건]")
        for n in notices[:15]:
            print(f"  [참고] {n}")
        if len(notices) > 15:
            print(f"  ... 외 {len(notices) - 15}건")

    return 1 if all_warnings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
