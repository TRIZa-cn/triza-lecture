#!/bin/sh
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=${1:-${TRIZA_SKILLS_DIR:-"$PWD/.dsh/skills"}}
# 平台目标：默认 .dsh/skills（TRIZa）；--codex / --workbuddy / --antigravity 各自约定目录
case "$target" in
  --triza|--dsh)   target="$PWD/.dsh/skills" ;;
  --codex)         target="$PWD/.agents/skills" ;;
  --workbuddy)     target="$PWD/.workbuddy/skills" ;;
  --antigravity)   target="$PWD/.antigravity/skills" ;;
esac
for skill in lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody; do
    test -f "$src/skills/$skill/SKILL.md"
done
test -f "$src/plugins/triza-lecture/notes_channels.py"
mkdir -p "$target"
target=$(CDPATH= cd -- "$target" && pwd)
plugin=$(dirname -- "$target")/plugins/triza-lecture
for skill in lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody; do
    mkdir -p "$target/$skill"
    cp -R "$src/skills/$skill/." "$target/$skill/"
done
mkdir -p "$plugin"
cp -R "$src/plugins/triza-lecture/." "$plugin/"
cp "$src/VERSION" "$src/plugin.json" "$plugin/"
printf 'Installed triza-lecture skills in %s\n' "$target"

