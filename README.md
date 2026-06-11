# Android Codex Plugin

Android 개발 작업을 위한 Codex 워크플로우 플러그인입니다.

이 플러그인은 Android 프로젝트에서 반복적으로 필요한 계획 수립, 코드 흐름 추적, 영향도 분석, PR 리뷰 대응, 문서 편집 절차를 스킬로 묶습니다.

- Android 작업 기본 규칙
- 구현 전 인터뷰와 계획 수립
- Phase 기반 구현 계획 작성
- 코드 호출 흐름 추적
- 변경 영향도 HTML 리포트 작성
- PR 리뷰 후속 조치 확인
- 문서의 `{중괄호 지시}` 반영

## 패키지 구조

```text
android-codex-plugin/
  .codex-plugin/
    plugin.json
  skills/
    android-workflow/
    android-interview/
    android-plan-with-phase/
    android-code-trace/
    android-impact-html-report/
    android-pr-review/
    android-doc-edit/
  scripts/
    render_impact_report.py
```

## 설치 방법

Codex에서 GitHub 또는 로컬 플러그인 저장소를 설치하는 흐름을 사용합니다.

현재 Codex 환경이 플러그인 전체 설치를 지원하지 않고 스킬 설치만 지원한다면, `skills/` 아래의 개별 스킬 폴더를 스킬로 설치해서 사용할 수 있습니다.

설치 후 Codex의 사용 가능한 스킬 목록에 아래 항목이 보이는지 확인합니다.

- `android:android-workflow`
- `android:android-interview`
- `android:android-plan-with-phase`
- `android:android-code-trace`
- `android:android-impact-html-report`
- `android:android-pr-review`
- `android:android-doc-edit`

## 사용 예시

```text
Android 기준으로 이 변경 영향도 HTML 리포트 만들어줘.
```

```text
Android 기준으로 PR 1234 unresolved 리뷰 대응 확인해줘.
```

```text
Android 기준으로 이 화면에서 API까지 호출 흐름 추적해줘.
```

```text
Android 기준으로 구현 전에 Phase 나눠서 계획부터 정리해줘.
```

## 이식성 주의사항

- 스킬은 가능하면 현재 작업 디렉터리를 Android 저장소로 보고 동작하도록 작성되어 있습니다.
- 현재 작업 디렉터리가 Android 저장소가 아니면, Codex가 사용자에게 저장소 경로를 먼저 확인해야 합니다.
- 영향도 리포트 렌더러는 `scripts/render_impact_report.py`에 포함되어 있습니다.
- 렌더러 경로는 개인 로컬 경로가 아니라 이 플러그인 패키지 기준 상대 경로로 해석해야 합니다.

## 배포 전 점검

private path나 로컬 전용 가정이 남아 있는지 확인합니다.

```bash
rg -n "/Users/|androidProjects|plugins/|gf-client|GolfFix|APEX|Jira|Notion|GFA-" .
```

패키지에 포함된 파일 목록을 확인합니다.

```bash
find . -maxdepth 4 -type f | sort
```

스킬 개수를 확인합니다.

```bash
find skills -name SKILL.md | wc -l
```

현재 기준 스킬은 7개입니다.
