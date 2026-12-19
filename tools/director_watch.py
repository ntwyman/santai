"""Foreground GitHub check-in. No model is started by polling."""
import argparse
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
FILES = ('DIRECTOR.md', 'CROSS_REPO.md')
MARK = 'Director-receipt: '
POLL = 300


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=60,
                                   env={**os.environ, 'GIT_TERMINAL_PROMPT':'0'}).strip()


@dataclass
class Snapshot:
    sha: str
    director: str
    cross: str
    replies: str
    optimum: bool = False

    @property
    def ids(self):
        return ','.join(re.findall(r'^## (RD-\d+)\b', self.director, re.M))

    @property
    def pin(self):
        return hashlib.sha256((self.director+'\0'+self.cross).encode()).hexdigest()

    def answered(self):
        return MARK+self.pin in self.replies.splitlines()


def fetch(https=False):
    origin = git('remote', 'get-url', 'origin')
    if origin not in ('git@github.com:ntwyman/santai.git','https://github.com/ntwyman/santai.git'):
        raise ValueError('Check origin manually before polling.')
    source = 'https://github.com/ntwyman/santai.git' if https else 'origin'
    git('fetch','--no-tags','--no-write-fetch-head',source,
        'refs/heads/main:refs/remotes/origin/main')
    sha = git('rev-parse','refs/remotes/origin/main')
    proof=json.loads(git('show',sha+':solutions/incumbent_metadata.json'))
    pause=(proof.get('optimality')!='not_proved' or
           proof['lower_bound_minutes']>=proof['total_cost_minutes'])
    return Snapshot(sha, *(git('show',sha+':coordination/'+f) for f in (*FILES,'CODEX.md')), pause)


class Monitor:
    def __init__(self, directory, remote, runner):
        self.directory = Path(directory)
        self.file = self.directory/'state.json'
        self.remote = remote
        self.runner = runner

    def save(self, state):
        tmp = self.file.with_suffix('.tmp')
        tmp.write_text(json.dumps(state,sort_keys=True)+'\n')
        tmp.replace(self.file)

    def check(self, *, dry=False, start=None, idle=False, minutes=0, retry=False, block=None):
        item = self.remote()
        if not item.ids:
            raise ValueError('Missing RD headings. Review manually.')
        state = json.loads(self.file.read_text()) if self.file.exists() else {}
        key = item.pin
        label = f'{item.ids} main={item.sha} pin={key}'
        if item.optimum:
            if not dry:
                (self.directory/'PAUSE').touch()
            return 'PAUSE review certificate on main '+label
        if item.answered():
            if not dry and state.get(key)!='pushed':
                state[key]='pushed'
                self.save(state)
            return 'PUSHED '+label
        if state.get(key)=='pushed':
            return 'REVIEW missing prior remote receipt '+label
        if block and block!=key:
            return 'HOLD stale block pin '+label
        if block==key and not dry:
            state[key]='blocked'
            self.save(state)
            return 'BLOCKED by operator '+label
        if state.get(key) and not retry:
            return 'HOLD '+state[key]+' '+label
        if dry or start!=key or not idle or not 1<=minutes<=30:
            return 'MANUAL review required '+label
        # Persist before a child starts. A crash, quota or failed push never loops.
        state[key]='pending-or-failed'
        self.save(state)
        prompt=(f'Read pin {item.sha} on origin/main, directives {item.ids}, digest {key}. '
                'Follow AGENTS.md. Read DIRECTOR.md, CROSS_REPO.md and previous replies. '
                'Only address outstanding approved guidance. Stop if superseded. '
                f'At most {minutes} CPU-minutes per specialist within the remaining approved '
                'budget. Stop after two unsuccessful batches or a proved optimum. '
                'Preserve edits. Validate, update coordination/STATUS.md and append a dated '
                'coordination/CODEX.md reply with this exact standalone line, commit and push:\n'
                +MARK+key)
        if self.runner(prompt)!=0:
            return 'HOLD runner failed or quota unavailable '+label
        latest=self.remote()
        if MARK+key not in latest.replies.splitlines():
            return 'HOLD no pushed receipt '+label
        state[key]='pushed'
        self.save(state)
        return 'PUSHED '+label


def launch(prompt, handle):
    # Keep the lock across an unexpected parent exit until the child exits.
    return subprocess.run(['codex','exec',prompt],cwd=ROOT,stdin=subprocess.DEVNULL,
                          pass_fds=(handle.fileno(),)).returncode


def lock(directory):
    directory.mkdir(parents=True,exist_ok=True)
    handle=(directory/'leader.lock').open('a')
    try:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        raise SystemExit('Another supervisor or supervised run owns this checkout.')
    return handle


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--watch',action='store_true')
    mode.add_argument('--start',metavar='PIN')
    mode.add_argument('--blocked',metavar='PIN')
    mode.add_argument('--dry-run',action='store_true')
    parser.add_argument('--https',action='store_true')
    parser.add_argument('--confirm-idle',action='store_true')
    parser.add_argument('--cpu-minutes',type=int,default=0)
    parser.add_argument('--retry',action='store_true')
    args=parser.parse_args()
    if args.start and (not args.confirm_idle or not 1<=args.cpu_minutes<=30):
        parser.error('Manual start requires confirmed exclusive idleness and 1–30 approved CPU minutes.')
    if args.retry and not args.start:
        parser.error('Retry requires a manual start.')
    directory=Path(git('rev-parse','--path-format=absolute','--git-common-dir'))/'director-watch'
    with lock(directory) as handle:
        monitor=Monitor(directory,lambda:fetch(args.https),lambda prompt:launch(prompt,handle))
        failures=0
        previous=None
        while True:
            if (directory/'PAUSE').exists():
                print('Paused by operator or proof. Review manually.')
                return
            try:
                result=monitor.check(dry=not (args.watch or args.start or args.blocked),
                    start=args.start,idle=args.confirm_idle,minutes=args.cpu_minutes,
                    retry=args.retry,block=args.blocked)
                failures=0
            except (ValueError,OSError,subprocess.SubprocessError) as exc:
                failures+=1
                result='HOLD '+type(exc).__name__+' — inspect Git, runner or local state'
            # Omit main SHA from the change key so unrelated pushes stay quiet.
            signature=re.sub(r'main=[0-9a-f]+ ','',result)
            if signature!=previous:
                print(result,flush=True)
                if args.watch:
                    log=directory/'watch.log'
                    if log.exists() and log.stat().st_size>=65536:
                        log.replace(directory/'watch.old')
                    with log.open('a') as f:
                        print(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),result,file=f)
                previous=signature
            if not args.watch:
                if result.startswith('HOLD') or (args.start and not result.startswith('PUSHED')):
                    raise SystemExit(1)
                return
            time.sleep(min(3600,POLL*2**min(4,failures)))


if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped.')
