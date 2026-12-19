import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.director_watch import Controller, Snapshot, MARK, child, lock, prepare


class ControllerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tip = Snapshot('a'*40, '## RD-005\n', 'cross', '')
        self.allocate(6)
        self.started = []
        self.receipt = True
        self.rc = 0

    def allocate(self, n):
        self.tip.director += (
            f'\n## RD-{n:03}\nAllocation ID RD-{n:03}-R{n+3}: up to 12 CPU-minutes '
            'per specialist, at most two proof specialists.\n')

    def runner(self, prompt, end, stop):
        self.assertFalse(stop())
        self.assertLessEqual(end-time.monotonic(), 720)
        self.started.append(prompt)
        if self.receipt:
            self.tip.replies += '\n'+'\n'.join(prompt.splitlines()[-2:])
        return self.rc

    def controller(self, runs=2, minutes=15, seconds=3000):
        return Controller(self.root, lambda:self.tip, self.runner, runs, minutes,
                          time.monotonic()+seconds, lambda sha:None, lambda:None)

    def test_new_id_only_and_restart(self):
        c = self.controller()
        self.assertIn('PUSHED',c.step())
        self.assertIn(MARK+self.tip.pin,self.tip.replies)
        self.tip.cross += ' commentary'
        self.tip.sha = 'b'*40
        self.tip.director += 'more comments'
        self.assertIn('WAIT',self.controller().step())
        self.tip.director += '\n## RD-007\nReview only'
        self.assertIn('WAIT',c.step())
        self.allocate(8)
        self.assertIn('PUSHED',c.step())
        self.allocate(9)
        self.assertIn('STOP',c.step())
        self.assertEqual(len(self.started),2)

    def test_missing_push_sticky_across_allocations(self):
        self.receipt = False
        self.assertIn('HOLD',self.controller().step())
        self.allocate(7)
        self.assertIn('HOLD',self.controller().step())
        self.assertEqual(len(self.started),1)

    def test_quota_and_restart(self):
        self.rc = 1
        self.receipt = False
        self.assertIn('HOLD',self.controller().step())
        self.assertIn('HOLD',self.controller().step())
        self.assertEqual(len(self.started),1)

    def test_pause_proof_expiry(self):
        self.assertIn('STOP',self.controller(seconds=-1).step())
        self.tip.optimum = True
        self.assertIn('STOP',self.controller().step())
        self.tip.optimum = False
        self.assertIn('STOP',self.controller().step())
        (self.root/'PAUSE').unlink()
        self.tip.director += '\nPAUSE'
        self.assertIn('STOP',self.controller().step())
        self.assertFalse(self.started)

    def test_ambiguous_and_dirty(self):
        c = self.controller()
        c.sync = prepare
        with patch('tools.director_watch.git',side_effect=['common','linked','codex/director-test','dirty']):
            with self.assertRaises(ValueError):
                c.step()
        self.allocate(6)
        with self.assertRaises(ValueError):
            c.step()
        self.assertFalse(self.started)

    def test_session_deadline_and_operator_limit(self):
        c = self.controller(minutes=4,seconds=30)
        self.assertIn('PUSHED',c.step())
        self.assertIn('4 CPU minutes',self.started[0])
        self.assertRegex(self.started[0],r'within (?:2[0-9]|30) wall seconds')

    def test_real_process_stop_with_dummy_runner(self):
        with lock(self.root) as handle:
            for delay, pause in [(0.05,False),(60,True)]:
                rc = child('fake',time.monotonic()+delay,handle,lambda:pause,
                           [sys.executable,'-c','import time; time.sleep(90)'])
                self.assertEqual(rc,124)

    def test_real_handoff_and_cross_repo_update(self):
        self.tip.director = Path('coordination/DIRECTOR.md').read_text().split('## RD-005 —')[0] + (
            '## RD-005 — review\nAllocation ID RD-005-R8: up to 15 CPU-minutes per specialist, '
            'at most two proof specialists, no external costs.')
        pin = self.tip.pin
        self.tip.replies = MARK+pin+'\nAllocation-receipt: RD-005-R8 '+pin
        self.tip.cross += ' evidence'
        self.assertIn('WAIT',self.controller().step())
        self.assertFalse(self.started)

    def test_tip_changes_during_sync(self):
        c = self.controller()
        c.sync = lambda sha:setattr(self.tip,'sha','f'*40)
        self.assertIn('STOP',c.step())
        self.assertFalse(self.started)

    def test_cli_missing_before_reservation(self):
        c = self.controller()
        c.check_cli = lambda: (_ for _ in ()).throw(FileNotFoundError('codex'))
        with self.assertRaises(FileNotFoundError):
            c.step()
        self.assertFalse(c.file.exists())
        self.assertFalse(self.started)

    def test_bundled_cli_from_terminal(self):
        from tools.director_watch import cli, preflight
        with patch.dict('os.environ',{'PATH':'/nonexistent'},clear=True), \
             patch('tools.director_watch.BUNDLED_CLI',Path(sys.executable)):
            self.assertEqual(cli(),sys.executable)
            with patch('tools.director_watch.subprocess.check_output',return_value='v1'), \
                 patch('tools.director_watch.subprocess.run') as help_cmd:
                self.assertEqual(preflight(),sys.executable)
                self.assertEqual(help_cmd.call_args.args[0],[sys.executable,'exec','--help'])
            with patch.dict('os.environ',{'CODEX_BIN':'/missing/codex'}):
                with self.assertRaises(FileNotFoundError):
                    cli()

    def test_reconcile_only_exact_remote_pair(self):
        self.receipt = False
        self.assertIn('HOLD',self.controller().step())
        pin = self.tip.pin
        self.tip.replies = MARK+pin+'\nAllocation-receipt: RD-006-R9 '+'b'*64
        self.assertIn('HOLD',self.controller().step())
        self.tip.replies += '\nAllocation-receipt: RD-006-R9 '+pin
        self.tip.cross += ' later'
        self.assertIn('WAIT',self.controller().step())
        self.assertEqual(self.controller().ledger['RD-006-R9']['status'],'pushed')
        self.assertEqual(len(self.started),1)

    def test_exec_uses_absolute_fallback_with_empty_path(self):
        from tools.director_watch import child
        executable = self.root/'mock codex'
        executable.write_text('#!/bin/sh\n[ "$1" = exec ] && [ "$2" = fixture ]\n')
        executable.chmod(0o700)
        with patch.dict('os.environ',{'PATH':'/missing'},clear=True), \
             patch('tools.director_watch.BUNDLED_CLI',executable), lock(self.root) as handle:
            self.assertEqual(child('fixture',time.monotonic()+10,handle,lambda:False),0)
