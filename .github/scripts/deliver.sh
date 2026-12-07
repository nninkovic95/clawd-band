#!/usr/bin/env bash
# Delivers the checked-out dev commit to main: one new commit on top of origin/main whose
# files are dev's, minus the tracked files .mainignore matches. The push is a fast-forward.
# Run from the repository root with origin/main fetched. Writes `sha` (the new main commit,
# empty when there was nothing to deliver) and `plugin_changed` to $GITHUB_OUTPUT if set.
set -euo pipefail

plugin_json=plugins/clawd-band/.claude-plugin/plugin.json
out=${GITHUB_OUTPUT:-/dev/null}
dev=$(git rev-parse HEAD)
main=$(git rev-parse origin/main) # the push below moves origin/main, so read it first

git ls-files -z -c -i --exclude-from=.mainignore | xargs -0 -r git rm -q --cached --
tree=$(git write-tree)
git reset -q

if [ "$tree" = "$(git rev-parse "$main^{tree}")" ]; then
  echo "main already has the files of dev $dev; nothing to deliver."
  printf 'sha=\nplugin_changed=false\n' >> "$out"
  exit 0
fi

message=$(git log -1 --format=%B "$dev" | git interpret-trailers --trailer "Delivered-from: $dev")
commit=$(printf '%s\n' "$message" | git commit-tree "$tree" -p "$main")
git push origin "$commit:refs/heads/main"

if git diff --quiet "$main" "$commit" -- "$plugin_json"; then changed=false; else changed=true; fi
echo "Delivered dev $dev to main as $commit (plugin.json changed: $changed)."
printf 'sha=%s\nplugin_changed=%s\n' "$commit" "$changed" >> "$out"
