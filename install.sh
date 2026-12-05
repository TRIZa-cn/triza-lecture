#!/bin/sh
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
project=${2:-"$PWD"}
case ${1:-} in
  --triza|--dsh) target="$project/.dsh/skills" ;;
  --codex|--antigravity) target="$project/.agents/skills" ;;
  --cursor) target="$project/.cursor/skills" ;;
  --workbuddy) target="$project/.codebuddy/skills" ;;
  --*) echo "Unknown host: $1" >&2; exit 2 ;;
  *) [ "$#" -le 1 ] || { echo "Expected one skills directory" >&2; exit 2; }
     target=${1:-${TRIZA_SKILLS_DIR:-"$PWD/.dsh/skills"}} ;;
esac
[ "$#" -le 2 ] || { echo "Too many arguments" >&2; exit 2; }
for skill in lecture-understanding lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody; do
    test -f "$src/skills/$skill/SKILL.md"
done
test -f "$src/plugins/triza-lecture/notes_channels.py"
mkdir -p "$target"
target=$(CDPATH= cd -- "$target" && pwd)
plugin=$(dirname -- "$target")/plugins/triza-lecture
for skill in lecture-understanding lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody; do
    mkdir -p "$target/$skill"
    cp -R "$src/skills/$skill/." "$target/$skill/"
done
mkdir -p "$plugin"
cp -R "$src/plugins/triza-lecture/." "$plugin/"
cp "$src/VERSION" "$src/plugin.json" "$plugin/"
printf 'Installed triza-lecture skills in %s\n' "$target"

printf 'Entry: %s/lecture-understanding/SKILL.md\n' "$target"
