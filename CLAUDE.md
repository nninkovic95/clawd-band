# clawd-band

## Branches

Branch from `dev` and open pull requests against `dev`. `main` is what the marketplace installs: `.github/workflows/deliver.yml` merges each push to `dev` into it through a pull request, without the files `.mainignore` lists, and `main`'s ruleset takes no direct pushes. A file belongs on `main` only when the marketplace install or a workflow GitHub reads from `main` needs it; anything else goes in `.mainignore`. The marketplace file lives on `main` only (README, Development, says how to restore it in a local clone).

## Agent skills

### Issue tracker

Issues live in GitHub Issues on `nninkovic95/clawd-band`, worked with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
