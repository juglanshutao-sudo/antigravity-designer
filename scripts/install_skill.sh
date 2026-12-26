#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
target_dir="${1:-$HOME/.gemini/config/skills/antigravity-designer}"

mkdir -p "$target_dir/scripts" "$target_dir/references" "$target_dir/examples"
cp "$repo_root/SKILL.md" "$target_dir/SKILL.md"
cp "$repo_root/references/"*.md "$target_dir/references/"
cp "$repo_root/examples/"*.md "$target_dir/examples/"
cp "$repo_root/scripts/design_kit.py" "$target_dir/scripts/design_kit.py"
cp "$repo_root/scripts/design_prompts.py" "$target_dir/scripts/design_prompts.py"
chmod +x "$target_dir/scripts/design_kit.py"

echo "installed_skill=$target_dir"
python3 -B "$target_dir/scripts/design_kit.py" --help >/dev/null
echo "design_kit=ok"
