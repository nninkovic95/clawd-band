#!/usr/bin/env bash
# Delivers the checked-out dev commit to main through a pull request, since main takes no
# direct pushes. The delivery commit sits on top of origin/main and holds dev's files minus
# the tracked files .mainignore matches, plus the files only main keeps. It goes to the
# `deliver` branch, and a PR from there is squash-merged into main, so each delivery is one
# commit on main with the dev commit's message. Run from the repository root with origin/main fetched, GH_TOKEN and
# GITHUB_REPOSITORY set. Writes `sha` (main's new head, empty when there was nothing to
# deliver) and `plugin_changed` to $GITHUB_OUTPUT if set.
set -euo pipefail

plugin_json=plugins/clawd-band/.claude-plugin/plugin.json
# Files that live on main only: dev ignores them, and each delivery keeps main's copy.
main_only=(.claude-plugin/marketplace.json)
repo=${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is not set}
out=${GITHUB_OUTPUT:-/dev/null}
dev=$(git rev-parse HEAD)
main=$(git rev-parse origin/main)

git ls-files -z -c -i --exclude-from=.mainignore | xargs -0 -r git rm -q --cached --
for file in "${main_only[@]}"; do
  if blob=$(git rev-parse -q --verify "$main:$file"); then
    git update-index --add --cacheinfo "100644,$blob,$file"
  fi
done
tree=$(git write-tree)
git reset -q

if [ "$tree" = "$(git rev-parse "$main^{tree}")" ]; then
  echo "main already has the files of dev $dev; nothing to deliver."
  printf 'sha=\nplugin_changed=false\n' >> "$out"
  exit 0
fi

message=$(git log -1 --format=%B "$dev" | git interpret-trailers --trailer "Delivered-from: $dev")
subject=$(printf '%s\n' "$message" | head -n 1)
body=$(printf '%s\n' "$message" | tail -n +3)
commit=$(printf '%s\n' "$message" | git commit-tree "$tree" -p "$main")
git push --force origin "$commit:refs/heads/deliver"

number=$(gh api "repos/$repo/pulls" -f title="$subject" -f head=deliver -f base=main \
  -f body="Delivers dev $dev to main. Opened and merged by deliver.yml." --jq .number)
# main's ruleset requires this check from GitHub Actions, so a PR made by hand cannot merge.
gh api "repos/$repo/statuses/$commit" -f state=success -f context=delivery \
  -f description="Made by deliver.yml from dev $dev" --silent
head=$(gh api -X PUT "repos/$repo/pulls/$number/merge" -f merge_method=squash \
  -f sha="$commit" -f commit_title="$subject" -f commit_message="$body" --jq .sha)
gh api -X DELETE "repos/$repo/git/refs/heads/deliver" --silent

if git diff --quiet "$main" "$commit" -- "$plugin_json"; then changed=false; else changed=true; fi
echo "Delivered dev $dev to main as $head through PR #$number (plugin.json changed: $changed)."
printf 'sha=%s\nplugin_changed=%s\n' "$head" "$changed" >> "$out"
