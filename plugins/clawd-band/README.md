# clawd-band

A Claude Code mod that puts a band above the prompt: an animated pixel-art Clawd that acts out what Claude is doing, the weekly and five-hour usage bars with a countdown to each window's reset, and a context-window bar with a countdown until the prompt cache goes cold.

This page is written for the plugin directory's review: what the mod hooks, what it changes, what it runs and what it sends. The full guide, with screenshots, every option and every pose, is the [project README](https://github.com/nninkovic95/clawd-band#readme).

## What it changes

- **On screen, in the terminal only:** it draws the band above the prompt, draws an empty box in place of Claude Code's spinner (unless `keep_spinner` is on), and takes the effort pill out of the prompt's hint line (only when `show_model` is on, because the band's model line shows the effort). In the desktop app and the IDE extensions it changes nothing.
- **Nothing in the conversation:** it does not change a request, Claude's reply, a tool call or a tool's result, and it adds no tool calls.
- **Its own settings only:** it changes one of its own options (the `userConfig` fields in `plugin.json`, kept under `pluginConfigs` in `~/.claude/settings.json`) only when you press, pick or type in its `/clawd` panel. It sets no environment variable, no other setting, no permission mode and no Remote Control setting.
- **Its own store only:** it keeps the last usage reading and the last model and effort in Claude Code's plugin store, shared by your sessions on the machine. It writes no files.

## Hooks, and what each does with what it sees

| Event | What it reads | What it does | What it hands on |
| --- | --- | --- | --- |
| `session.start` | nothing | starts the band's one timer | the event unchanged, and the result unchanged |
| `session.measure` | the rate-limit readings | saves a new usage reading when a window moved | the event unchanged |
| `turn.start` | whether the turn is a subagent's | Clawd's pose: waiting | the event unchanged |
| `turn.step` | the kind of each part of the reply (thinking, text, tool call), a tool call's name, the model and effort, whether the reply reported usage | Clawd's pose, the model line, the cache countdown | every part of the stream as it came, in order, and the result unchanged. A subagent's stream is passed through without being read |
| `tool.call` | the tool's name, whether the call is a subagent's | holds the tool's pose while it runs | the call unchanged to the tool, and the tool's own result back. It never stands in for a tool, and if its own work fails, the call still goes on unchanged |
| `turn.complete` | the reason the turn ended, whether it was a subagent's | the ending pose; reads the usage again | the event unchanged |
| `command.run`, only `clawd` | nothing | opens its settings (see [Commands it runs](#commands-it-runs)) | it answers its own `/clawd` only; no other command reaches this hook |
| `ui.render`, only `Spinner` | the surface; whether the spinner's message mentions a compaction | Clawd's compacting pose; an empty box in the terminal | the element unchanged outside the terminal or with `keep_spinner` on |
| `ui.render`, only `PromptHint` | the hint line's text | removes the effort pill from it | the element with only that text changed, or unchanged |
| `ui.render`, only `AbovePrompt` | the band's width, whether a turn is running, whether a survey is showing | draws the band | the element unchanged outside the terminal, while a survey shows, or with everything turned off |
| `ui.render`, only `Pane` `clawd-settings` | Claude Code's list of settings rows, of which it uses its own | draws its own settings panel | its own panel |

It does not hook `AskUserQuestion`'s drawing, permission prompts, `config.set`, `agent.register`, `agent.spawn`, `fs.write`, or any network or process call.

## Commands it runs

One Claude Code command, and no shell, programs, tools, agents or MCP tools:

- When you type `/clawd`, it runs Claude Code's own `/plugin configure clawd-band@clawd-band`, which opens Claude Code's settings screen for this plugin. If that screen does not open (for example, the plugin was installed from another marketplace under another id), it opens its own settings panel instead.

It runs nothing else, at any time.

## What it sends, and where

It contacts one host, `api.anthropic.com`, with one request:

| Request | When | Sends | Gets back |
| --- | --- | --- | --- |
| `GET https://api.anthropic.com/api/oauth/usage` | Only while the band has no live usage reading: nothing saved yet, a saved reading more than five minutes old as the session loaded, or a window whose reset time has passed. A failed request is tried again after a minute, five times at most; a 429 ends the tries. Never when both usage bars are off. | Your own claude.ai sign-in, which Claude Code attaches through `$.session.authorize()` (the mod gets only a handle, never the token), and the header `anthropic-beta: oauth-2025-04-20`. No body. | Your five-hour and weekly usage percentages and reset times, what `/usage` shows |

The request is made through Claude Code's `$.http.fetch`, in `hooks/usage/account.ts`. It reads no key, token or secret from your machine, no files and no environment variables. Where `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` is set, Claude Code refuses the request; a session that uses an API key makes none.

Nothing from the conversation, your files or your settings is sent. No telemetry, no analytics, no third parties. The full privacy policy is the [Privacy section](https://github.com/nninkovic95/clawd-band#privacy) of the project README.

## Notes on the code

- **Checking values it did not make (the reflective code):** a value read back from the plugin store (written by another session or an earlier version), the usage request's answer, and the mod's own option values are each checked field by field (is it an object, is the field there, is it a number or a string) before use, in `hooks/state.ts`, `hooks/usage/account.ts` and `hooks/settings.ts`. A value that fails is treated as no reading, or as the option's default. `Object.entries` and `Object.hasOwn` are used on the mod's own constant tables (colours and props in `hooks/sprite.ts`, theme colours in `hooks/settings.ts`).
- **Promises:** `.then` is used only as the ordinary promise method. The mod has no `Proxy` and no `then` of its own.
- **The timer:** one `$.clock.every` drives Clawd's frames and the countdowns; it draws, and calls nothing outside Claude Code.

## Install

At the prompt of a Claude Code terminal session:

```
/plugin install clawd-band --marketplace nninkovic95/clawd-band
```

Then type `/clawd` for the settings. Requirements, every option and troubleshooting are in the [project README](https://github.com/nninkovic95/clawd-band#readme).

## Support

- Questions and bugs: [GitHub issues](https://github.com/nninkovic95/clawd-band/issues).
- Security problems: report them privately, as [SECURITY.md](https://github.com/nninkovic95/clawd-band/blob/main/SECURITY.md) says.

Clawd is the Claude Code mascot. This is an unofficial community project, not affiliated with or endorsed by Anthropic. Licence: [MIT](https://github.com/nninkovic95/clawd-band/blob/main/LICENSE).
