"""Exercise the real Git handoff against a temporary bare remote only."""
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import director_watch as watch


class PublicationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.repo = root/'work'
        self.origin = root/'origin.git'
        subprocess.run(['git','init','-q','--bare',self.origin],check=True)
        subprocess.run(['git','init','-q','-b','codex/director-test',self.repo],check=True)
        p = patch.object(watch,'ROOT',self.repo)
        p.start()
        self.addCleanup(p.stop)
        git = watch.git
        git('config','user.email','test@example.invalid')
        git('config','user.name','Local test')
        git('config','commit.gpgsign','false')
        git('remote','add','origin',str(self.origin))
        self.coord = self.repo/'coordination'
        self.coord.mkdir()
        for filename in ['STATUS.md','CODEX.md']:
            (self.coord/filename).write_text('Old handoff\n')
        git('add','coordination')
        git('commit','-qm','start')
        git('push','-q','origin','HEAD:main')
        self.start = git('rev-parse','HEAD')
        self.name = 'RD-008-R11'
        self.approve = True
        self.unexpected = False
        self.bad_source = False
        self.controller = watch.Controller(root,self.snapshot,self.worker,1,10,
            time.monotonic()+600,lambda sha:None,lambda:None,
            lambda item,name:watch.publish_handoff(item,name,False))

    def snapshot(self):
        sha = watch.git('rev-parse','origin/main')
        return watch.Snapshot(sha,'## RD-008\nAllocation ID RD-008-R11: up to 10 CPU-minutes per specialist, at most two proof specialists.',
                              'cross',watch.git('show',sha+':coordination/CODEX.md'))

    def worker(self, prompt, deadline, stop):
        # Local writes only. No Git operations by the child.
        report = self.repo/'research/math/r11'
        report.mkdir(parents=True)
        (report/'README.md').write_text('Evidence\n')
        (report/'trace.txt').write_bytes(b'1  2 3 \n\n4 5\t\n\n')
        if self.bad_source:
            (report/'check.py').write_bytes(b'pass  \n')
        (self.coord/'STATUS.md').write_text('Complete\n')
        with (self.coord/'CODEX.md').open('a') as out:
            if self.approve:
                print(next(x for x in prompt.splitlines() if x.startswith('Controller-ready:')),file=out)
            print(*prompt.splitlines()[-2:],sep='\n',file=out)
        if self.unexpected:
            (self.repo/'other.txt').write_text('local only')
        return 0

    def test_end_to_end(self):
        self.assertTrue(self.controller.step().startswith('PUSHED'))
        self.assertNotEqual(self.start,self.snapshot().sha)
        self.assertTrue(self.snapshot().answered())
        self.assertEqual((self.repo/'research/math/r11/trace.txt').read_bytes(),
                         b'1  2 3\n\n4 5\n')
        self.assertFalse(watch.git('status','--porcelain'))
        self.assertEqual(self.controller.ledger[self.name]['status'],'pushed')

    def test_blocker_is_held(self):
        self.approve = False
        with self.assertRaisesRegex(ValueError,'approval'):
            self.controller.step()
        self.assertEqual(self.start,self.snapshot().sha)
        self.assertFalse(watch.git('diff','--cached','--name-only'))

    def test_extra_file_is_held(self):
        self.unexpected = True
        with self.assertRaisesRegex(ValueError,'Unexpected'):
            self.controller.step()
        self.assertEqual(self.start,self.snapshot().sha)
        self.assertFalse(watch.git('diff','--cached','--name-only'))

    def test_code_whitespace_still_holds_with_path(self):
        self.bad_source = True
        with self.assertRaisesRegex(ValueError,'check.py:1: trailing whitespace'):
            self.controller.step()
        self.assertEqual(self.start,self.snapshot().sha)
        self.assertEqual((self.repo/'research/math/r11/check.py').read_bytes(),b'pass  \n')
