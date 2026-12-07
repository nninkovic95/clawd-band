#!/usr/bin/env bash
# Puts the `in-progress` label on the run's issue or pull request (`add`) or takes it off
# (`remove`), so the issue list shows what an agent is working on.
# Never fails the run: a missing label only gives a warning.
# Needs GH_TOKEN with `issues: write` and ITEM_NUMBER in the env.
set -uo pipefail

n="${ITEM_NUMBER:-}"
if [ -z "$n" ]; then
  echo "No issue or pull request number on this event; nothing to label."
  exit 0
fi

case "${1:-}" in
  add)
    gh api "repos/$GITHUB_REPOSITORY/issues/$n/labels" -f 'labels[]=in-progress' > /dev/null ||
      echo "::warning::Could not add the in-progress label to #$n."
    ;;
  remove)
    # A 404 means the label was already gone.
    gh api -X DELETE "repos/$GITHUB_REPOSITORY/issues/$n/labels/in-progress" > /dev/null 2>&1 || true
    ;;
  *)
    echo "usage: in-progress.sh add|remove" >&2
    exit 2
    ;;
esac
