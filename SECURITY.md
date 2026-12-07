# Security policy

## Supported versions

Only the newest release of clawd-band gets fixes. Update through `/plugin` before you report, in case the issue is already fixed.

## Reporting a vulnerability

Report it privately through GitHub: [Report a vulnerability](https://github.com/nninkovic95/clawd-band/security/advisories/new) (the repository's **Security** tab, then **Report a vulnerability**). Do not open a public issue for a security problem.

Please include:

- the clawd-band version and the Claude Code version (`claude --version`)
- what an attacker could do, and the steps to show it
- whether the problem is in clawd-band or in Claude Code's mod API

The maintainer aims to acknowledge a report within seven days, and to tell you what will be done and when. Once a fix is released, the advisory is published with credit to you unless you ask otherwise.

A problem in Claude Code itself, rather than in this plugin, belongs with Anthropic: see [Anthropic's responsible disclosure policy](https://www.anthropic.com/responsible-disclosure-policy).

## What is in scope

The plugin's code under `plugins/clawd-band/`: what it reads from the session, what it keeps in the plugin store, and its one request to `api.anthropic.com` (see [Endpoints](README.md#endpoints) and [Privacy](README.md#privacy)). The developer tools in `scripts/` (on the `dev` branch) and the GitHub workflows are in scope too, though the plugin never runs them.
