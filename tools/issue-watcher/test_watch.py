"""Tests for watch.py. Run: python3 -m unittest discover -s tools/issue-watcher"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import watch

ISSUE = {'number': 14, 'title': 'Assign Claude', 'url': 'https://github.com/o/r/issues/14'}


def row(sid, name='', kind='interactive', cwd='/home/u/dev/clawd-band'):
    return {'sessionId': sid, 'name': name, 'kind': kind, 'cwd': cwd}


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


class Run(unittest.TestCase):
    def setUp(self):
        self.state = Path(tempfile.mkdtemp()) / 'state.json'

    def run_once(self, issues, sessions, send_ok=True):
        calls = []

        def fake(cmd, **_):
            calls.append(cmd)
            if cmd[0] == 'gh':
                out = json.dumps(issues)
            elif 'find' in cmd:
                out = json.dumps({'sessions': sessions})
            else:
                out = json.dumps({'submitted': send_ok, 'status': 'queued'})
            return subprocess.CompletedProcess(cmd, 0, out, '')

        with mock.patch.object(watch.subprocess, 'run', side_effect=fake):
            code = watch.run('o/r', self.state, 'main', Path('/helper.py'))
        return code, [c for c in calls if 'send' in c]

    def test_sends_once_and_remembers(self):
        code, sends = self.run_once([ISSUE], [row('a')])
        self.assertEqual((code, len(sends)), (0, 1))
        self.assertIn('a', sends[0])
        _, sends = self.run_once([ISSUE], [row('a')])
        self.assertEqual(sends, [])

    def test_failed_send_is_retried_next_time(self):
        self.run_once([ISSUE], [row('a')], send_ok=False)
        _, sends = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sends), 1)

    def test_no_session_sends_nothing_and_keeps_the_issue_pending(self):
        self.run_once([ISSUE], [])
        _, sends = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sends), 1)

    def test_relabelled_issue_is_sent_again(self):
        self.run_once([ISSUE], [row('a')])
        self.run_once([], [row('a')])
        _, sends = self.run_once([ISSUE], [row('a')])
        self.assertEqual(len(sends), 1)


if __name__ == '__main__':
    unittest.main()
