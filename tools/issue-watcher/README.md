# Issue watcher

GitHub cannot assign an issue to Claude: only people can be assignees, and `claude[bot]` is an app. The `claude` label is the "assign to Claude" signal instead.

`watch.py` turns that label into a message for the Claude session running on this machine. Every 5 minutes a systemd user timer lists the open issues labelled `claude` with your `gh` login. The watcher sends each new one to the live Claude session whose folder is in this repo. It uses the message-claude helper (`~/.agents/skills/message-claude/scripts/claude_msg.py`). Interactive sessions come first; a background session is used only when no interactive one is open. When several are open, it picks the one named `main` (`--session-name`). With no clear choice, it sends nothing and tries again on the next run.

It writes nothing to GitHub. `~/.local/state/clawd-band/issue-watcher.json` records which issues were sent. When an issue loses the label it is forgotten, so labelling it again sends it again.

The receiving session has to accept peer messages (`crossSessionInbound`; see the message-claude skill).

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
