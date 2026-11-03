---
name: setup-graphify
description: Graphify CLI가 설치되어 있는지 확인하고 없으면 설치한 뒤, graphify install로 Graphify 스킬을 설치하고 hook-guard 훅 설정 여부를 점검한다. 사용자가 Graphify 설치나 설정을 요청할 때 직접 호출한다. 그래프 생성, 코드 탐색, 설정 파일 수정에는 사용하지 않는다.
disable-model-invocation: true
---

# Graphify 설치

Graphify CLI와 Graphify 스킬을 설치하고 훅 설정 상태를 알려 준다. 프로젝트 파일은 수정하지 않는다.

## 절차

### 1. CLI 확인

`graphify --help`를 실행한다. 성공하면 3단계로 간다.

### 2. CLI 설치

- `uv --version`으로 `uv`가 있는지 확인한다. 없으면 설치하지 않고 `uv` 설치가 먼저 필요하다고 알린 뒤 멈춘다.
- 사용자에게 `uv tool install graphifyy`를 실행한다고 알리고 실행한다.
- 다시 `graphify --help`를 실행한다. 실패하면 PATH 문제일 수 있다고 알리고 멈춘다. 에이전트가 사용하는 PATH에서 `graphify`를 실행할 수 있어야 한다.

### 3. 스킬 설치

`graphify install`을 실행한다. Graphify 스킬은 플러그인에 들어 있지 않고 이 명령이 프로젝트에 설치한다.

### 4. 훅 점검

프로젝트의 `.claude/settings.json`에 `graphify hook-guard`를 호출하는 PreToolUse 훅이 있는지 읽어서 확인한다. 설정 파일은 고치지 않는다.

- 있으면 있다고 알린다.
- 없으면 아래 내용을 `hooks.PreToolUse`에 병합하라고 안내한다.

```json
{ "matcher": "Bash|Grep", "hooks": [{ "type": "command", "command": "graphify hook-guard search", "timeout": 10 }] },
{ "matcher": "Read|Glob", "hooks": [{ "type": "command", "command": "graphify hook-guard read", "timeout": 10 }] }
```

### 5. 보고

CLI, 스킬, 훅 각각의 상태(이미 있음, 이번에 설치함, 사용자 조치 필요)를 한 줄씩 알린다. 그래프는 아직 만들지 않았으며, 만들려면 Graphify 스킬을 쓰면 된다고 덧붙인다.
