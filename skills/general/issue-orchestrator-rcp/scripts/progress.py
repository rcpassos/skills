"""Run from the coordinator checkout. Only the coordinator writes this file."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


RECHECK = 'Recheck scope and issue status'


def gh(*args):
    return json.loads(subprocess.check_output(['gh', *args], text=True))


def child():
    return dict(agent=None, branch=None, pr=None, reviewedSha=None,
                reviewedBase=None, findings=[], next='Inspect issue')


def reconcile(state):
    repo = state['repo']
    parent = state['parent']
    pages = gh('api', '--paginate', '--slurp', f'repos/{repo}/issues/{parent}/sub_issues')
    for page in pages:
        for sub in page:
            if not sub['repository_url'].lower().endswith('/' + repo.lower()):
                raise SystemExit('Cross-repository child requires separate coordination')
            state['children'].setdefault(str(sub['number']), dict(child(), checks=[]))
    body = gh('issue', 'view', str(parent), '-R', repo, '--json', 'body')['body'] or ''
    for number in re.findall(r'(?m)^ *[-*] +\[[ xX]\] +#([1-9]\d*)\b', body):
        if number != str(parent):
            state['children'].setdefault(number, dict(child(), checks=[]))
    for number, item in [(state['parent'], state), *state['children'].items()]:
        issue = gh('issue', 'view', str(number), '-R', repo, '--json', 'state,title,updatedAt')
        previous = item['next']
        changed = issue != item.get('issue')
        if changed:
            item['next'] = RECHECK
        item['issue'] = issue
        if item is state:
            continue
        if issue['state'] != 'OPEN':
            state['active'] = [n for n in state['active'] if str(n) != number]
            if not item['pr'] and not item['branch']:
                if changed:
                    item['next'] = 'Verify closure'
                continue
        if not item['pr'] and item['branch']:
            matches = gh('pr', 'list', '-R', repo, '--head', item['branch'],
                         '--state', 'all', '--json', 'number,isCrossRepository')
            local = [m for m in matches if not m['isCrossRepository']]
            if len(local) > 1:
                raise SystemExit('Multiple matching PRs. Record the correct PR explicitly.')
            if local:
                item['pr'] = local[0]['number']
        if not item['pr']:
            item['next'] = 'Inspect agent, worktree and remote branch before dispatch'
            continue
        pr = gh('pr', 'view', str(item['pr']), '-R', repo, '--json',
                'headRefName,headRefOid,baseRefName,baseRefOid,state,isDraft,statusCheckRollup,url')
        item['checks'] = [
            {k: v for k, v in check.items() if k in ('name', 'context', 'status', 'state', 'conclusion')}
            for check in pr.pop('statusCheckRollup') or []
        ]
        if pr != item.get('remote'):
            changed = True
            item['next'] = 'Inspect changed PR and review status'
        item['remote'] = pr
        item['branch'] = pr['headRefName']
        if (pr['headRefOid'], pr['baseRefOid']) != (item['reviewedSha'], item['reviewedBase']):
            item['reviewedSha'] = None
            item['reviewedBase'] = None
            item['next'] = 'Review current revision'
        elif item['next'] == RECHECK:
            pass  # Any comment changes the issue, so keep the review and this step until the coordinator saves another.
        elif not item['findings']:
            item['next'] = 'Verify required checks and merge authorization'
        if pr['state'] != 'OPEN' or issue['state'] != 'OPEN':
            # Keep what the coordinator saved for finished work until GitHub changes again.
            item['next'] = 'Verify integration and reconcile issue closure' if changed else previous


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('parent', type=int)
    parser.add_argument('action', choices=['save', 'resume'])
    parser.add_argument('--child', type=int)
    parser.add_argument('--patch', type=json.loads, default={})
    args = parser.parse_args()
    path = Path('.scratch/orchestration') / f'{args.parent}.json'
    repo = gh('repo', 'view', '--json', 'nameWithOwner')['nameWithOwner']
    state = {'repo': repo, 'parent': args.parent, 'active': [], 'children': {}, 'next': 'Read parent'}
    if path.exists():
        state = json.loads(path.read_text())
        if state['repo'] != repo or state['parent'] != args.parent:
            parser.error('Checkpoint identity mismatch')
    if args.action == 'resume':
        if args.child or args.patch:
            parser.error('Resume refreshes all tracked issues without a patch')
        reconcile(state)
    else:
        target = state
        allowed = {'active', 'next'}
        if args.child:
            defaults = child()
            allowed = defaults.keys()
            target = state['children'].setdefault(str(args.child), dict(defaults, checks=[]))
        if not isinstance(args.patch, dict) or args.patch.keys() - allowed:
            parser.error('Invalid checkpoint patch')
        if any(k in args.patch and args.patch[k] != target[k] for k in ('pr', 'branch')):
            target.update(reviewedSha=None, reviewedBase=None, checks=[], remote=None)
        target.update(args.patch)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as out:
        json.dump(state, out, indent=2)
        out.write('\n')
    os.replace(out.name, path)
    print(path, 'active', state['active'], 'tracked', len(state['children']))


if __name__ == '__main__':
    main()
