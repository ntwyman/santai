"""Foreground GitHub check-in. No model is started by polling."""
import argparse
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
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


BUNDLED_CLI = Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/'
                   'CodexCLI.app/Contents/MacOS/codex')


def cli():
    """Resolve from the operator's environment, including a Terminal without Codex on PATH."""
    override = os.environ.get('CODEX_BIN')
    if override:
        path = Path(override).expanduser()
        if not path.is_absolute():
            raise ValueError('CODEX_BIN must be an absolute executable path')
    else:
        path = Path(shutil.which('codex') or BUNDLED_CLI)
    if not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK):
        raise FileNotFoundError('Codex CLI unavailable. Set CODEX_BIN to its absolute path '
                                'and run --check-cli before starting.')
    return str(path)


def preflight():
    path = cli()
    version = subprocess.check_output([path,'--version'], text=True, timeout=15,
                                      stdin=subprocess.DEVNULL).strip()
    subprocess.run([path,'exec','--help'],check=True,timeout=15,stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL)
    print('CLI',path,version,flush=True)
    return path


def launch(prompt, handle):
    # Keep the lock across an unexpected parent exit until the child exits.
    return subprocess.run([cli(),'exec',prompt],cwd=ROOT,stdin=subprocess.DEVNULL,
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


ALLOCATION = re.compile(
    r'^Allocation ID (RD-\d+-R\d+): up to ([1-9]\d?) CPU-minutes per specialist, '
    r'at most (one|two|1|2) (?:proof )?specialists?\b', re.M)


def allocation(item):
    """Accept only the latest section and a single unambiguous budget line."""
    sections = re.split(r'^## (RD-\d+)\b', item.director, flags=re.M)
    if len(sections)<3:
        raise ValueError('No director section')
    section, body = sections[-2:]
    if not re.search(r'^Allocation ID ', body, re.M):
        return None
    rows = ALLOCATION.findall(body)
    if len(rows)!=1 or len(re.findall(r'^Allocation ID ',body,re.M))!=1:
        raise ValueError('Review allocation format manually')
    name, minutes, count = rows[0]
    if name.split('-R')[0]!=section or item.director.count('Allocation ID '+name+':')!=1:
        raise ValueError('Mismatched or duplicate allocation')
    return name, int(minutes), 2 if count in ('two','2') else 1


def prepare(sha):
    common = git('rev-parse','--path-format=absolute','--git-common-dir')
    if (git('rev-parse','--absolute-git-dir')==common or
            not git('branch','--show-current').startswith('codex/director-') or
            git('status','--porcelain','--untracked-files=all')):
        raise ValueError('Need a dedicated clean linked worktree on codex/director-*')
    if git('diff','--name-only','HEAD',sha,'--','tools/director_watch.py','AGENTS.md'):
        raise ValueError('Review supervisor or operating instruction changes manually')
    if git('rev-parse','HEAD')!=git('merge-base','HEAD',sha):
        raise ValueError('Diverged or unpublished work')
    git('merge','--ff-only','--no-overwrite-ignore',sha)
    if git('rev-parse','HEAD')!=sha or git('status','--porcelain'):
        raise ValueError('Checkout changed during preparation')


def paused(item):
    return item.optimum or re.search(r'^PAUSE\b', item.director.split('\n## RD-')[-1], re.M)


def child(prompt, deadline, handle, stop, command=None):
    """One foreground-owned process group. Do not store child output."""
    if stop() or time.monotonic()>=deadline:
        return 124
    # This controller is single threaded. Keep any tighter inherited limit.
    def cap_cpu():
        limits = resource.getrlimit(resource.RLIMIT_CPU)
        seconds = max(1,int(deadline-time.monotonic()))
        cap = min([seconds]+[x for x in limits if x!=resource.RLIM_INFINITY])
        resource.setrlimit(resource.RLIMIT_CPU,(cap,cap))

    def expired(*args):
        raise TimeoutError('Controller deadline reached')

    proc = subprocess.Popen(command or [cli(),'exec',prompt], cwd=ROOT,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True, preexec_fn=cap_cpu, pass_fds=(handle.fileno(),))
    previous = signal.signal(signal.SIGALRM,expired)
    try:
        signal.setitimer(signal.ITIMER_REAL,max(0.001,deadline-time.monotonic()))
        while proc.poll() is None:
            if time.monotonic()>=deadline or stop():
                return 124
            try:
                proc.wait(timeout=min(1,max(0,deadline-time.monotonic())))
            except subprocess.TimeoutExpired:
                pass
        return proc.returncode
    except TimeoutError:
        return 124
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        signal.signal(signal.SIGALRM,previous)
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
                # Bound the grace period for the controller's child.
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
            except ProcessLookupError:
                proc.wait()
            except PermissionError:
                proc.kill()
                proc.wait()
                raise


def publish_handoff(item, name, https):
    """Publish only a completed, pinned, local research handoff under the leader lock."""
    if git('rev-parse','HEAD')!=item.sha or not git('branch','--show-current').startswith('codex/director-'):
        raise ValueError('Controller branch or commit changed')
    if git('diff','--cached','--name-only'):
        raise ValueError('Unexpected staged changes')
    # Do not strip leading status bytes or interpret quoted path names.
    raw = subprocess.check_output(['git','status','--porcelain=v1','-z','--untracked-files=all'],
                                  cwd=ROOT,timeout=30).decode()
    paths = []
    handoff = {'coordination/CODEX.md','coordination/STATUS.md'}
    round_number = int(name.split('-R')[1])
    allowed = re.compile(r'(?:research|solvers/experiments)/(?:lead|math|exact)/r'
                         +str(round_number)+r'/[A-Za-z0-9_-][A-Za-z0-9_.-]*\.(?:md|txt|json|csv|py|cpp|h|hpp)')
    size = 0
    for entry in raw.rstrip('\0').split('\0'):
        path = entry[3:]
        existing = path in handoff or path=='coordination/DECISIONS.md'
        if not ((existing and entry[:3]==' M ') or
                (entry[:3]=='?? ' and allowed.fullmatch(path))):
            raise ValueError('Unexpected worktree change. Inspect git status manually')
        file = ROOT/path
        if file.resolve()!=file or not file.is_file():
            raise ValueError('Invalid handoff path')
        size += file.stat().st_size
        if size>8*1024*1024 or '\0' in file.read_text(encoding='utf-8'):
            raise ValueError('Large or binary handoff requires review')
        if existing and path!='coordination/STATUS.md':
            if not file.read_text().startswith(git('show',item.sha+':'+path)):
                raise ValueError('Existing coordination history changed')
        paths.append(path)
    if not handoff.issubset(paths):
        raise ValueError('Incomplete local handoff')
    reply = (ROOT/'coordination/CODEX.md').read_text()[len(item.replies):].splitlines()
    required = [MARK+item.pin, f'Allocation-receipt: {name} {item.pin}',
                f'Controller-ready: {name} {item.sha}']
    if not all(reply.count(line)==1 for line in required):
        raise ValueError('Missing local publication approval or receipts')
    # Only new plain-text research logs, after all publication checks.
    for path in paths:
        if path.startswith('research/') and path.endswith('.txt'):
            log = ROOT/path
            data = log.read_bytes()
            clean = b'\n'.join(line.rstrip(b' \t') for line in data.split(b'\n')).rstrip(b'\n')
            if clean and data.endswith(b'\n'):
                clean += b'\n'
            if clean != data:
                if log.stat().st_nlink != 1:
                    raise ValueError('Linked log requires manual review')
                log.write_bytes(clean)
                print('Normalized log whitespace',path,flush=True)
    git('add','--',*paths)
    try:
        git('diff','--cached','--check')
    except subprocess.CalledProcessError as exc:
        messages = [line for line in (exc.stdout or '').splitlines()
                    if re.match(r'^[^+].*:[0-9]+: ',line)]
        detail = ' | '.join(messages[:3])[:500]
        raise ValueError(f'git diff --cached --check failed. {detail} Review staged files.') from exc
    if set(git('diff','--cached','--name-only').splitlines())!=set(paths):
        raise ValueError('Staged files changed')
    git('commit','-m','[Codex] '+name+' verified controller handoff')
    if https:
        git('-c','credential.helper=','-c','credential.helper=!gh auth git-credential',
            'push','https://github.com/ntwyman/santai.git','HEAD:refs/heads/main')
    else:
        git('push','origin','HEAD:refs/heads/main')


class Controller:
    def __init__(self, directory, remote, run, runs, minutes, deadline, sync=prepare, check_cli=cli, publish=None):
        self.publish = publish
        self.directory, self.remote, self.run = directory, remote, run
        self.remaining, self.minutes, self.deadline = runs, minutes, deadline
        self.sync = sync
        self.check_cli = check_cli
        self.pause = directory/'PAUSE'
        self.file = directory/'allocations.json'
        self.ledger = json.loads(self.file.read_text()) if self.file.exists() else {}

    def save(self, name, pin, status):
        self.ledger[name] = dict(pin=pin, status=status)
        tmp = self.file.with_suffix('.tmp')
        with tmp.open('w') as out:
            json.dump(self.ledger,out,sort_keys=True)
            out.flush()
            os.fsync(out.fileno())
        tmp.replace(self.file)

    def stopped(self):
        return self.pause.exists() or self.remaining<=0 or time.monotonic()>=self.deadline

    def reconcile(self, item):
        lines = item.replies.splitlines()
        for prior, row in self.ledger.items():
            if row['status']=='pushed':
                continue
            pin = row['pin']
            if MARK+pin not in lines or f'Allocation-receipt: {prior} {pin}' not in lines:
                return 'HOLD unresolved allocation '+prior
            # Manual recovery can finish a failed launch. Never re-run it.
            self.save(prior,pin,'pushed')
        return None

    def step(self):
        if self.stopped():
            return 'STOP session limit or PAUSE'
        item = self.remote()
        if paused(item):
            self.pause.touch()
            return 'STOP directive or certificate'
        hold = self.reconcile(item)
        if hold:
            return hold
        spec = allocation(item)
        if not spec:
            return 'WAIT no allocation'
        name, minutes, count = spec
        prefix = 'Allocation-receipt: '+name+' '
        lines = item.replies.splitlines()
        if any(re.fullmatch(prefix+r'[a-f0-9]{64}',line) and MARK+line[-64:] in lines
               for line in lines):
            return 'WAIT already answered '+name
        if name in self.ledger or item.answered() or any(line.startswith(prefix) for line in lines):
            return 'HOLD missing allocation receipt '+name
        manual = self.directory/'state.json'
        if manual.exists() and json.loads(manual.read_text()).get(item.pin):
            return 'HOLD manual state '+name
        pinned_sha = item.sha
        self.sync(pinned_sha)
        if self.remote().sha!=pinned_sha or self.stopped():
            return 'STOP changed tip or session limit'
        limit = min(minutes,self.minutes)
        end = min(self.deadline,time.monotonic()+60*limit)
        receipt = prefix+item.pin
        round_number = int(name.split('-R')[1])
        prompt = (f'Exclusive controller. Only execute {name} at {item.sha}, digest {item.pin}. '
            'Read AGENTS.md and both director files. Stop if superseded, blocked, PAUSE, '
            'failed validation, two unproductive batches or proof. No other allocations, '
            'controllers, permission changes, external costs or retries. '
            f'At most {count} specialist(s), single-threaded per specialist, {limit} CPU minutes '
            f'each. Finish including push within {int(end-time.monotonic())} wall seconds. '
            'The supervising parent handles all Git synchronization and publication. '
            'Do not fetch, stage, commit, push, launch another watcher or create worktrees. '
            'Read the pinned checkout. Use isolated directories in this worktree. '
            'Write only new text files directly under research/{math,exact,lead}/'
            f'r{round_number}/ or solvers/experiments/{{math,exact,lead}}/r{round_number}/ '
            '(extensions md txt json csv py cpp h hpp). Use temporary paths for benchmarks. '
            'Update coordination/STATUS.md, optionally append to coordination/DECISIONS.md, '
            'and append dated results to coordination/CODEX.md. Only after validation, '
            'if complete and ready for immediate publication, add this standalone line:\n'
            f'Controller-ready: {name} {item.sha}\n'
            'On failure explain the blocker and omit that approval. Include both receipt lines:\n'
            +MARK+item.pin+'\n'+receipt)
        self.check_cli()
        self.save(name,item.pin,'pending-or-failed')
        self.remaining -= 1
        self.next_poll = time.monotonic()+POLL

        def stop():
            if self.pause.exists():
                return True
            if time.monotonic()>=self.next_poll:
                self.next_poll = time.monotonic()+POLL
                update = self.remote()
                if paused(update):
                    self.pause.touch()
                return self.pause.exists() or update.pin!=item.pin
            return False

        print('START',name,item.sha,item.pin,flush=True)
        if self.run(prompt,end,stop)!=0:
            return 'HOLD failed or interrupted '+name
        latest = self.remote()
        if self.publish is not None:
            if (latest.sha!=pinned_sha or paused(latest) or self.pause.exists()
                    or time.monotonic()>=end):
                return 'HOLD changed tip, pause or deadline '+name
            self.publish(item,name)
            latest = self.remote()
        lines = latest.replies.splitlines()
        if receipt not in lines or MARK+item.pin not in lines:
            return 'HOLD missing remote receipts '+name
        self.save(name,item.pin,'pushed')
        if paused(latest):
            self.pause.touch()
        return 'PUSHED '+name+' '+latest.sha

    def loop(self):
        previous = None
        while not self.stopped():
            status = self.step()
            if status!=previous:
                print(status,flush=True)
                previous = status
            if status.startswith('HOLD'):
                raise SystemExit(1)
            if status.startswith('STOP'):
                return
            wake = min(self.deadline,time.monotonic()+POLL)
            while not self.stopped() and time.monotonic()<wake:
                time.sleep(min(1,max(0,wake-time.monotonic())))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--reconcile',action='store_true')
    mode.add_argument('--check-cli',action='store_true')
    mode.add_argument('--controller',action='store_true')
    parser.add_argument('--confirm-exclusive',action='store_true')
    parser.add_argument('--runs',type=int)
    parser.add_argument('--session-minutes',type=int)
    mode.add_argument('--watch',action='store_true')
    mode.add_argument('--start',metavar='PIN')
    mode.add_argument('--blocked',metavar='PIN')
    mode.add_argument('--dry-run',action='store_true')
    parser.add_argument('--https',action='store_true')
    parser.add_argument('--confirm-idle',action='store_true')
    parser.add_argument('--cpu-minutes',type=int,default=0)
    parser.add_argument('--retry',action='store_true')
    args=parser.parse_args()
    if args.controller and not (args.confirm_exclusive and args.runs and args.runs>0
            and args.session_minutes and args.session_minutes>0 and 1<=args.cpu_minutes<=30):
        parser.error('Controller requires --confirm-exclusive, positive --runs and --session-minutes, and --cpu-minutes 1–30')
    if args.start and (not args.confirm_idle or not 1<=args.cpu_minutes<=30):
        parser.error('Manual start requires confirmed exclusive idleness and 1–30 approved CPU minutes.')
    if args.retry and not args.start:
        parser.error('Retry requires a manual start.')
    if args.check_cli or args.controller or args.start:
        preflight()
        if args.check_cli:
            return
    directory=Path(git('rev-parse','--path-format=absolute','--git-common-dir'))/'director-watch'
    if args.dry_run:
        print(Monitor(directory,lambda:fetch(args.https),None).check(dry=True))
        return
    with lock(directory) as handle:
        if args.reconcile:
            checker = Controller(directory,None,None,0,0,0)
            hold = checker.reconcile(fetch(args.https))
            if hold:
                raise SystemExit(hold)
            print('No unresolved local allocations. No child started.')
            return
        if args.controller:
            signal.signal(signal.SIGTERM,signal.default_int_handler)
            prepare(git('rev-parse','HEAD'))
            Controller(directory,lambda:fetch(args.https),
                       lambda p,end,stop:child(p,end,handle,stop),args.runs,args.cpu_minutes,
                       time.monotonic()+60*args.session_minutes,
                       publish=lambda item,name:publish_handoff(item,name,args.https)).loop()
            return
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
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        raise SystemExit(f'HOLD {exc}. Inspect CLI, worktree and allocation receipts before restart.') from None
    except KeyboardInterrupt:
        print('Stopped.')
