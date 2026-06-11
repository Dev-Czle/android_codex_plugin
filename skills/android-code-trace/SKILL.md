---
name: android-code-trace
description: Android 코드의 호출 흐름, 데이터 분기, nullable/API 계약을 근거 중심으로 추적할 때 사용한다.
---

# Android Android Trace

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- 이 스킬은 호출 흐름, nullable/API 계약, lifecycle/Flow 분기 추적이 핵심이므로 `medium` 수준의 탐색 강도를 권장한다.
- 자동 모델 전환을 보장하지 않는다. 대신 CodeGraph 우선, 제한된 파일 수, 실제 호출 체인 중심으로 탐색량을 통제한다.
- 사용자가 단순 위치 확인이나 짧은 설명만 요청하면 `low` 수준으로 축소하고, full audit로 확장하지 않는다.

## Purpose

Trace Android behavior from entry point to sink before proposing fixes.
Use this when the user asks why a behavior happens, where data diverges, whether
nullable/API behavior is safe, or how a screen reaches a repository/API call.

## Scope

- Android client repository:
  Prefer the current working directory when it is an Android checkout.
  If the active directory is not the Android repository, ask the user for the
  repository path before tracing code.
- Kotlin, XML, manifest, API DTO/mapper, repository, ViewModel, Activity,
  Fragment, Compose, RecyclerView, and local persistence flows.
- Read-first debugging and analysis. Do not edit files unless the user later
  explicitly approves implementation.

## Workflow

1. Confirm the active branch when branch context can affect the answer.
2. State the goal, scope, and exclusions in Korean.
3. Search from the user-visible entry point, then follow the actual call chain.
4. Prefer exact symbols, file paths, function names, DTO fields, query names,
   exception types, and nullable contracts over broad summaries.
5. Separate caller behavior from callee behavior.
6. Separate local data behavior from server/API behavior.
7. Compare current behavior with legacy or existing behavior when the user asks
   for parity or says "기존처럼".
8. Stop and revise the trace if a prior assumption is contradicted by code.

## Trace Checklist

- Entry point: screen, click handler, event collector, intent/deep link, or
  public method.
- ViewModel and state/event path.
- UseCase/repository/API/DAO path.
- DTO/mapper/nullability contract.
- Coroutine/Flow/lifecycle boundary.
- Fallback order and failure behavior.
- Local cache versus server source of truth.
- Existing behavior that must remain compatible.

## Output Shape

Use this order unless a shorter answer is clearly enough:

```markdown
## 결론

## 실제 호출 체인

## 데이터/상태 분기

## 기존 동작과 달라지는 지점

## 수정 필요 여부

## 검증 방법
```

If a finding is uncertain, mark it as `확인 필요` and explain what evidence is
missing. Do not invent crash recovery, exception policy, API omission semantics,
or lifecycle guarantees.

## Validation

- Do not run `./gradlew ...`.
- Use read-only checks such as `rg`, `git diff --check` when applicable, and
  targeted file inspection.
- If runtime validation is needed, provide the exact user-run command or manual
  QA path.
