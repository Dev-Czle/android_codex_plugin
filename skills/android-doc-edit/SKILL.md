---
name: android-doc-edit
description: Android 계획서, PR 본문, 리뷰 요약 같은 문서에 남긴 {중괄호 지시}를 맥락 기반으로 반영할 때 사용한다.
---

# Android Document Edit

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- 이 스킬은 기본적으로 `low` 강도로 처리한다.
- 자동 모델 전환을 보장하지 않는다. 대신 문서 주변 맥락과 사용자가 남긴 지시 범위만 읽고, 불필요한 코드 탐색은 하지 않는다.
- 문서 지시가 영향도 분석, full review, API/DB 계약 확인으로 확장되면 해당 전용 스킬로 전환하거나 필요한 범위만 추가 확인한다.

## Purpose

Edit Android workflow documents in place by applying `{curly brace}` notes placed
next to the text they refer to. Use this for Markdown planning docs, PR
descriptions, review summaries, and report drafts.

## Scope

- 대상은 문서 파일이다: `.md`, `.txt`, PR 본문 초안, 리뷰 요약, HTML 리포트 초안.
- Kotlin/XML/Gradle/JSON 소스 코드는 이 스킬로 수정하지 않는다.
- 코드 변경이 필요하면 먼저 일반 구현/계획 흐름으로 전환한다.
- `.codex/plans/`와 `.codex/reports/` 문서는 수정 가능하지만, 새 기록 파일을
  만들 때는 기존 프로젝트 규칙대로 사용자 확인을 받는다.

## Syntax

Place the instruction next to the sentence, paragraph, list item, or section:

```markdown
이번 변경은 분석 리포트 다운로드 안정성을 개선합니다.
{더 구체적으로: 어떤 사용자 시나리오가 좋아지는지 적기}

- QA: 통합 리포트 다운로드 확인
{실패/빈 상태도 포함}
```

Common notes:

- `{구체화}`: 추상적인 표현을 코드/시나리오/근거로 구체화한다.
- `{줄이기}`: 반복되거나 장황한 문장을 줄인다.
- `{톤}`: PR 본문, 리뷰 요약, 리포트에 맞게 문체를 조정한다.
- `{근거 추가}`: 파일, 함수, diff, 사용자 시나리오 근거를 추가한다.
- `{삭제}`: 해당 문장이나 단락을 제거한다.

## Workflow

1. 목표, 범위, 제외 대상을 한국어로 짧게 정리한다.
2. 대상 파일을 읽고 모든 `{...}` 지시를 찾는다.
3. 각 지시는 가장 가까운 문장, 단락, 리스트, 섹션에만 적용한다.
4. 여러 파일을 편집할 때 용어, 티켓 번호, 위험도, QA 항목이 서로 충돌하지
   않게 맞춘다.
5. 지시를 반영한 뒤 `{...}` 마커는 제거한다.
6. 수정 요약에는 처리한 지시 수, 주요 변경, 남은 확인 사항을 적는다.

## Guardrails

- 문서의 확정되지 않은 기술 사실을 새로 만들어내지 않는다. 근거가 없으면
  `확인 필요`로 남긴다.
- 사용자가 쓴 의도와 반대되는 방향으로 톤을 바꾸지 않는다.
- PR 본문이나 리뷰 요약에서는 과장된 표현보다 재현 가능한 사용자 영향,
  코드 근거, QA 경로를 우선한다.
- HTML 리포트 수정 시 시각 장식보다 첫 화면 요약, 위험도, QA 경로의
  스캔 가능성을 우선한다.

## Output Shape

```markdown
처리 결과

- 대상 파일: ...
- 처리한 지시: N개
- 주요 변경: ...
- 남은 확인 사항: ...
```

남은 확인 사항이 없으면 `없음`으로 적는다.
