---
name: android-plan-with-phase
description: Android 구현 전에 목표, 범위, Phase, 위험 요소, 검증 계획을 정리할 때 사용한다.
---

# Android Implementation Plan

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- 이 스킬은 기본적으로 `low` 강도로 처리한다.
- 자동 모델 전환을 보장하지 않는다. 대신 계획 범위, 탐색 파일 수, 리스크 분류 깊이를 사용자가 요청한 구현 규모에 맞춰 제한한다.
- API/DB 계약 변경, lifecycle/Flow 동시성, 데이터 손실 가능성처럼 회귀 비용이 큰 항목은 필요한 근거만 추가 확인한다.

## Purpose

Turn a non-trivial Android request into a scoped implementation plan
before editing code.

## Core Rules

- Respond in Korean.
- Do not edit code while planning.
- First summarize goal, scope, exclusions, assumptions, and known risks.
- Read repo facts before asking questions when the answer is discoverable.
- Ask only the questions needed to remove high-risk ambiguity.
- Prefer existing repo patterns over new abstractions, app-wide scopes, or new
  dependency wiring unless the user asks for them.
- For larger work, split implementation into phases and explain each phase.
- If saving a plan file, use `.codex/plans/`.
- Do not create records such as `tasks/lessons.md` or `tasks/todo.md` without
  user confirmation.

## Planning Checklist

- User-visible goal and non-goals.
- Affected layers: Activity/Fragment/Compose/ViewModel/UseCase/Repository/API/
  DAO/mapper/model.
- API/DB contract impact.
- Coroutine, Flow, lifecycle, and cancellation risk.
- Local/server source-of-truth behavior.
- Legacy behavior or parity requirements.
- Migration, rollback, and data-loss risk.
- Test and manual QA path.

## Output Shape

Use this structure:

```markdown
## 목표

## 범위

## 제외 대상

## 현재 확인된 코드 사실

## 구현 방향

## Phase 1

## Phase 2

## Phase 3

## 위험 요소와 대응

## 검증 체크리스트

## 남은 확인 사항
```

Use fewer phases if the work is small. If there are no remaining questions,
write `없음`.

## Execution Handoff

When the user approves implementation, carry forward the agreed plan and keep
edits scoped to the planned files. If an assumption becomes false during
implementation, stop and revise the plan before continuing.
