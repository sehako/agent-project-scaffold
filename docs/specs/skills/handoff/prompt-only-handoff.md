# 추천 프롬프트에서 호출 줄 제거

## 목적

butler가 `create-worktree` 뒤에 남기는 추천 프롬프트를 도구와 무관한 입력 내용만으로 만든다. 지금은 코드 블록 첫 줄에 do-* 호출을 넣는데, 붙여 넣은 이 줄로는 do-*가 제대로 실행되지 않는다. Codex용 줄에는 `$`도 빠져 있다. 앞으로는 사용자가 새 세션에서 do-*를 직접 호출하고 그 뒤에 프롬프트를 붙여 넣는다.

## 바뀌는 동작

| 항목 | 전 | 후 |
| --- | --- | --- |
| 추천 프롬프트 코드 블록의 첫 줄 | 호출 줄이다. Claude Code는 `/stupid-rabbit:do-*`, Codex는 `stupid-rabbit:do-*`다. | 호출 줄이 없다. 첫 줄부터 입력 항목(feat는 `스펙:`, fix·refactor는 `작업:`)이 온다. |
| 코드 블록의 내용 | 호출 줄과 유형별 입력 항목이다. | 유형별 입력 항목만 담는다. 항목과 순서는 지금과 같다(feat: 스펙. fix: 작업, 목표, 증상, 기대 동작, 재현 방법, 정한 결정. refactor: 작업, 목표, 대상, 정한 결정). 사용자가 확인한 내용만 쓰고 없는 항목은 줄째 빼는 규칙도 유지한다. |
| 호출 방법 안내 | 없다. 호출은 코드 블록 안에 있었다. | 코드 블록 바로 앞에 한 줄로 안내한다. 워크트리 경로에서 새 세션을 열고 해당 do-* 스킬을 직접 호출한 다음 아래 내용을 붙여 넣으라는 내용이다. 지금 실행 중인 도구의 호출 방법만 쓴다. Claude Code에서는 `/stupid-rabbit:do-feat`처럼 `/`로, Codex에서는 `$` 스킬 멘션으로 고른다고 쓴다. |
| 추천 프롬프트의 위치 | 답변 맨 끝이다. | 유지한다. 안내 한 줄과 코드 블록이 답변 맨 끝에 온다. |

이 규칙은 다음과 같이 확인할 수 있다.

- Claude Code에서 feat 스펙이 승인되고 `create-worktree`가 끝나면 butler의 답변은 이렇게 끝난다. "새 세션에서 `/stupid-rabbit:do-feat`을 호출한 뒤 아래를 붙여 넣는다"는 안내 한 줄이 오고, `스펙: {경로}` 한 줄만 담은 코드 블록이 온다. 코드 블록 안에는 `/`나 `$`로 시작하는 줄이 없다.
- Codex에서 fix의 요청과 목표가 확인되고 `create-worktree`가 끝나면 안내 한 줄에 `$` 멘션으로 do-fix를 고르라는 내용이 들어간다. 코드 블록은 `작업:`으로 시작한다.
- 사용자가 재현 방법을 확인하지 않았으면 fix 코드 블록에 `재현 방법:` 줄이 없다.

바뀌지 않는 것은 다음과 같다.

- do-feat, do-fix, do-refactor의 `disable-model-invocation: true`와 `agents/openai.yaml`의 `allow_implicit_invocation: false`.
- butler는 do-*를 호출하지 않는다는 규칙.
- 각 do-*의 절차와 description.
- 추천 프롬프트에 스펙 내용을 옮겨 적지 않고(feat), 원인 추측을 쓰지 않는(fix) 규칙.

## 영향받는 스킬·문서

- `skills/butler/SKILL.md`, "넘기는 규칙" 절: "첫 줄은 호출이고 실행 중인 도구에 맞춘다" 규칙을 바꾼다. 코드 블록에는 입력 항목만 담고, 블록 앞의 한 줄에 실행 중인 도구의 호출 방법을 안내한다. description은 그대로다.
- `skills/butler/references/feat.md`, `fix.md`, `refactor.md`, "추천 프롬프트" 절: 예시 코드 블록에서 `/stupid-rabbit:do-*` 줄을 뺀다.
- `README.md`, 코드 작업 워크플로 절의 `create-worktree` 설명: "이 프롬프트로 `do-*` 스킬을 호출합니다"를 바꾼다. 새 문장은 사용자가 `do-*` 스킬을 직접 호출하고 추천 프롬프트를 붙여 넣는다는 내용이다.
- `README.en.md`: 같은 문장의 영문판을 같은 뜻으로 바꾼다.
- 바뀌지 않는 파일:
  - `skills/create-worktree/SKILL.md`: 보고의 "다음 단계"(새 세션에서 해당 스킬을 호출한다)가 바뀐 동작과 이미 맞는다.
  - `skills/do-*/SKILL.md`, `skills/do-*/agents/openai.yaml`.
  - README의 스킬 표와 "사용자만 호출하는 스킬" 문장.

## 승인 경계 변화

- 없음. do-*를 시작할 수 있는 사람은 여전히 사용자뿐이고, 모델 호출 차단도 그대로다. 사용자가 할 일은 이전과 같다(새 세션에서 do-* 호출). 호출을 붙여 넣는 대신 직접 입력한다는 점만 다르다.

## 범위 밖

- do-*의 모델 호출 차단 해제.
- Claude Code의 `disable-model-invocation` 관련 동작과 Codex 스킬 호출 동작 자체에 대한 대응(버그 우회, `/reload-plugins` 안내 등).
- 추천 프롬프트의 입력 항목을 더하거나 빼는 일.
- 사용자가 언급했지만 설명하지 않은 다른 문제.

## 따르는 문서

- `docs/workflow.md`의 공통 원칙과 스킬 문서 프로필
- `README.md`의 코드 작업 워크플로 절
- `skills/butler/SKILL.md`와 `skills/butler/references/`
