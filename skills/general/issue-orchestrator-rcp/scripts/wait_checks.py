"""Wait for the hosted checks of one PR at one commit.

Exit codes: 0 none failed, 1 a check failed, 2 the head is another commit, 3 no result:
out of time, or GitHub had no machine.
A job that GitHub never gave a machine is run again, up to three times.
"""
import argparse
import json
import re
import subprocess
import sys
import time

EVERY = 20
RERUNS = 3
NO_MACHINE = 'not acquired by Runner'


def gh(*args):
    return subprocess.run(['gh', *args], capture_output=True, text=True)


def read(*args):
    """The JSON answer, or None when there is none yet or GitHub cannot be reached."""
    out = gh(*args).stdout
    return json.loads(out) if out.strip() else None


def never_started(repo, job):
    notes = read('api', f'repos/{repo}/check-runs/{job}/annotations')
    # An error is an object, not a list.
    return isinstance(notes, list) and any(NO_MACHINE in note['message'] for note in notes)


def end(code, text, checks=()):
    print(text)
    for check in checks:
        print(f"{check['bucket']}\t{check['name']}\t{check['link']}")
    sys.exit(code)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('pr')
    parser.add_argument('sha', help='full commit ID')
    parser.add_argument('--minutes', type=int, default=60, help='for each run of the checks')
    args = parser.parse_args()
    repo = json.loads(subprocess.check_output(['gh', 'repo', 'view', '--json', 'nameWithOwner']))['nameWithOwner']
    deadline = time.monotonic() + args.minutes * 60
    reruns, done_before, checks = 0, False, []
    while time.monotonic() < deadline:
        head = read('pr', 'view', args.pr, '--json', 'headRefOid')
        if head and head['headRefOid'] != args.sha:
            end(2, f"head is now {head['headRefOid']}")
        checks = read('pr', 'checks', args.pr, '--json', 'name,bucket,link') or []
        done = bool(head and checks) and all(check['bucket'] != 'pending' for check in checks)
        # Seen twice, because workflows can report their first check at different times.
        if done and done_before:
            bad = [check for check in checks if check['bucket'] in ('fail', 'cancel')]
            if not bad:
                end(0, 'no check failed', checks)
            links = [re.search(r'/runs/(\d+)/job/(\d+)', check['link']) for check in bad]
            if not all(link and never_started(repo, link[2]) for link in links):
                end(1, 'failed', checks)
            if reruns == RERUNS:
                end(3, f'no machine was free, also after {RERUNS} more runs', checks)
            reruns += 1
            print(f'no machine was free, run again ({reruns} of {RERUNS})', flush=True)
            for run in {link[1] for link in links}:
                rerun = gh('run', 'rerun', run, '--failed')
                if rerun.returncode:
                    end(3, f'no machine was free, and it cannot run again: {rerun.stderr.strip()}', checks)
            deadline = time.monotonic() + args.minutes * 60
            done = False
        done_before = done
        time.sleep(EVERY)
    end(3, f'not finished after {args.minutes} minutes', checks)


if __name__ == '__main__':
    main()
