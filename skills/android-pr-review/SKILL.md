---
name: android-pr-review
description: Android PR 리뷰, Copilot unresolved 항목, 리뷰 대응과 resolve 판단을 확인할 때 사용한다.
---

# Android PR Review Follow-Up

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- unresolved 리뷰 대응, 단일 코멘트 판단, PR 메타 확인은 `low` 또는 필요한 최소 탐색으로 처리한다.
- full review, 광범위 회귀 검토, Copilot 외 신규 결함 탐색까지 사용자가 요청한 경우에는 `high` 수준의 검토 강도를 권장한다.
- 자동 모델 전환을 보장하지 않는다. 대신 diff 범위, 리뷰 스레드 수, 호출 체인 검증 깊이를 요청 범위에 맞춰 제한하거나 확장한다.

## Purpose

Handle Android PR review follow-up without mixing stale review state,
local-only assumptions, or duplicate findings.

## Default Rules

- Respond in Korean.
- If the user says `PR XXXX`, focus on unresolved review items unless they ask
  for a full review.
- Clarify whether the task is read-only, review drafting, code fixing, thread
  resolving, commit, push, or PR creation.
- Do not modify files, resolve threads, commit, push, or create PRs unless the
  user explicitly asks.
- If a review comment is valid, fix it after approval and then resolve the
  thread when asked. If it is not valid, explain the reason and resolve only
  when asked.

## GitHub State Workflow

1. Check GitHub auth/network health first when remote review state is needed:
   `gh auth status -h github.com`.
2. Do not use `gh pr view --json reviewThreads`; that field is unsupported.
3. Use GitHub GraphQL for review thread state when auth is healthy.
4. Treat `error connecting to api.github.com`, DNS failures, and invalid tokens
   as hard blockers for current remote review status.
5. If remote state cannot be fetched, say that review status could not be
   determined. Do not say there are no new comments.

## Diff And Base Rules

- Verify the PR base/head before interpreting review comments.
- For teams that use project-specific integration branches, compare against the
  actual PR base branch rather than assuming `develop` or `main`.
- For report/Compose-heavy PRs, trace mapper, ViewModel, repository, and data
  contract code before spending review budget on Compose screen structure.
- Do not duplicate Copilot comments that are already unresolved unless the user
  asks for wording help.

## Review Output Shape

For review checks:

```markdown
## 상태

## 남은 리뷰 항목

## 판단

## 필요한 조치

## 차단 사항
```

For code-review findings, lead with findings ordered by severity and include
file/line references when available.

## Validation

- Prefer `git diff --check` as a lightweight local validation after changes.
- Do not run `./gradlew ...`; provide the command for the user when needed.
- When resolving threads, verify `isResolved=true` after the GraphQL mutation
  if GitHub access is available.
