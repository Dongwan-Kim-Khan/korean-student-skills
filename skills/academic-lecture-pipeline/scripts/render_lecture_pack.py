#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal Academic Lecture Pack Renderer & Merger
Converts markdown lecture packs into high-resolution publication-quality A4 PDFs
with Mermaid vector diagrams, Chart.js visualizations, and 2-column annotation tables.
Optionally merges multiple lecture packs into a master PDF with PDF bookmarks (TOC).
"""

import sys
import os
import re
import html
import argparse
import glob
from pathlib import Path

# Force UTF-8 on Windows stdout
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

HTML_SHELL = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title><!-- TITLE --></title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<!-- KATEX_ASSETS -->

<style>
  @page {
    size: A4;
    margin: 16mm 14mm 18mm 14mm;
    @bottom-right {
      content: counter(page);
      font-size: 8.5pt;
      font-family: 'Malgun Gothic', '맑은 고딕', sans-serif;
      color: #64748b;
    }
  }

  *, *:before, *:after {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  body, p, h1, h2, h3, h4, h5, h6, table, th, td, ul, ol, li, blockquote, div, span, code, pre {
    font-family: 'Pretendard', 'Malgun Gothic', '맑은 고딕', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    text-align: left !important;
  }

  body {
    color: #1e293b;
    line-height: 1.65;
    font-size: 9.2pt;
    background-color: #ffffff;
    margin: 0;
    padding: 0;
    text-align: left !important;
  }

  .doc-banner {
    background: #1e3a8a;
    color: #ffffff;
    padding: 14px 18px;
    border-radius: 6px;
    margin-bottom: 16px;
    border: 1px solid #172554;
    text-align: left !important;
  }
  .doc-banner .course-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.2);
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 600;
    margin-bottom: 6px;
    color: #ffffff;
    text-align: left !important;
  }
  .doc-banner h1 {
    margin: 0 0 6px 0;
    font-size: 14pt;
    font-weight: 700;
    color: #ffffff;
    border: none;
    padding: 0;
    text-align: left !important;
  }
  .doc-banner .meta-info {
    font-size: 8.2pt;
    color: #e2e8f0;
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    text-align: left !important;
  }

  h1 {
    color: #0f172a;
    font-size: 13.5pt;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 10px;
    padding-bottom: 6px;
    border-bottom: 2px solid #2563eb;
    page-break-after: avoid;
    break-after: avoid;
    text-align: left !important;
  }

  /* Each major topic starts on a fresh page */
  h2 {
    color: #1e3a8a;
    font-size: 11.2pt;
    font-weight: 700;
    margin-top: 0;
    margin-bottom: 10px;
    padding-left: 8px;
    padding-top: 4px;
    border-left: 4px solid #2563eb;
    page-break-before: always;
    break-before: page;
    page-break-after: avoid;
    break-after: avoid;
    text-align: left !important;
  }

  /* First topic right after banner remains on page 1 */
  .doc-banner + h2,
  h2:first-of-type,
  .first-topic {
    page-break-before: avoid !important;
    break-before: avoid !important;
    margin-top: 10px !important;
  }

  h3 {
    color: #0369a1;
    font-size: 9.8pt;
    font-weight: 600;
    margin-top: 12px;
    margin-bottom: 6px;
    page-break-after: avoid;
    break-after: avoid;
    text-align: left !important;
  }
  p {
    margin-top: 0;
    margin-bottom: 8px;
    font-size: 9.2pt;
    text-align: left !important;
  }
  strong {
    color: #0f172a;
    font-weight: 700;
  }

  ul, ol {
    margin-top: 3px;
    margin-bottom: 10px;
    padding-left: 18px;
    text-align: left !important;
  }
  li {
    margin-bottom: 3px;
    text-align: left !important;
  }

  /* Blockquote Frame */
  blockquote {
    margin: 12px 0;
    padding: 10px 14px;
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #3b82f6;
    border-radius: 6px;
    text-align: left !important;
    page-break-inside: avoid;
  }
  blockquote p {
    margin: 0 0 4px 0;
    color: #334155;
    text-align: left !important;
  }
  blockquote p:last-child {
    margin-bottom: 0;
  }

  /* Structured Tables */
  table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    margin: 12px 0;
    font-size: 8.5pt;
    page-break-inside: auto;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    overflow: hidden;
    background-color: #ffffff;
    text-align: left !important;
    word-break: keep-all;
  }
  tr {
    page-break-inside: avoid;
  }
  th {
    background-color: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
    padding: 8px 10px;
    text-align: left !important;
    border-bottom: 2px solid #cbd5e1;
    border-right: 1px solid #e2e8f0;
    font-size: 8.8pt;
    word-break: keep-all;
  }
  th:last-child {
    border-right: none;
  }
  td {
    padding: 8px 10px;
    border-bottom: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    vertical-align: top;
    line-height: 1.55;
    text-align: left !important;
    word-break: keep-all;
  }
  td:last-child {
    border-right: none;
  }
  tr:last-child td {
    border-bottom: none;
  }

  /* 2-Column Comparison Table */
  table.two-col th:nth-child(1), table.two-col td:nth-child(1) {
    width: 44%;
    background-color: #f8fafc;
  }
  table.two-col th:nth-child(2), table.two-col td:nth-child(2) {
    width: 56%;
    background-color: #ffffff;
  }

  /* Multi-column Policy / Matrix Tables */
  table.policy-table {
    table-layout: fixed;
    width: 100%;
    word-break: keep-all;
  }
  table.policy-table th, table.policy-table td {
    font-size: 8.2pt;
    padding: 7px 8px;
    line-height: 1.45;
    word-break: keep-all;
  }

  /* Distinctive Annotation Badges */
  .tag-lecture {
    display: inline-block;
    background-color: #e0f2fe;
    color: #0369a1;
    border: 1px solid #bae6fd;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 700;
    margin-bottom: 4px;
    text-align: left !important;
  }
  .tag-emphasis {
    display: inline-block;
    background-color: #fef3c7;
    color: #b45309;
    border: 1px solid #fde68a;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 700;
    margin-bottom: 4px;
    text-align: left !important;
  }
  .tag-exam {
    display: inline-block;
    background-color: #fce7f3;
    color: #be185d;
    border: 1px solid #fbcfe8;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 700;
    margin-bottom: 4px;
    text-align: left !important;
  }
  .tag-skip {
    display: inline-block;
    background-color: #fee2e2;
    color: #b91c1c;
    border: 1px solid #fca5a5;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 700;
    margin-bottom: 4px;
    text-align: left !important;
  }

  /* Callouts */
  .callout {
    margin: 12px 0;
    padding: 10px 14px;
    border-radius: 6px;
    border: 1px solid #cbd5e1;
    border-left: 4px solid;
    page-break-inside: avoid;
    text-align: left !important;
  }
  .callout-header {
    font-weight: 700;
    font-size: 8.8pt;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
    text-align: left !important;
  }
  .callout-body {
    font-size: 8.5pt;
    text-align: left !important;
  }
  .callout-body p {
    margin: 0 0 4px 0;
    text-align: left !important;
  }
  .callout-body p:last-child {
    margin-bottom: 0;
  }
  .callout-important {
    background-color: #eff6ff;
    border-color: #bfdbfe;
    border-left-color: #2563eb;
    color: #1e3a8a;
  }
  .callout-important .callout-header { color: #1d4ed8; }
  .callout-caution {
    background-color: #fef2f2;
    border-color: #fecaca;
    border-left-color: #dc2626;
    color: #991b1b;
  }
  .callout-caution .callout-header { color: #b91c1c; }
  .callout-note {
    background-color: #f0fdf4;
    border-color: #bbf7d0;
    border-left-color: #16a34a;
    color: #166534;
  }
  .callout-note .callout-header { color: #15803d; }
  .callout-tip {
    background-color: #fffbeb;
    border-color: #fde68a;
    border-left-color: #d97706;
    color: #92400e;
  }
  .callout-tip .callout-header { color: #b45309; }

  /* Visual Card Frame */
  .visual-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 12px 14px;
    margin: 14px 0;
    page-break-inside: avoid !important;
    break-inside: avoid !important;
    text-align: left !important;
  }
  .visual-card-title {
    font-size: 9pt;
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 8px;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 4px;
    text-align: left !important;
  }

  .mermaid {
    text-align: center !important;
    background: transparent;
    padding: 8px 0;
    width: 100%;
    overflow: visible;
  }
  .mermaid svg {
    max-width: 100% !important;
    max-height: 580px !important;
    width: auto !important;
    height: auto !important;
    display: block;
    margin: 0 auto;
  }
  .mermaid .node text, .mermaid .node span, .mermaid .node div {
    font-family: 'Pretendard', 'Malgun Gothic', '맑은 고딕', sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    line-height: 1.45 !important;
  }
  .mermaid .edgeLabel, .mermaid .edgeLabel span {
    font-family: 'Pretendard', 'Malgun Gothic', '맑은 고딕', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
    background-color: #ffffff !important;
    padding: 2px 5px !important;
    border-radius: 3px !important;
  }
  .mermaid .cluster text {
    font-family: 'Pretendard', 'Malgun Gothic', '맑은 고딕', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    fill: #1e3a8a !important;
  }

  /* Stat Grid Component */
  .stat-grid {
    display: flex;
    gap: 10px;
    margin: 14px 0;
    page-break-inside: avoid !important;
    break-inside: avoid !important;
    text-align: left !important;
  }
  .stat-card {
    flex: 1;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #2563eb;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: center !important;
  }
  .stat-value {
    font-size: 12.5pt;
    font-weight: 800;
    color: #1e3a8a;
    margin-bottom: 3px;
  }
  .stat-label {
    font-size: 8pt;
    font-weight: 600;
    color: #475569;
    line-height: 1.35;
  }

  /* Concept Grid Component */
  .concept-grid {
    display: flex;
    gap: 10px;
    margin: 14px 0;
    page-break-inside: avoid !important;
    break-inside: avoid !important;
    text-align: left !important;
  }
  .concept-card {
    flex: 1;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #0369a1;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: left !important;
  }
  .concept-card-title {
    font-size: 8.8pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 6px;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 4px;
    text-align: left !important;
  }
  .concept-card-body {
    font-size: 8pt;
    color: #334155;
    line-height: 1.5;
    text-align: left !important;
  }
  .concept-card-body ul {
    margin: 0;
    padding-left: 14px;
  }
  .concept-card-body li {
    margin-bottom: 3px;
  }

  /* Formula Box */
  .formula-box {
    background: #f8fafc;
    border: 1.5px solid #cbd5e1;
    border-left: 5px solid #2563eb;
    border-radius: 6px;
    padding: 12px 18px;
    margin: 14px 0;
    page-break-inside: avoid;
    text-align: left !important;
  }
  .formula-box .formula-title {
    font-size: 8.8pt;
    font-weight: 700;
    color: #475569;
    margin-bottom: 6px;
  }
  .formula-box .formula-content {
    font-size: 11.5pt;
    font-weight: 700;
    color: #1e3a8a;
    text-align: center !important;
    padding: 4px 0;
    letter-spacing: 0.3px;
  }
  .formula-box .formula-desc {
    font-size: 8.5pt;
    color: #475569;
    margin-top: 6px;
    line-height: 1.55;
  }

  .katex-display {
    margin: 10px 0 !important;
    text-align: center !important;
  }
  .katex {
    font-size: 1.08em !important;
    text-rendering: auto;
  }

  /* Horizontal Chronological Timeline Component */
  .timeline-container {
    margin: 16px 0;
    padding: 14px 16px;
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    page-break-inside: avoid;
    text-align: left !important;
  }
  .timeline-header {
    font-size: 10pt;
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 12px;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 4px;
    text-align: left !important;
  }
  .timeline-track {
    position: relative;
    padding-top: 24px;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    text-align: left !important;
  }
  .timeline-track::before {
    content: '';
    position: absolute;
    top: 9px;
    left: 10px;
    right: 10px;
    height: 3px;
    background: #2563eb;
    z-index: 1;
  }
  .timeline-node {
    position: relative;
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    z-index: 2;
    text-align: left !important;
  }
  .timeline-pin {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background-color: #ffffff;
    border: 3px solid #2563eb;
    margin-bottom: 4px;
    margin-left: 6px;
  }
  .timeline-year {
    font-size: 8pt;
    font-weight: 700;
    color: #1e3a8a;
    background: #e0f2fe;
    padding: 1px 5px;
    border-radius: 3px;
    border: 1px solid #bae6fd;
    margin-bottom: 4px;
    display: inline-block;
    text-align: left !important;
  }
  .timeline-stalk {
    width: 2px;
    height: 10px;
    background: #93c5fd;
    margin-left: 14px;
    margin-bottom: 4px;
  }
  .timeline-card {
    width: 100%;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #2563eb;
    border-radius: 4px;
    padding: 6px 8px;
    font-size: 7.8pt;
    line-height: 1.45;
    color: #334155;
    box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    text-align: left !important;
  }
  .timeline-card-title {
    font-weight: 700;
    color: #0f172a;
    font-size: 8.2pt;
    margin-bottom: 3px;
    text-align: left !important;
  }
  .timeline-card-desc {
    color: #475569;
    font-size: 7.5pt;
    line-height: 1.4;
    text-align: left !important;
  }

  .doc-footer {
    margin-top: 20px;
    padding-top: 10px;
    border-top: 1px solid #e2e8f0;
    font-size: 7.5pt;
    color: #94a3b8;
    text-align: left !important;
  }

  hr {
    border: 0;
    height: 1px;
    background: #e2e8f0;
    margin: 14px 0;
  }

  code, pre {
    font-family: 'Pretendard', 'Malgun Gothic', '맑은 고딕', sans-serif !important;
    text-align: left !important;
  }

  code {
    background-color: #f1f5f9;
    padding: 1.5px 5px;
    border-radius: 4px;
    font-size: 8.8pt;
    color: #0f172a;
    border: 1px solid #e2e8f0;
  }

  pre {
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 8.8pt;
    line-height: 1.5;
    overflow-x: auto;
    page-break-inside: avoid;
  }

  pre code {
    background-color: transparent;
    padding: 0;
    border: none;
    font-size: inherit;
    color: inherit;
  }
</style>
</head>
<body>

<!-- CONTENT -->

<script>
  mermaid.initialize({
    startOnLoad: true,
    theme: 'neutral',
    flowchart: { useMaxWidth: false, htmlLabels: true, curve: 'basis' },
    themeVariables: {
      fontFamily: "'Pretendard', 'Malgun Gothic', '맑은 고딕', sans-serif",
      fontSize: '15px',
      primaryColor: '#eff6ff',
      primaryBorderColor: '#3b82f6',
      primaryTextColor: '#1e3a8a',
      lineColor: '#2563eb',
      secondaryColor: '#fef3c7',
      tertiaryColor: '#f0fdf4'
    }
  });

  <!-- CUSTOM_JS -->
</script>

</body>
</html>
"""

def parse_markdown_to_html(md_path, course_name="대학 전공 강의"):
    import markdown
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    title_m = re.search(r'^#\s+(.+)$', md_text, re.MULTILINE)
    doc_title = title_m.group(1).strip() if title_m else "강의 완벽학습팩"

    # Remove title
    md_text = re.sub(r'^#\s+.+$', '', md_text, count=1, flags=re.MULTILINE)

    def alert_repl(m):
        alert_type = m.group(1).upper()
        content = m.group(2).strip()
        titles = {
            'IMPORTANT': ('callout-important', '[핵심 분석]'),
            'NOTE': ('callout-note', '[배경 및 맥락]'),
            'CAUTION': ('callout-caution', '[시험 및 감점 주의사항]'),
            'TIP': ('callout-tip', '[실전 팁]')
        }
        cls, ttl = titles.get(alert_type, ('callout-important', '[안내]'))
        parsed_content = markdown.markdown(content, extensions=['tables'])
        return f'<div class="callout {cls}"><div class="callout-header">{ttl}</div><div class="callout-body">{parsed_content}</div></div>'

    md_text = re.sub(r'>\s*\[!(IMPORTANT|NOTE|CAUTION|TIP)\]\s*([\s\S]*?)(?=\n\n|\n[^\s>]|\Z)', alert_repl, md_text)

    math_placeholders = []
    def save_math(m):
        idx = len(math_placeholders)
        math_placeholders.append(m.group(0))
        return f"@@MATH_PLACEHOLDER_{idx}@@"

    # Protect display math ($$...$$) first, then inline math ($...$)
    md_text = re.sub(r'\$\$[\s\S]*?\$\$', save_math, md_text)
    md_text = re.sub(r'(?<!\\)\$([^\$\n]+?)(?<!\\)\$', save_math, md_text)

    html_body = markdown.markdown(md_text, extensions=['tables', 'fenced_code', 'toc', 'nl2br'])

    # Restore math placeholders
    for idx, raw_math in enumerate(math_placeholders):
        html_body = html_body.replace(f"@@MATH_PLACEHOLDER_{idx}@@", raw_math)

    def mermaid_repl(m):
        raw_code = html.unescape(m.group(1)).strip()
        return f'<div class="visual-card"><div class="visual-card-title">[핵심 인과 다이어그램]</div><div class="mermaid">{raw_code}</div></div>'

    html_body = re.sub(r'<pre><code class="language-mermaid">([\s\S]*?)</code></pre>', mermaid_repl, html_body)

    def table_tag_repl(m):
        tbl = m.group(0)
        first_tr = re.search(r'<tr>([\s\S]*?)</tr>', tbl)
        if first_tr:
            th_matches = re.findall(r'<th\b', first_tr.group(1))
            if len(th_matches) == 2:
                return tbl.replace('<table>', '<table class="two-col">', 1)
        return tbl

    html_body = re.sub(r'<table>[\s\S]*?</table>', table_tag_repl, html_body)

    # Date extraction
    date_str = ""
    for part in doc_title.split():
        if re.match(r'^\d{2}\.\d{2}$', part):
            date_str = part
            break

    banner = f"""
    <div class="doc-banner">
        <span class="course-badge">{course_name} | 완벽학습팩</span>
        <h1>{doc_title}</h1>
        <div class="meta-info">
            <span>강의일자: {date_str or '수업일'}</span>
            <span>자료구분: 단일 완성형 마스터 학습팩</span>
            <span>평가대비: 학기말 주관식 약술형/논술형 완벽 대비</span>
        </div>
    </div>
    """

    final_content = banner + html_body + f"""
    <div class="doc-footer">
        {course_name} | 전주기 오케스트레이션 완벽학습팩 | Created for Academic Excellence
    </div>
    """

    res = HTML_SHELL.replace('<!-- TITLE -->', doc_title)
    res = res.replace('<!-- CONTENT -->', final_content)

    katex_assets = ""
    katex_js = ""
    if math_placeholders:
        katex_assets = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js"></script>
"""
        katex_js = """
  document.addEventListener("DOMContentLoaded", function() {
    if (typeof renderMathInElement !== 'undefined') {
      renderMathInElement(document.body, {
        delimiters: [
          {left: '$$', right: '$$', display: true},
          {left: '$', right: '$', display: false},
          {left: '\\(', right: '\\)', display: false},
          {left: '\\[', right: '\\]', display: true}
        ],
        ignoredClasses: ["katex-ignore", "mermaid"],
        strict: false,
        throwOnError: false
      });
    }
  });
"""
    res = res.replace('<!-- KATEX_ASSETS -->', katex_assets)
    res = res.replace('<!-- CUSTOM_JS -->', katex_js)
    return res, doc_title

def render_pdf(html_path, pdf_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{os.path.abspath(html_path)}")
        try:
            page.wait_for_selector(".mermaid svg", timeout=5000)
        except Exception:
            pass
        try:
            page.wait_for_selector(".katex", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(1500)

        page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"}
        )
        page.close()
        browser.close()

def merge_pdfs(pdf_items, output_merged_path):
    import fitz
    doc = fitz.open()
    toc = []
    current_page = 1
    for item in pdf_items:
        sub_doc = fitz.open(item["pdf"])
        p_count = len(sub_doc)
        doc.insert_pdf(sub_doc)
        toc.append([1, item["title"], current_page])
        current_page += p_count
        sub_doc.close()
    doc.set_toc(toc)
    doc.save(output_merged_path)
    doc.close()
    print(f"\n[MERGE COMPLETE] Master PDF generated: {output_merged_path} ({len(toc)} sections, {current_page-1} pages)")

def main():
    parser = argparse.ArgumentParser(description="Universal Academic Lecture Pack Renderer & Merger")
    parser.add_argument("--input", "-i", help="Path to single markdown lecture pack")
    parser.add_argument("--output", "-o", help="Path to output PDF")
    parser.add_argument("--batch", "-b", help="Subject directory to scan and render all lecture packs")
    parser.add_argument("--merge", "-m", help="Path for merged master PDF")
    parser.add_argument("--course-title", "-c", default="대학 전공 강의", help="Course Title for header banner")
    args = parser.parse_args()

    if args.input:
        in_path = os.path.abspath(args.input)
        out_path = os.path.abspath(args.output) if args.output else in_path.replace('.md', '.pdf')
        print(f"Rendering single pack: {in_path} -> {out_path}...")
        rendered_html, title = parse_markdown_to_html(in_path, args.course_title)
        temp_html = in_path.replace('.md', '_temp.html')
        with open(temp_html, 'w', encoding='utf-8') as f:
            f.write(rendered_html)
        render_pdf(temp_html, out_path)
        if os.path.exists(temp_html):
            os.remove(temp_html)
        print(f"Successfully generated: {out_path} ({os.path.getsize(out_path):,} bytes)")

    elif args.batch:
        target_dir = os.path.abspath(args.batch)
        print(f"Scanning directory for lecture packs: {target_dir}...")
        pattern = os.path.join(target_dir, "**", "*_강의_완벽학습팩.md")
        md_files = sorted(glob.glob(pattern, recursive=True))
        if not md_files:
            print("No '*_강의_완벽학습팩.md' files found!")
            return

        rendered_items = []
        for md_f in md_files:
            pdf_f = md_f.replace('.md', '.pdf')
            print(f"Compiling: {os.path.basename(md_f)} -> {os.path.basename(pdf_f)}...")
            rendered_html, title = parse_markdown_to_html(md_f, args.course_title)
            temp_html = md_f.replace('.md', '_temp.html')
            with open(temp_html, 'w', encoding='utf-8') as f:
                f.write(rendered_html)
            render_pdf(temp_html, pdf_f)
            if os.path.exists(temp_html):
                os.remove(temp_html)
            rendered_items.append({"title": title, "pdf": pdf_f})
            print(f"  -> SUCCESS ({os.path.getsize(pdf_f):,} bytes)")

        if args.merge:
            merge_out = os.path.abspath(args.merge)
            merge_pdfs(rendered_items, merge_out)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
