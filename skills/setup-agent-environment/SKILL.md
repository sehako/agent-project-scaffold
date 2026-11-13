---
name: setup-agent-environment
description: 프로젝트의 에이전트 작업 환경을 설치한다. AGENTS.md, CLAUDE.md, Claude 출력 스타일(attention-kind)과 이 플러그인의 워크플로가 쓰는 권한 규칙(Claude Code의 permissions, Codex의 rules)을 항목별로 확인받아 설치한다. 이미 있는 파일과 설정은 덮어쓰지 않고 차이를 보여 준 뒤 사용자가 고른다. butler가 지침 파일이나 권한 규칙이 없을 때 사용자 승인을 받고 호출하며, 사용자가 에이전트 환경 설정을 요청할 때도 사용한다. 프로젝트 전용 규칙 작성, 코드 수정에는 사용하지 않는다.
---

# 에이전트 환경 설치

`references/`의 템플릿으로 프로젝트의 에이전트 환경을 설치한다. 템플릿은 프로젝트에 종속되지 않는 공통 규칙만 담는다. 프로젝트 전용 규칙(검증 명령, 경로 등)은 템플릿에 더하지 않고 `docs/workflow.md` 프로필에 두며, 필요하면 `write-profile`을 안내한다.

| 항목 | 설치 위치 | 템플릿 | 비고 |
| --- | --- | --- | --- |
| 작업 전달 | `.agent-workflow.json` | `agent-workflow.json` | 마무리 모드와 병합 방식을 선택한다. |
| 지침 | `AGENTS.md` | `AGENTS.template.md` | 출력 스타일이 없는 에이전트용이라 `Communication Style`을 포함한다. |
| 지침 | `CLAUDE.md` | `CLAUDE.template.md` | `Communication Style`을 뺐다. 출력 스타일과 중복되지 않게 한 것이므로 `@AGENTS.md`로 바꾸지 않는다. |
| 출력 스타일 | `.claude/output-styles/attention-kind.md` | `attention-kind.md` | Claude Code 전용이다. |
| 권한 | `.claude/settings.json`의 `permissions` | `claude-permissions.json` | Claude Code 전용이다. 배열에 항목을 합친다. |
| 권한 | `.codex/rules/stupid-rabbit.rules` | `stupid-rabbit.rules` | Codex 전용이다. 파일 하나를 통째로 둔다. |
| Codex 설계 역할 | `.codex/agents/stupid-rabbit-planner.toml` | `stupid-rabbit-planner.toml` | 기존 파일과 다르면 건너뛰기 또는 교체를 선택한다. |
| Codex 검토 역할 | `.codex/agents/stupid-rabbit-reviewer.toml` | `stupid-rabbit-reviewer.toml` | 기존 파일과 다르면 건너뛰기 또는 교체를 선택한다. |

Claude 역할은 플러그인의 `agents/`에서 제공한다. 역할 설치는 메인 세션 모델을 변경하지 않는다. Codex 역할 설치 후 새 세션에서 역할이 로드되는지 확인한다.

## 원칙

- 이미 있는 파일과 설정을 확인 없이 덮어쓰지 않는다.
- 역할 TOML은 통째로 설치하며 다르면 건너뛰기 또는 교체 중에서 선택한다. 기본값은 건너뛰기다.
- 템플릿에 임의의 프로젝트 전용 규칙을 끼워 넣지 않는다. 작업 전달 설정과 모드별 권한은 아래 절차에 따라 조정한다.
- 위 표의 위치와 `outputStyle` 설정 외에는 수정하지 않는다.
- 항목마다 사용자가 설치 여부를 정한다. 쓰지 않는 도구(Claude Code나 Codex)의 항목은 건너뛸 수 있다.

## 절차

### 1. 현재 상태 확인

저장소 루트에서 위 표의 설치 위치가 있는지 읽는다. `.claude/settings.json`은 `permissions`와 `outputStyle`을 읽는다. 명령은 실행하지 않는다.

### 2. 설치 계획 확인

항목마다 상태를 한 번에 보여 주고 답을 기다린다.

- 없는 항목: 새로 만든다고 알린다.
- 있고 템플릿과 같은 항목: 건너뛴다고 알린다.
- 있고 템플릿과 다른 항목: 차이를 요약해 보여 주고 병합, 건너뛰기, 교체 중에서 고르게 한다. 기본값은 건너뛰기다.
  - 지침 파일의 병합은 템플릿에만 있는 섹션을 기존 파일 끝에 더하는 것이며 기존 내용은 바꾸지 않는다.
  - `stupid-rabbit.rules`는 병합하지 않는다. 다르면 건너뛰기와 교체 중에서 고른다.

### 3. 권한 항목 확인

Claude Code의 권한은 `allow`와 `deny`를 나눠 묻는다.

- `deny`(강제 푸시, 기본 브랜치 푸시, 기본 모드의 PR 머지 금지)는 안전장치이므로 기본값을 추가로 하고 따로 보여 준다.
- `allow`는 이 플러그인의 워크플로가 쓰는 git, gh 명령의 사전 승인이다. `git config branch.*`는 `create-worktree`가 기준 브랜치를 기록하는 데 쓴다는 이유를 함께 알린다.
- 병합은 템플릿에만 있는 항목을 `allow`, `deny` 배열에 더하는 것이다. 기존 항목은 지우거나 바꾸지 않는다. 기존 `allow`가 템플릿의 `deny`와 충돌하면 알리고 사용자가 정한다.
- 파일이 없으면 `permissions`만 담아 새로 만든다.

### 4. 설치

확정된 대로 파일을 만들거나 고친다. 필요한 디렉터리(`.claude/output-styles/`, `.codex/rules/`, `.codex/agents/`)가 없으면 만든다. JSON은 기존 키와 들여쓰기를 유지한다.

### 5. 출력 스타일 설정

출력 스타일을 설치했거나 이미 있으면 `outputStyle`을 확인한다.

- 없으면 `"outputStyle": "Attention-kind"`를 추가할지 묻는다. 팀 공유 설정(`.claude/settings.json`)이 기본이고, 개인용이면 `.claude/settings.local.json`에 넣는다.
- 다른 스타일이 이미 설정돼 있으면 바꿔도 되는지 묻는다. 거절하면 그대로 둔다.
- 이미 `Attention-kind`면 건너뛴다.

### 6. 커밋

사용자가 원하면 설치하거나 고친 파일만 스테이징해 커밋한다. 다른 변경은 섞지 않는다. 개인용 설정(`.claude/settings.local.json`)은 커밋하지 않는다.

- 메시지는 프로젝트의 커밋 규칙을 따른다.
- 푸시하지 않는다.

### 7. 보고

항목마다 상태(새로 만듦, 병합함, 교체함, 건너뜀)를 한 줄씩 알린다. 역할 정의, 출력 스타일과 권한 설정은 새 세션부터 적용된다고 덧붙이고, 프로젝트 전용 규칙은 `write-profile`로 `docs/workflow.md`에 두라고 안내한다.

## 작업 전달 설정과 권한

설치 계획에서 `finishMode`를 `pr`(기본), `local-merge`, `pr-merge` 중 선택받는다. 병합 모드의 `mergeMethod`는 `squash`(기본), `merge` 중 선택받는다. 설정의 의미와 실행 절차는 `../deliver-work/SKILL.md`를 따른다. 이 JSON 템플릿은 선택한 값으로 채우는 예외다. 기존 설정은 그대로 유지하며 변경 요청이 있으면 차이를 보여 주고 반영한다.

`pr`는 기존 권한 템플릿을 유지한다. `local-merge`는 로컬 병합 권한, `pr-merge`는 PR 조회와 병합 권한을 설치 계획에 함께 제시한다. 승인된 병합 모드에 한해 Claude allow에 `Bash(git merge *)` 또는 `Bash(gh pr merge *)`를 추가하고 Codex에는 해당 명령 접두사의 allow 규칙을 설치한다. `pr-merge`에서는 템플릿의 PR 병합 deny/forbidden 규칙을 제외한다. 이미 설치된 병합 금지 규칙은 충돌 내용을 보여 주고 동의받은 경우에만 제거한다. 다른 금지 규칙은 유지한다. 모드를 pr로 되돌릴 때는 이 설치가 추가한 병합 허용 규칙의 제거와 기본 금지 복원을 함께 제시한다.

기존 `docs/workflow.md`에 일괄 병합 금지가 있으면 충돌을 알리고 `write-profile`로 갱신하도록 안내한다. 임의로 기존 프로젝트 지침을 변경하지 않는다.
