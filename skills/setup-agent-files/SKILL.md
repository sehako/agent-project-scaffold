---
name: setup-agent-files
description: 프로젝트에 AGENTS.md, CLAUDE.md, Claude 출력 스타일(attention-kind)을 설치하고 outputStyle 설정 여부를 확인받는다. 이미 있는 파일은 덮어쓰지 않고 차이를 보여 준 뒤 병합, 건너뛰기, 교체 중에서 사용자에게 묻는다. 사용자가 에이전트 지침 파일이나 출력 스타일 설정을 요청할 때 직접 호출한다. 프로젝트 전용 규칙 작성, 코드 수정에는 사용하지 않는다.
disable-model-invocation: true
---

# 에이전트 지침 파일 설치

`references/`의 템플릿으로 프로젝트에 지침 파일 3개를 설치한다. 템플릿은 프로젝트에 종속되지 않는 공통 규칙만 담는다. 프로젝트 전용 규칙(검증 명령, 경로 등)은 템플릿에 더하지 않고 `docs/workflow.md` 프로필에 두며, 필요하면 `write-profile`을 안내한다.

| 설치 위치 | 템플릿 | 비고 |
| --- | --- | --- |
| `AGENTS.md` | `references/AGENTS.template.md` | 출력 스타일이 없는 에이전트용이라 `Communication Style`을 포함한다. |
| `CLAUDE.md` | `references/CLAUDE.template.md` | `Communication Style`을 뺐다. 출력 스타일과 중복되지 않게 한 것이므로 `@AGENTS.md`로 바꾸지 않는다. |
| `.claude/output-styles/attention-kind.md` | `references/attention-kind.md` | Claude Code 전용이다. |

## 원칙

- 이미 있는 파일을 확인 없이 덮어쓰지 않는다.
- 템플릿 내용을 고치거나 프로젝트 전용 규칙을 끼워 넣지 않는다.
- 3개 파일과 `.claude/settings.json`의 `outputStyle` 외에는 수정하지 않는다.

## 절차

### 1. 현재 상태 확인

저장소 루트에서 3개 설치 위치가 있는지 확인한다. 있는 파일은 읽는다.

### 2. 설치 계획 확인

파일마다 상태를 한 번에 보여 주고 답을 기다린다.

- 없는 파일: 새로 만든다고 알린다.
- 있고 템플릿과 같은 파일: 건너뛴다고 알린다.
- 있고 템플릿과 다른 파일: 차이를 요약해 보여 주고 병합, 건너뛰기, 교체 중에서 고르게 한다. 기본값은 건너뛰기다. 병합은 템플릿에만 있는 섹션을 기존 파일 끝에 더하는 것이며, 기존 내용은 바꾸지 않는다.

### 3. 설치

확정된 대로 파일을 만들거나 고친다. `.claude/output-styles/` 디렉터리가 없으면 만든다.

### 4. 출력 스타일 설정

`.claude/settings.json`의 `outputStyle`을 읽는다.

- 없으면 `"outputStyle": "Attention-kind"`를 추가할지 묻는다. 팀 공유 설정(`.claude/settings.json`)이 기본이고, 개인용이면 `.claude/settings.local.json`에 넣는다.
- 다른 스타일이 이미 설정돼 있으면 바꿔도 되는지 묻는다. 거절하면 그대로 둔다.
- 이미 `Attention-kind`면 건너뛴다.
- 설정 파일이 있으면 기존 키는 유지하고 `outputStyle`만 더한다.

### 5. 커밋

사용자가 원하면 설치하거나 고친 파일만 스테이징해 커밋한다. 다른 변경은 섞지 않는다.

- 메시지는 프로젝트의 커밋 규칙을 따른다.
- 푸시하지 않는다.

### 6. 보고

파일과 설정 각각의 상태(새로 만듦, 병합함, 교체함, 건너뜀)를 한 줄씩 알린다. 출력 스타일은 새 세션부터 적용된다고 덧붙이고, 프로젝트 전용 규칙은 `write-profile`로 `docs/workflow.md`에 두라고 안내한다.
