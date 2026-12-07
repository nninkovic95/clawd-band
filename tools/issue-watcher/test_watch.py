"""Tests for watch.py. Run: python3 -m unittest discover -s tools/issue-watcher"""
import json
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import watch

ISSUE = {'number': 14, 'title': 'Assign Claude', 'url': 'https://github.com/o/r/issues/14'}


def row(sid, name='', kind='interactive', cwd='/home/u/dev/clawd-band'):
    return {'sessionId': sid, 'name': name, 'kind': kind, 'cwd': cwd,
            'messagingSocketPath': f'/run/{sid}.sock'}


class PickSession(unittest.TestCase):
    def test_single_interactive_session_is_picked(self):
        rows = [row('a'), row('b', kind='bg')]
        self.assertEqual(watch.pick_session(rows, 'main')['sessionId'], 'a')

    def test_several_interactive_sessions_prefer_the_named_one(self):
        rows = [row('a', 'rework'), row('b', 'main')]
        self.assertEqual(watch.pick_session(rows, 'main')['sessionId'], 'b')

    def test_several_without_the_name_is_ambiguous(self):
        self.assertIsNone(watch.pick_session([row('a'), row('b')], 'main'))

    def test_without_interactive_a_single_background_session_is_picked(self):
        rows = [row('a', kind='background')]
        self.assertEqual(watch.pick_session(rows, 'main')['sessionId'], 'a')

    def test_without_interactive_several_background_prefer_the_named_one(self):
        rows = [row('a', 'rework', kind='background'), row('b', 'main', kind='background')]
        self.assertEqual(watch.pick_session(rows, 'main')['sessionId'], 'b')

    def test_without_interactive_several_unnamed_background_is_ambiguous(self):
        rows = [row('a', kind='background'), row('b', kind='background')]
        self.assertIsNone(watch.pick_session(rows, 'main'))

    def test_no_session_gives_none(self):
        self.assertIsNone(watch.pick_session([], 'main'))


class NewIssues(unittest.TestCase):
    def test_only_issues_not_yet_notified(self):
        issues = [ISSUE, {**ISSUE, 'number': 3}]
        self.assertEqual([i['number'] for i in watch.new_issues(issues, {14})], [3])

    def test_unlabelled_issues_leave_the_notified_set(self):
        self.assertEqual(watch.prune({3, 14}, [ISSUE]), {14})


class Message(unittest.TestCase):
    def test_names_number_title_and_link(self):
        text = watch.message(ISSUE, 'o/r')
        self.assertIn('#14', text)
        self.assertIn('Assign Claude', text)
        self.assertIn(ISSUE['url'], text)

    def test_says_it_comes_from_the_watcher_not_the_user(self):
        self.assertIn('issue watcher', watch.message(ISSUE, 'o/r').splitlines()[0])


def sockets_allowed():
    try:
        socket.socket(socket.AF_UNIX).close()
        return True
    except OSError:
        return False


class Discover(unittest.TestCase):
    """Sessions come from Claude Code's own records in ~/.claude/sessions."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.live = set()

    def record(self, key, sid, cwd='/home/u/dev/clawd-band', live=True, **extra):
        sock = f'/run/cc-socks/{key}.sock'
        if live:
            self.live.add(sock)
        data = {'sessionId': sid, 'name': 'main', 'cwd': cwd, 'kind': 'interactive',
                'messagingSocketPath': sock, 'peerProtocol': 1, 'pid': 1, **extra}
        (self.dir / f'{key}.json').write_text(json.dumps(data))
        return sock

    def discover(self):
        return watch.discover(self.dir, 'clawd-band', listening=lambda p: p in self.live)

    def test_live_session_is_found(self):
        sock = self.record('1', 'a')
        self.assertEqual([(r['sessionId'], r['messagingSocketPath']) for r in self.discover()],
                         [('a', sock)])

    def test_session_with_dead_socket_is_skipped(self):
        self.record('1', 'a', live=False)
        self.assertEqual(self.discover(), [])

    def test_session_in_another_repo_is_skipped(self):
        self.record('1', 'a', cwd='/home/u/dev/ferrite')
        self.assertEqual(self.discover(), [])

    def test_session_in_a_subfolder_of_the_repo_counts(self):
        self.record('1', 'a', cwd='/home/u/dev/clawd-band/tools')
        self.assertEqual(len(self.discover()), 1)

    def test_broken_records_are_skipped(self):
        (self.dir / '2.json').write_text('{not json')
        (self.dir / '3.json').write_text('[]')
        self.record('1', 'a', cwd=None)
        self.assertEqual(self.discover(), [])

    def test_other_peer_protocol_is_skipped(self):
        self.record('1', 'a', peerProtocol=2)
        self.record('2', 'b', peerProtocol=None)
        self.assertEqual(self.discover(), [])

    def test_missing_name_is_allowed(self):
        self.record('1', 'a', name=None)
        self.assertEqual(self.discover()[0]['name'], '')

    def test_missing_folder_gives_no_sessions(self):
        self.assertEqual(watch.discover(self.dir / 'nope', 'clawd-band'), [])


class Send(unittest.TestCase):
    def test_writes_one_user_message_line(self):
        path = Path(tempfile.mkdtemp()) / 's.sock'
        client = mock.MagicMock()
        with mock.patch.object(watch, 'check_socket'), \
                mock.patch.object(watch.socket, 'socket') as factory:
            factory.return_value.__enter__.return_value = client
            watch.send(path, 'hello')
        client.connect.assert_called_once_with(str(path))
        line = client.sendall.call_args.args[0].decode()
        self.assertTrue(line.endswith('\n'))
        self.assertEqual(json.loads(line),
                         {'type': 'user', 'message': {'role': 'user', 'content': 'hello'}})

    def test_refuses_a_path_that_is_not_a_socket(self):
        path = Path(tempfile.mkdtemp()) / 'file'
        path.write_text('')
        with self.assertRaises(OSError):
            watch.send(path, 'hello')

    @unittest.skipUnless(sockets_allowed(), 'Unix sockets are blocked here (Claude sandbox)')
    def test_real_socket_round_trip(self):
        path = Path(tempfile.mkdtemp()) / 's.sock'
        with socket.socket(socket.AF_UNIX) as server:
            server.bind(str(path))
            server.listen(1)
            self.assertTrue(watch.is_live(str(path)))
            server.accept()[0].close()
            watch.send(path, 'hello')
            conn, _ = server.accept()
            with conn:
                self.assertIn('hello', conn.makefile().readline())


class Run(unittest.TestCase):
    def setUp(self):
        self.state = Path(tempfile.mkdtemp()) / 'state.json'

    def run_once(self, issues, sessions, send_ok=True):
        sent = []

        def fake_gh(cmd, **_):
            return subprocess.CompletedProcess(cmd, 0, json.dumps(issues), '')

        def fake_send(path, text):
            if not send_ok:
                raise OSError('connection refused')
            sent.append((path, text))

        with mock.patch.object(watch.subprocess, 'run', side_effect=fake_gh), \
                mock.patch.object(watch, 'discover', return_value=sessions), \
                mock.patch.object(watch, 'send', side_effect=fake_send):
            code = watch.run('o/r', self.state, 'main', Path('/sessions'))
        return code, sent

    def test_sends_once_and_remembers(self):
        code, sent = self.run_once([ISSUE], [row('a')])
        self.assertEqual((code, len(sent)), (0, 1))
        self.assertEqual(sent[0][0], '/run/a.sock')
        self.assertIn('#14', sent[0][1])
        _, sent = self.run_once([ISSUE], [row('a')])
        self.assertEqual(sent, [])

    def test_failed_send_is_retried_next_time(self):
        self.run_once([ISSUE], [row('a')], send_ok=False)
        _, sent = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sent), 1)

    def test_no_session_sends_nothing_and_keeps_the_issue_pending(self):
        self.run_once([ISSUE], [])
        _, sent = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sent), 1)

    def test_relabelled_issue_is_sent_again(self):
        self.run_once([ISSUE], [row('a')])
        self.run_once([], [row('a')])
        _, sent = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sent), 1)


if __name__ == '__main__':
    unittest.main()
