#!/usr/bin/env python3
"""Tell the local Claude session when an issue gets the `claude` label.

GitHub cannot assign an issue to Claude, so the `claude` label is the "assign to Claude"
signal. Run outside Claude's sandbox (a systemd user timer), this lists the open issues
with that label using the user's `gh` login. It sends each new issue to the live Claude
session in this repo (interactive first). It finds sessions in Claude Code's own records
(~/.claude/sessions/*.json) and writes one user message to the session's messaging socket:
peer to peer, no skill and no extra program. It writes nothing to GitHub. A local state
file records which issues were sent. An issue that loses the label is forgotten, so labelling it again sends it again.
"""
import argparse
import json
import os
import socket
import stat
import subprocess
import sys
from pathlib import Path

REPO = 'nninkovic95/clawd-band'
PEER_PROTOCOL = 1
SESSIONS = Path(os.environ.get('CLAUDE_CONFIG_DIR', Path.home() / '.claude')) / 'sessions'
STATE = Path(os.environ.get('XDG_STATE_HOME', Path.home() / '.local/state')) \
    / 'clawd-band/issue-watcher.json'


def pick_session(rows, preferred_name):
    """The session to notify, or None when there is none or the choice is unclear.

    Interactive sessions come first; background ones count only when no interactive one is open.
    """
    interactive = [r for r in rows if r.get('kind', 'interactive') == 'interactive']
    candidates = interactive or rows
    if len(candidates) == 1:
        return candidates[0]
    named = [r for r in candidates if r.get('name') == preferred_name]
    return named[0] if len(named) == 1 else None


def check_socket(path):
    """Raise unless `path` is a Unix socket (not a link) owned by this user."""
    info = os.lstat(path)
    if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.getuid():
        raise OSError(f'{path} is not a socket owned by this user')


def is_live(path):
    """Whether a Claude session listens on the socket at `path`."""
    try:
        check_socket(path)
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(2)
            client.connect(str(path))
        return True
    except OSError:
        return False


def discover(sessions_dir, repo_name, listening=is_live):
    """Live Claude sessions whose folder is in the repo, from Claude Code's session records.

    Only peer protocol 1 is accepted: the message line `send` writes is known for that one.
    """
    rows = []
    for file in sorted(Path(sessions_dir).glob('*.json')):
        try:
            record = json.loads(file.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(record, dict) or record.get('peerProtocol') != PEER_PROTOCOL:
            continue
        row = {key: record.get(key) for key in ('sessionId', 'cwd', 'kind', 'messagingSocketPath')}
        if not all(isinstance(value, str) and value for value in row.values()):
            continue
        row['name'] = record.get('name') if isinstance(record.get('name'), str) else ''
        if repo_name in Path(row['cwd']).parts and listening(row['messagingSocketPath']):
            rows.append(row)
    return rows


def send(path, text):
    """Write one user message to a session's messaging socket. There is no acknowledgment."""
    check_socket(path)
    line = json.dumps({'type': 'user', 'message': {'role': 'user', 'content': text}}) + '\n'
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(5)
        client.connect(str(path))
        client.sendall(line.encode())


def new_issues(issues, notified):
    return [i for i in issues if i['number'] not in notified]


def prune(notified, issues):
    """Forget issues that no longer carry the label, so a new label sends them again."""
    return notified & {i['number'] for i in issues}


def message(issue, repo):
    return ('[From the clawd-band issue watcher, a script on this machine, not the user]\n'
            f'Issue #{issue["number"]} in {repo} was labelled `claude`: {issue["title"]}\n'
            f'{issue["url"]}\n\n'
            'Read it with `gh issue view` and say what you would do; '
            'wait for the user before changing anything.')


def call(cmd):
    result = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                            timeout=90)
    if result.returncode:
        raise RuntimeError(f'{cmd[0]} failed: {result.stderr.strip() or result.stdout.strip()}')
    return json.loads(result.stdout)


def load(state):
    try:
        return set(json.loads(state.read_text()).get('notified', []))
    except (OSError, ValueError):
        return set()


def save(state, notified):
    state.parent.mkdir(parents=True, exist_ok=True)
    tmp = state.with_suffix('.tmp')
    tmp.write_text(json.dumps({'notified': sorted(notified)}))
    tmp.replace(state)


def run(repo, state, preferred_name, sessions_dir):
    issues = call(['gh', 'issue', 'list', '-R', repo, '--label', 'claude', '--state', 'open',
                   '--json', 'number,title,url'])
    notified = prune(load(state), issues)
    pending = new_issues(issues, notified)
    if pending:
        repo_name = repo.split('/')[-1]
        rows = discover(sessions_dir, repo_name)
        session = pick_session(rows, preferred_name)
        if session is None:
            print(f'{len(pending)} issue(s) waiting; no single {repo_name} session '
                  f'(name one "{preferred_name}")', file=sys.stderr)
        else:
            for issue in pending:
                try:
                    send(session['messagingSocketPath'], message(issue, repo))
                except OSError as exc:
                    print(f'#{issue["number"]} not sent: {exc}', file=sys.stderr)
                    continue
                notified.add(issue['number'])
                print(f'sent #{issue["number"]} to {session["sessionId"]}')
    save(state, notified)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default=REPO)
    parser.add_argument('--state', type=Path, default=STATE)
    parser.add_argument('--session-name', default='main',
                        help='session to pick when several interactive ones are open')
    parser.add_argument('--sessions-dir', type=Path, default=SESSIONS)
    args = parser.parse_args()
    try:
        return run(args.repo, args.state, args.session_name, args.sessions_dir)
    except (RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
