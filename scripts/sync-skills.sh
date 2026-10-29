#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat <<'EOF'
사용법: sync-skills.sh [--dry-run] <대상 저장소 경로>

이 저장소의 .agents/skills/와 .claude/skills/를 대상에 복사합니다.
같은 이름의 스킬은 디렉터리째 교체하며, 대상 전용 스킬은 보존합니다.
skills-lock.json은 복사한 스킬의 정보만 병합합니다. jq가 필요합니다.

  --dry-run  파일을 변경하지 않고 추가·교체 및 lock 변경 목록 표시
  -h, --help 사용법 표시
EOF
}

fail() {
    printf '오류: %s\n' "$*" >&2
    exit 1
}

dry_run=false
target=''
while (( $# > 0 )); do
    case "$1" in
        --dry-run) dry_run=true ;;
        -h|--help) usage; exit 0 ;;
        --) shift; break ;;
        -*) fail "알 수 없는 옵션: $1" ;;
        *) [[ -z "$target" ]] || fail '대상 경로는 하나만 지정하세요.'; target=$1 ;;
    esac
    shift
done
if (( $# > 0 )); then
    [[ -z "$target" && $# -eq 1 ]] || fail '대상 경로는 하나만 지정하세요.'
    target=$1
fi
[[ -n "$target" ]] || { usage >&2; exit 1; }
[[ -d "$target" ]] || fail "대상 디렉터리가 없습니다: $target"
command -v jq >/dev/null 2>&1 || fail 'jq를 설치한 뒤 실행하세요.'

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
source_root=$(cd -- "$script_dir/.." && pwd -P)
target_root=$(cd -- "$target" && pwd -P)
[[ "$source_root" != "$target_root" ]] || fail '원본 저장소에는 복사할 수 없습니다.'

for parent in .agents .agents/skills .claude .claude/skills; do
    path="$target_root/$parent"
    [[ ! -L "$path" ]] || fail "대상 상위 경로가 심볼릭 링크입니다: $path"
    [[ ! -e "$path" || -d "$path" ]] || fail "대상 상위 경로가 디렉터리가 아닙니다: $path"
done

skills=()
shopt -s nullglob
for entry in "$source_root"/.agents/skills/* "$source_root"/.claude/skills/*; do
    [[ -d "$entry" || -L "$entry" ]] || continue
    [[ -f "$entry/SKILL.md" ]] || fail "SKILL.md를 읽을 수 없습니다: $entry"
    relative=${entry#"$source_root/"}
    destination="$target_root/$relative"
    case "$destination/" in
        "$source_root/"*) fail "원본 저장소 내부에는 복사할 수 없습니다: $destination" ;;
    esac
    case "$source_root/" in
        "$destination/"*) fail "교체할 경로에 원본 저장소가 포함되어 있습니다: $destination" ;;
    esac
    skills+=("$relative")
done
(( ${#skills[@]} > 0 )) || fail '복사할 스킬이 없습니다.'

lock_path="$target_root/skills-lock.json"
[[ ! -L "$lock_path" ]] || fail "lock 파일이 심볼릭 링크입니다: $lock_path"
[[ ! -e "$lock_path" || -f "$lock_path" ]] || fail "lock 경로가 파일이 아닙니다: $lock_path"
target_lock='{"version":1,"skills":{}}'
if [[ -f "$lock_path" ]]; then
    target_lock=$(cat -- "$lock_path")
fi
skill_names=$(printf '%s\n' "${skills[@]##*/}" | jq -Rsc 'split("\n")[:-1] | unique')
merged_lock=$(jq -n \
    --slurpfile source "$source_root/skills-lock.json" \
    --argjson target "$target_lock" \
    --argjson names "$skill_names" '
    def valid_lock:
        type == "object" and .version == 1 and (.skills | type == "object");
    if ($source | length) != 1 or ($source[0] | valid_lock | not)
        or ($target | valid_lock | not)
    then error("version: 1과 skills 객체가 있는 lock 파일이 필요합니다.")
    else
        reduce $names[] as $name ($target;
            if $source[0].skills | has($name)
            then .skills[$name] = $source[0].skills[$name]
            else del(.skills[$name])
            end)
    end
')

printf '대상: %s\n' "$target_root"
for relative in "${skills[@]}"; do
    action='추가'
    if [[ -e "$target_root/$relative" || -L "$target_root/$relative" ]]; then
        action='교체'
    fi
    printf '[%s] %s\n' "$action" "$relative"
done
jq -nr --argjson before "$target_lock" --argjson after "$merged_lock" \
    --argjson names "$skill_names" '
    $names[] as $name |
    if ($after.skills | has($name)) then
        if ($before.skills | has($name) | not) then "[lock 추가] \($name)"
        elif $before.skills[$name] != $after.skills[$name] then "[lock 갱신] \($name)"
        else empty end
    elif ($before.skills | has($name)) then "[lock 삭제] \($name)"
    else empty end
'
if "$dry_run"; then
    printf '미리보기입니다. 파일을 변경하지 않았습니다.\n'
    exit 0
fi

lock_tmp=$(mktemp "$target_root/.skills-lock.XXXXXX")
trap 'rm -f -- "$lock_tmp"' EXIT
printf '%s\n' "$merged_lock" > "$lock_tmp"
chmod 644 "$lock_tmp"
for relative in "${skills[@]}"; do
    destination="$target_root/$relative"
    mkdir -p -- "$(dirname -- "$destination")"
    rm -rf -- "$destination"
    cp -RP -- "$source_root/$relative" "$destination"
done
mv -f -- "$lock_tmp" "$lock_path"
printf '스킬 복사와 lock 병합을 완료했습니다.\n'
