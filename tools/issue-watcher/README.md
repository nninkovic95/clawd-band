# Issue watcher

GitHub cannot assign an issue to Claude: only people can be assignees, and `claude[bot]` is an app. The `claude` label is the "assign to Claude" signal instead.

`watch.py` turns that label into a message for the Claude session running on this machine. Every 5 minutes a systemd user timer lists the open issues labelled `claude` with your `gh` login. The watcher sends each new one to the live Claude session whose folder is in this repo.

It talks to that session directly, peer to peer: no skill, no helper program, and it never starts a session or uses the GitHub Actions bot. It reads Claude Code's session records (`~/.claude/sessions/*.json`, or `$CLAUDE_CONFIG_DIR/sessions`; change it with `--sessions-dir`) and keeps the sessions whose folder is in this repo and whose messaging socket is live and owned by you. It writes the issue as one user message to that socket. The message starts with a line saying it comes from the watcher, not from you. Only sessions with peer protocol 1 are used. There is no reply or receipt: a message counts as sent once the socket takes it, even if the session then drops it. To send an issue again, remove the `claude` label, wait for one run, and add it back.

Interactive sessions come first; a background session is used only when no interactive one is open. When several are open, it picks the one named `main` (`--session-name`). With no clear choice, it sends nothing and tries again on the next run.

It writes nothing to GitHub. `~/.local/state/clawd-band/issue-watcher.json` records which issues were sent. When an issue loses the label it is forgotten, so labelling it again sends it again.

The receiving session may have to accept peer messages. If nothing arrives, set `"crossSessionInbound": "accept"` in your Claude settings. Whether this is needed has not been tested, and no settings file on this machine sets it yet.

## Install

Run each line in a plain terminal, not inside Claude: the watcher needs your `gh` login.

```
mkdir -p ~/.config/systemd/user
cp tools/issue-watcher/clawd-issue-watcher.service tools/issue-watcher/clawd-issue-watcher.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now clawd-issue-watcher.timer
```

Run it once by hand: `systemctl --user start clawd-issue-watcher.service`. Its log: `journalctl --user -u clawd-issue-watcher`.

## Test

```
python3 -B -m unittest discover -s tools/issue-watcher
```
