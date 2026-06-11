#!/usr/bin/env python3
"""Render an Android impact report JSON payload to a standalone HTML file."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any


RISK_CLASS = {
    "HIGH": "risk-high",
    "MEDIUM": "risk-medium",
    "LOW": "risk-low",
}

RISK_LABEL = {
    "HIGH": "높음",
    "MEDIUM": "중간",
    "LOW": "낮음",
}

REPORT_SECTIONS = [
    ("overview", "한눈에 보기"),
    ("comparison-basis", "비교 기준"),
    ("summary", "요약"),
    ("changed-areas", "계층별 변경 영역"),
    ("impact-matrix", "영향도 매트릭스"),
    ("forced-high", "강제 HIGH 판단"),
    ("user-scenarios", "사용자 시나리오 영향"),
    ("data-flow", "데이터 흐름 / 계약 영향"),
    ("regression-risks", "회귀 위험"),
    ("qa-checklist", "QA 체크리스트"),
    ("unknowns", "미확인 / 후속 확인"),
    ("pr-notes", "PR 메모 제안"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render an Android impact report.")
    parser.add_argument("--input", required=True, help="Path to report JSON")
    parser.add_argument("--output", required=True, help="Path to output HTML")
    return parser.parse_args()


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def render_list(items: Any, empty: str = "없음") -> str:
    values = as_list(items)
    if not values:
        return f"<p class=\"empty\">{esc(empty)}</p>"
    body = "".join(f"<li>{esc(item)}</li>" for item in values)
    return f"<ul>{body}</ul>"


def render_changed_areas(items: Any) -> str:
    values = as_list(items)
    if not values:
        return "<p class=\"empty\">변경 영역 정보가 없습니다.</p>"
    cards: list[str] = []
    for item in values:
        if not isinstance(item, dict):
            cards.append(f"<article class=\"card\"><p>{esc(item)}</p></article>")
            continue
        files = render_list(item.get("files"), empty="파일 정보 없음")
        cards.append(
            "<article class=\"card\">"
            f"<h3>{esc(item.get('layer', 'Unclassified'))}</h3>"
            f"<p>{esc(item.get('summary', ''))}</p>"
            f"{files}"
            "</article>"
        )
    return "<div class=\"card-grid\">" + "".join(cards) + "</div>"


def render_impact_matrix(items: Any) -> str:
    values = as_list(items)
    if not values:
        return "<p class=\"empty\">영향도 항목이 없습니다.</p>"

    rows: list[str] = []
    for item in values:
        if not isinstance(item, dict):
            rows.append(
                "<tr>"
                "<td>Unclassified</td>"
                "<td><span class=\"pill risk-medium\">MEDIUM</span></td>"
                f"<td>{esc(item)}</td>"
                "<td></td>"
                "<td></td>"
                "</tr>"
            )
            continue
        risk = str(item.get("risk", "MEDIUM")).upper()
        risk_class = RISK_CLASS.get(risk, "risk-medium")
        evidence = "<br>".join(esc(value) for value in as_list(item.get("evidence")))
        qa = "<br>".join(esc(value) for value in as_list(item.get("qa")))
        rows.append(
            "<tr>"
            f"<td>{esc(item.get('area', 'Unclassified'))}</td>"
            f"<td><span class=\"pill {risk_class}\">{esc(RISK_LABEL.get(risk, risk))}</span></td>"
            f"<td>{esc(item.get('reason', ''))}</td>"
            f"<td>{evidence}</td>"
            f"<td>{qa}</td>"
            "</tr>"
        )
    return (
        "<div class=\"table-wrap\"><table>"
        "<thead><tr>"
        "<th>영역</th><th>위험도</th><th>근거</th><th>코드 근거</th><th>QA</th>"
        "</tr></thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def count_risks(items: Any) -> dict[str, int]:
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for item in as_list(items):
        if not isinstance(item, dict):
            counts["MEDIUM"] += 1
            continue
        risk = str(item.get("risk", "MEDIUM")).upper()
        if risk not in counts:
            risk = "MEDIUM"
        counts[risk] += 1
    return counts


def render_metric(label: str, value: int, css_class: str = "") -> str:
    class_attr = f" metric-{css_class}" if css_class else ""
    return (
        f"<div class=\"metric{class_attr}\">"
        f"<span class=\"metric-value\">{esc(value)}</span>"
        f"<span class=\"metric-label\">{esc(label)}</span>"
        "</div>"
    )


def render_overview(data: dict[str, Any]) -> str:
    impact_items = as_list(data.get("impact_matrix"))
    counts = count_risks(impact_items)
    unknown_count = len(as_list(data.get("unknowns")))
    qa_count = len(as_list(data.get("qa_checklist")))
    high_items = [
        item for item in impact_items
        if isinstance(item, dict) and str(item.get("risk", "")).upper() == "HIGH"
    ]

    if high_items:
        focus_items = high_items[:3]
        focus_body = "".join(
            "<li>"
            f"<strong>{esc(item.get('area', 'Unclassified'))}</strong>"
            f"<span>{esc(item.get('reason', ''))}</span>"
            "</li>"
            for item in focus_items
        )
    else:
        focus_body = "<li><strong>HIGH 없음</strong><span>현재 입력 기준으로 강제 HIGH 항목이 없습니다.</span></li>"

    summary_items = as_list(data.get("summary"))
    headline = summary_items[0] if summary_items else "요약 정보가 없습니다."
    next_qa = as_list(data.get("qa_checklist"))[:3]
    qa_body = render_list(next_qa, empty="QA 항목 없음")

    return (
        "<section id=\"overview\" class=\"overview section\">"
        "<div class=\"overview-copy\">"
        "<p class=\"eyebrow\">리뷰어 빠른 확인</p>"
        f"<h2>{esc(headline)}</h2>"
        "<p class=\"lede\">첫 화면은 전체 결론, 위험도 분포, 가장 먼저 확인할 QA 방향을 바로 보여주기 위한 영역입니다.</p>"
        "</div>"
        "<div class=\"metrics\" aria-label=\"위험도 요약\">"
        f"{render_metric('위험 높음', counts['HIGH'], 'high')}"
        f"{render_metric('위험 중간', counts['MEDIUM'], 'medium')}"
        f"{render_metric('위험 낮음', counts['LOW'], 'low')}"
        f"{render_metric('미확인', unknown_count, 'unknown')}"
        f"{render_metric('QA', qa_count)}"
        "</div>"
        "<div class=\"overview-grid\">"
        "<article class=\"focus-panel\">"
        "<h3>우선 확인할 위험</h3>"
        f"<ul class=\"focus-list\">{focus_body}</ul>"
        "</article>"
        "<article class=\"focus-panel\">"
        "<h3>우선 QA</h3>"
        f"{qa_body}"
        "</article>"
        "</div>"
        "</section>"
    )


def render_comparison_basis(data: dict[str, Any]) -> str:
    return (
        "<dl class=\"basis-list\">"
        "<div>"
        "<dt>비교 기준</dt>"
        f"<dd>{esc(data.get('comparison_basis', '확인 필요'))}</dd>"
        "</div>"
        "<div>"
        "<dt>생성 시각</dt>"
        f"<dd>{esc(data.get('generated_at', ''))}</dd>"
        "</div>"
        "</dl>"
    )


def render_toc() -> str:
    links = "".join(
        f"<a class=\"toc-link\" href=\"#{section_id}\">{esc(label)}</a>"
        for section_id, label in REPORT_SECTIONS
    )
    return (
        "<nav class=\"toc\" aria-label=\"리포트 목차\">"
        "<div class=\"toc-title\">목차</div>"
        f"<div class=\"toc-links\">{links}</div>"
        "</nav>"
    )


def render_html(data: dict[str, Any]) -> str:
    title = data.get("title", "Android 영향도 리포트")
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <style>
    :root {{
      --bg: #f5f4ed;
      --panel: #faf9f5;
      --surface: #ffffff;
      --text: #141413;
      --muted: #5e5d59;
      --faint: #87867f;
      --border: #e8e6dc;
      --border-strong: #d1cfc5;
      --high-bg: #fff0ed;
      --high-text: #9f1d17;
      --med-bg: #fff7d7;
      --med-text: #715000;
      --low-bg: #eaf4ee;
      --low-text: #1f6f43;
      --accent: #c96442;
      --accent-soft: #f3d7cc;
    }}
    * {{ box-sizing: border-box; }}
    html {{
      scroll-behavior: smooth;
    }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: "Hahmlet", "Apple SD Gothic Neo", "Noto Serif KR", Georgia, serif;
      line-height: 1.68;
    }}
    header {{
      padding: 36px 40px 28px;
      background: var(--panel);
      border-bottom: 1px solid var(--border);
    }}
    main {{ max-width: 1120px; margin: 0 auto; padding: 28px 24px 56px; }}
    h1 {{ margin: 0 0 8px; font-size: 34px; line-height: 1.2; font-weight: 650; }}
    h2 {{ margin: 0 0 14px; font-size: 22px; line-height: 1.35; font-weight: 650; }}
    h3 {{ margin: 0 0 8px; font-size: 16px; font-weight: 700; }}
    p {{ margin: 0 0 12px; }}
    ul {{ margin: 0; padding-left: 22px; }}
    li + li {{ margin-top: 5px; }}
    .meta {{ color: var(--muted); font-size: 14px; }}
    .section {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px;
      margin-top: 18px;
      scroll-margin-top: 16px;
    }}
    .overview {{
      padding: 24px;
      border-color: var(--border-strong);
      background: linear-gradient(180deg, #fffdf8 0%, var(--panel) 100%);
    }}
    .overview-copy {{
      max-width: 820px;
    }}
    .eyebrow {{
      margin-bottom: 6px;
      color: var(--accent);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}
    .lede {{
      color: var(--muted);
      font-size: 16px;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
      gap: 10px;
      margin-top: 20px;
    }}
    .metric {{
      min-height: 84px;
      padding: 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: var(--surface);
    }}
    .metric-high {{ background: var(--high-bg); color: var(--high-text); border-color: #f1c4bf; }}
    .metric-medium {{ background: var(--med-bg); color: var(--med-text); border-color: #ead99a; }}
    .metric-low {{ background: var(--low-bg); color: var(--low-text); border-color: #b9dfc5; }}
    .metric-unknown {{ border-color: var(--accent-soft); }}
    .metric-value {{
      display: block;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 30px;
      font-weight: 800;
      line-height: 1;
    }}
    .metric-label {{
      display: block;
      margin-top: 8px;
      color: inherit;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 13px;
      font-weight: 700;
    }}
    .overview-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 12px;
      margin-top: 14px;
    }}
    .focus-panel {{
      border-left: 3px solid var(--accent);
      border-radius: 10px;
      padding: 16px;
      background: var(--surface);
    }}
    .focus-list {{
      list-style: none;
      padding-left: 0;
    }}
    .focus-list li {{
      display: grid;
      gap: 3px;
    }}
    .focus-list span {{
      color: var(--muted);
      font-size: 14px;
    }}
    .toc {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 20px;
    }}
    .toc-title {{
      margin-bottom: 12px;
      font-size: 18px;
      font-weight: 700;
    }}
    .toc-links {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 8px;
    }}
    .toc-link {{
      display: block;
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      color: var(--accent);
      text-decoration: none;
      background: var(--surface);
      font-size: 14px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    .toc-link:hover {{
      border-color: var(--accent);
      background: #fff7f2;
    }}
    .card-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 12px;
    }}
    .card {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      background: var(--surface);
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 860px; }}
    th, td {{
      border-bottom: 1px solid var(--border);
      padding: 10px;
      text-align: left;
      vertical-align: top;
      font-size: 14px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    th {{ color: var(--muted); font-weight: 650; background: #fffdf8; }}
    .pill {{
      display: inline-block;
      min-width: 72px;
      text-align: center;
      padding: 3px 8px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
    }}
    .risk-high {{ background: var(--high-bg); color: var(--high-text); }}
    .risk-medium {{ background: var(--med-bg); color: var(--med-text); }}
    .risk-low {{ background: var(--low-bg); color: var(--low-text); }}
    .empty {{ color: var(--muted); }}
    .basis-list {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 12px;
      margin: 0;
    }}
    .basis-list div {{
      padding: 14px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface);
    }}
    .basis-list dt {{
      margin-bottom: 6px;
      color: var(--faint);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
    }}
    .basis-list dd {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 15px;
    }}
  </style>
</head>
<body>
  <header>
    <h1>{esc(title)}</h1>
    <div class="meta">기준: {esc(data.get('comparison_basis', '확인 필요'))}</div>
    <div class="meta">생성: {esc(data.get('generated_at', ''))}</div>
  </header>
  <main>
    {render_overview(data)}
    {render_toc()}
    <section id="comparison-basis" class="section">
      <h2>비교 기준</h2>
      {render_comparison_basis(data)}
    </section>
    <section id="summary" class="section">
      <h2>요약</h2>
      {render_list(data.get('summary'))}
    </section>
    <section id="changed-areas" class="section">
      <h2>계층별 변경 영역</h2>
      {render_changed_areas(data.get('changed_areas'))}
    </section>
    <section id="impact-matrix" class="section">
      <h2>영향도 매트릭스</h2>
      {render_impact_matrix(data.get('impact_matrix'))}
    </section>
    <section id="forced-high" class="section">
      <h2>강제 HIGH 판단</h2>
      {render_list(data.get('forced_high_decisions'))}
    </section>
    <section id="user-scenarios" class="section">
      <h2>사용자 시나리오 영향</h2>
      {render_list(data.get('user_scenarios'))}
    </section>
    <section id="data-flow" class="section">
      <h2>데이터 흐름 / 계약 영향</h2>
      {render_list(data.get('data_flow_impacts'))}
    </section>
    <section id="regression-risks" class="section">
      <h2>회귀 위험</h2>
      {render_list(data.get('regression_risks'))}
    </section>
    <section id="qa-checklist" class="section">
      <h2>QA 체크리스트</h2>
      {render_list(data.get('qa_checklist'))}
    </section>
    <section id="unknowns" class="section">
      <h2>미확인 / 후속 확인</h2>
      {render_list(data.get('unknowns'))}
    </section>
    <section id="pr-notes" class="section">
      <h2>PR 메모 제안</h2>
      {render_list(data.get('suggested_pr_notes'))}
    </section>
  </main>
</body>
</html>
"""


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()
    data = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("input JSON must contain an object")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html(data), encoding="utf-8")
    print(output_path)


if __name__ == "__main__":
    main()
