import tempfile
import unittest
from pathlib import Path
from tools.director_watch import Monitor,Snapshot,MARK,lock


class CheckInTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.tip=Snapshot('a'*40,'## RD-001\n## RD-002','cross','old')
        self.runs=[]

    def monitor(self,exit_code=0,push=False):
        def run(prompt):
            self.runs.append(prompt)
            if push:
                self.tip.replies+='\n'+MARK+self.tip.pin
                self.tip.sha='b'*40
            return exit_code
        return Monitor(self.root,lambda:self.tip,run)

    def start(self,monitor,**options):
        return monitor.check(**dict(dict(start=self.tip.pin,idle=True,minutes=10),**options))

    def test_dry_startup_and_idle(self):
        m=self.monitor()
        self.assertIn('RD-002',m.check(dry=True))
        self.assertFalse(m.file.exists())
        for opts in ({'idle':False},{'minutes':0},{'minutes':31},{'start':'stale'}):
            self.assertTrue(self.start(m,**opts).startswith('MANUAL'))
        self.assertFalse(self.runs)

    def test_push_restart_and_new_directive(self):
        m=self.monitor(push=True)
        self.assertTrue(self.start(m).startswith('PUSHED'))
        self.assertIn('a'*40,self.runs[0])
        self.tip.sha='c'*40
        self.tip.replies+='\nOwn commit'
        self.start(self.monitor())
        self.assertEqual(len(self.runs),1)
        self.tip.director+='\n## RD-003'
        self.start(self.monitor(push=True))
        self.assertEqual(len(self.runs),2)
        self.tip.cross+=' update'
        self.assertIn('MANUAL',m.check())

    def test_unpushed_response(self):
        self.assertIn('no pushed receipt',self.start(self.monitor()))
        self.assertIn('HOLD',self.start(self.monitor()))
        self.assertEqual(len(self.runs),1)
        self.tip.replies+='\n'+MARK+self.tip.pin
        self.assertIn('PUSHED',self.monitor().check())

    def test_quota_and_explicit_retry(self):
        self.assertIn('HOLD',self.start(self.monitor(exit_code=1)))
        self.start(self.monitor())
        self.assertEqual(len(self.runs),1)
        self.start(self.monitor(push=True),retry=True)
        self.assertEqual(len(self.runs),2)

    def test_lock_conflict(self):
        with lock(self.root):
            with self.assertRaises(SystemExit):
                lock(self.root)

    def test_block_and_proof(self):
        m=self.monitor()
        self.assertIn('BLOCKED',m.check(block=self.tip.pin))
        self.assertIn('HOLD',self.start(self.monitor()))
        self.tip.optimum=True
        self.assertIn('PAUSE',self.start(m,retry=True))
        self.assertTrue((self.root/'PAUSE').exists())
        self.assertFalse(self.runs)
