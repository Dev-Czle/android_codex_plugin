---
name: android-impact-html-report
description: Android 변경 영향도, 사용자 시나리오, 회귀 위험, QA 범위를 HTML 리포트로 정리할 때 사용한다.
---

# Android Impact Report

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- 간단한 영향 요약이나 제한된 변경 범위 리포트는 필요한 파일과 시나리오만 확인해 탐색량을 줄인다.
- full impact analysis, 대규모 회귀 위험 분석, QA 범위 산정처럼 사용자가 명시적으로 영향도 분석을 요청한 경우에는 `high` 수준의 검토 강도를 권장한다.
- 자동 모델 전환을 보장하지 않는다. 대신 영향 계층, 사용자 시나리오, 회귀 위험, 검증 범위의 깊이를 요청 범위에 맞춰 제한하거나 확장한다.

## Purpose

Generate an HTML impact analysis report for Android changes.
This skill focuses on "what can be affected by this change" rather than broad
code quality review.

## Report UX Principles

- The first screen must show the conclusion, comparison basis, overall risk
  shape, open unknown count, and the most consequential QA direction.
- Render visible HTML labels in Korean by default: section headings, table
  headers, empty states, and summary callouts should not fall back to English
  unless a user explicitly requests an English report.
- Treat the HTML as a reviewer-facing decision surface, not a raw dump. A
  reviewer should understand the risky areas within 30 seconds.
- Use warm, quiet report styling with restrained emphasis. Visual hierarchy
  should guide scanning; decoration is noise.
- Add visual structure only when it reduces cognitive load: risk counts,
  impact tables, grouped layers, and follow-up callouts are useful; generic
  icons and ornamental cards are not.
- Long reports need navigation. Keep the summary visible first, then use a TOC
  and compact sections so the reader can choose depth.
- Korean and mixed Korean/English text must remain readable: avoid cramped
  line-height, tiny table text, and low-contrast muted labels.

## Default Scope

- Repository:
  Prefer the current working directory when it is an Android checkout.
  If the active directory is not the Android repository, ask the user for the
  repository path before generating the report.
- Output:
  `<repo>/.codex/reports/android-impact-report-<safe-range-or-branch>-<timestamp>.html`
- Do not edit Android source files while producing the report.
- Do not run `./gradlew ...`; list Gradle commands only as suggested user-run
  validation when needed.

## Comparison Argument Rules

Use the user's argument exactly when they provide a branch, tag, commit, or
range.

- Branch or tag argument, such as `origin/develop` or `v1.2.3`:
  compare `<argument>...HEAD` unless the user says otherwise.
- Explicit range, such as `v3.75.0..HEAD`, `HEAD~3..HEAD`, or
  `origin/develop...HEAD`:
  use that range as provided.
- No argument:
  use the current diff base in this order:
  1. working tree changes: `git diff --name-only` and `git diff`
  2. staged changes if useful: `git diff --cached --name-only`
  3. if no local diff exists, ask the user for a branch/tag/range instead of
     inventing a base.

The user owns final PR base selection. Do not overrule a provided base.

## Forced High-Impact Domains

Mark changes as `HIGH` when they touch or plausibly affect any of these domains,
even if the code quality looks fine:

- 결제, 구독, Billing, Paywall, purchase
- 회원가입, 온보딩, 신규 유저 플로우
- 로그인, 인증, 계정, 탈퇴, 세션
- 앱 분석, Analyze, Swing analysis, report generation, score/graph mapping
- 촬영, 녹화, Swing recording
- 카메라, permission, capture pipeline
- 동기화, offline sync, local/server source-of-truth
- 스윙 데이터 저장/삭제
- API/DTO/mapper 계약
- Room DB/entity/migration

When a forced HIGH rule is applied, include the exact reason in the report.

## Risk Heuristics

Use `HIGH` when a change can affect data loss, payment, login, signup,
recording/camera, analysis/report correctness, API/DB contracts, sync state,
or fallback/source-of-truth behavior.

Use `MEDIUM` for ViewModel state/event changes, navigation/deep link changes,
Compose state rendering, mapper/display changes, local cache priority changes,
or shared component behavior.

Use `LOW` for isolated UI style, copy-only changes, logging, private helper
rename, docs, or test-only changes that do not affect runtime behavior.

## Analysis Workflow

1. Identify the comparison range and list it in the report.
2. Collect changed files and summarize them by layer:
   UI, navigation, ViewModel/state, UseCase, Repository, API/DTO/mapper,
   DB/migration, recording/camera, payment/auth/signup, build/config, tests.
3. For each changed area, inspect nearby call sites and consumers enough to
   identify indirect impact.
4. Prioritize user scenarios and regression risk over style advice.
5. Include "영향 없음으로 판단한 영역" only when the code evidence supports it.
6. Mark unknowns clearly when runtime data, backend behavior, or GitHub access
   is required.
7. Render the final report to HTML using the companion script.
8. Before delivering, scan the first viewport and confirm that summary, risk
   counts, high-risk items, unknowns, and QA direction are visible without
   reading the full report.

## Required Report Sections

The HTML report must include these sections. The renderer may display them in
Korean, but keep the JSON keys below unchanged:

- Summary
- Comparison Basis
- Changed Areas by Layer
- Impact Matrix
- Forced High-Impact Decisions
- User Scenario Impact
- Data Flow / Contract Impact
- Regression Risks
- QA Checklist
- Unknowns / Follow-Up
- Suggested PR Notes

## Renderer

Use the companion renderer in this plugin package. Resolve the path relative to
this `SKILL.md` file when possible:

```bash
python3 ../../scripts/render_impact_report.py \
  --input /tmp/android-impact-report.json \
  --output <repo>/.codex/reports/android-impact-report.html
```

The input JSON shape is:

```json
{
  "title": "Android Impact Report",
  "comparison_basis": "origin/develop...HEAD",
  "generated_at": "2026-05-29T00:00:00+09:00",
  "summary": ["..."],
  "changed_areas": [
    {
      "layer": "ViewModel/state",
      "files": ["app/src/..."],
      "summary": "..."
    }
  ],
  "impact_matrix": [
    {
      "area": "Report download",
      "risk": "HIGH",
      "reason": "Forced HIGH: 앱 분석/리포트 domain",
      "evidence": ["AnalyzeSwingUnifiedReportViewModel.saveVideos(...)"],
      "qa": ["통합 리포트 더보기 다운로드 확인"]
    }
  ],
  "forced_high_decisions": ["..."],
  "user_scenarios": ["..."],
  "data_flow_impacts": ["..."],
  "regression_risks": ["..."],
  "qa_checklist": ["..."],
  "unknowns": ["..."],
  "suggested_pr_notes": ["..."]
}
```

Keep every item concise but evidence-backed.
