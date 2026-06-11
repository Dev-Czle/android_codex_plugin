---
name: android-workflow
description: Android 작업에서 기본 작업 규칙을 적용해야 할 때 사용한다.
---

# Android Workflow

## Reasoning 라우팅 / 토큰 절감

- 전역 기본 reasoning은 `low` 유지를 전제로 한다.
- 이 스킬은 Android 작업 흐름 전반을 조율하므로 비사소한 구현/분석에서는 `medium` 수준의 계획 및 검증 강도를 권장한다.
- 자동 모델 전환을 보장하지 않는다. 대신 작업 범위, 탐색량, 검증 항목을 현재 요청의 위험도에 맞춰 제한한다.
- 단순 커밋/PR/짧은 확인은 `low` 수준으로 처리하고, API/DB/동시성/데이터 손실 가능성이 있을 때만 검증 깊이를 늘린다.

## Purpose

Apply Android working rules before doing non-trivial work in the active Android
repository. Prefer the current working directory when it is an Android checkout;
otherwise ask the user for the repository path before inspecting or editing
files.

## Core Rules

- Respond only in Korean.
- For non-trivial implementation, modification, analysis, or review work, start by summarizing goal, scope, exclusions, and plan.
- Do not edit code before the user explicitly approves execution.
- Do not run `./gradlew ...`; suggest the exact command for the user to run when Gradle validation is needed.
- Do not commit, push, create branches, or open PRs unless the user explicitly asks.
- Do not run destructive history or deletion commands such as `git reset`, `git restore`, `git checkout -- <file>`, `git clean`, `git rebase`, force-push, or `rm`.
- Prefer root-cause fixes, minimal impact, existing repo patterns, and existing Android architecture boundaries.
- For bug fixes, follow reproduction check, cause analysis, minimal change, and verification.
- For larger Android work, document the plan first, split into phases, and explain each phase before implementation.

## Review Defaults

- Write code review feedback in Korean.
- Review Kotlin files first, prioritizing bugs, regressions, awkward names, and readability.
- Ignore comments beginning with `// TODO` or `//TODO`.
- Check that control structures use braces and line breaks for `if/else`, `when`, `for`, `while`, and `try-catch`.
- Avoid touching `strings.xml` for design-only work unless a resource key is provided and already exists.

## PR Workflow Defaults

- If a PR number is mentioned, focus on unresolved review items only.
- Verify the PR base branch before comparing diffs, especially when a team uses
  project-specific integration branches.
- Before PR-review follow-up, fetch current review state when GitHub access is available; do not claim there are no new comments if review data could not be fetched.
- When GitHub CLI access is blocked, report the blocker clearly and separate remote state from local findings.

## Verification

- Run at least one non-Gradle validation when feasible, such as `git diff --check`, targeted file inspection, or static reasoning over the changed call chain.
- If direct validation is blocked by project rules or environment limits, provide the exact user-run validation command.
