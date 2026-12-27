"""Digest Claude Code and Codex session logs for a retrospective. Read-only."""
import argparse
from collections import Counter
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

HOME = Path.home()
SECRETS = [
    (re.compile(r'(?i)(authorization:?\s*(?:bearer|basic)?|bearer)\s+[\w.~+/=-]{8,}'), r'\1 <REDACTED>'),
    (re.compile(r'(?i)([\w-]*(?:password|passwd|secret|token|api[_-]?key)[\w-]*[\\"\']*\s*[=:]\s*)[\\"\']*[^\s\\"\',;&]{4,}'), r'\1<REDACTED>'),
    (re.compile(r'\b(?:sk|pk|rk|gh[pousr]|github_pat|xox[abprs]|glpat)[-_][\w-]{10,}'), '<REDACTED>'),
    (re.compile(r'\b(?:AKIA[0-9A-Z]{16}|eyJ[\w-]{10,}\.[\w-]+\.[\w-]*)'), '<REDACTED>'),
    (re.compile(r'(://[^/\s:@]+:)[^@\s/]+@'), r'\1<REDACTED>@'),
]
CODEX_FAILED = re.compile(r'Script (?:failed|error)|exited with code [1-9]|[Ee]xit code:? [1-9]|"exit_code": ?[1-9]')


# Time in these is the user thinking, not the agent waiting on a tool.
ASKS_THE_USER = ('AskUserQuestion', 'ExitPlanMode', 'request_user_input')
NOT_THE_USER = ('<task-notification>', 'Another Claude session sent', '[SYSTEM NOTIFICATION')


def clean(text, limit):
    text = re.sub(r'<system-reminder>.*?</system-reminder>', '', text, flags=re.S)
    for pattern, replacement in SECRETS:
        text = pattern.sub(replacement, text)
    text = ' '.join(text.split())
    return text if len(text) <= limit else text[:limit] + ' …'


def text_of(content):
    if isinstance(content, str):
        return content
    return '\n'.join(b.get('text') or '' for b in content or [] if isinstance(b, dict))


def lines(path):
    if path.suffix != '.zst':
        with open(path, errors='replace') as log:
            yield from log
        return
    unpack = subprocess.Popen(['zstd', '-dcq', str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              text=True, errors='replace')
    try:
        yield from unpack.stdout
    finally:
        unpack.stdout.close()
        unpack.wait()


def rows(path):
    for number, line in enumerate(lines(path), 1):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            yield number, row


def is_codex(path):
    return path.name.startswith('rollout-')


def started(path):
    """Local start time, from the file name (Codex) or the first timestamp (Claude Code)."""
    if is_codex(path):
        return datetime.strptime(path.name[8:27], '%Y-%m-%dT%H-%M-%S').astimezone()
    for number, row in rows(path):
        if row.get('timestamp'):
            return datetime.fromisoformat(row['timestamp']).astimezone()
        if number > 200:
            return None


def cwd_of(path):
    """Where the user ran this session, or None when it isn't one of theirs."""
    for number, row in rows(path):
        payload = row.get('payload') or {}
        if payload.get('thread_source') not in (None, 'user') or isinstance(payload.get('source'), dict):
            return None  # Codex sub-agents and approval checks
        cwd = payload.get('cwd') if is_codex(path) else row.get('cwd')
        if cwd:
            return Path(cwd)
        if number > 200:
            return None


def sessions(days):
    """The logs of the last `days` days, newest first, without the running session."""
    since = datetime.now().astimezone() - timedelta(days=days)
    codex = [p for folder in ('sessions', 'archived_sessions')
             for p in (HOME / '.codex' / folder).rglob('rollout-*.jsonl*')]
    if not shutil.which('zstd') and any(p.suffix == '.zst' for p in codex):
        print('zstd is not installed: compressed Codex logs are left out')
        codex = [p for p in codex if p.suffix != '.zst']
    claude = [p for p in (HOME / '.claude/projects').glob('*/*.jsonl') if p.stat().st_mtime > since.timestamp()]
    running = [os.environ[k] for k in ('CLAUDE_CODE_SESSION_ID', 'CODEX_THREAD_ID') if os.environ.get(k)]
    dated = [(started(p), p) for p in codex + claude if not any(i in p.name for i in running)]
    return [p for when, p in sorted((d for d in dated if d[0] and d[0] > since), reverse=True)]


def roots(repo):
    out = subprocess.run(['git', '-C', str(repo), 'worktree', 'list', '--porcelain'],
                         capture_output=True, text=True)
    found = [Path(l[9:]) for l in out.stdout.splitlines() if l.startswith('worktree ')]
    return found or [Path(repo).resolve()]


def belongs(cwd, folders):
    """Also match Codex worktrees that were removed since: ~/.codex/worktrees/<id>/<repo>."""
    codex = HOME / '.codex/worktrees'
    if cwd.is_relative_to(codex) and cwd.relative_to(codex).parts[1:2] == (folders[0].name,):
        return True
    return any(cwd.is_relative_to(folder) for folder in folders)


def events(path):
    """Yield (line, time, kind, value): prompt or reply text, call (id, name, input), result (id, text, failed)."""
    for number, row in rows(path):
        when = row.get('timestamp')
        if is_codex(path):
            p = row.get('payload') or {}
            kind = p.get('type') or ''
            item = p.get('item') or {}
            if kind == 'item_completed' and item.get('type') == 'UserMessage':
                yield number, when, 'prompt', text_of(item.get('content'))
            elif kind == 'item_completed' and item.get('type') == 'AgentMessage':
                yield number, when, 'reply', text_of(item.get('content'))
            elif row.get('type') != 'response_item':
                continue
            elif kind.endswith('_call_output'):
                text = text_of(p.get('output'))
                yield number, when, 'result', (p.get('call_id'), text, bool(CODEX_FAILED.search(text[:400])))
            elif kind.endswith('_call'):
                yield number, when, 'call', (p.get('call_id'), p.get('name') or kind, str(p.get('input') or p.get('arguments') or ''))
            continue
        content = (row.get('message') or {}).get('content')
        if row.get('type') not in ('user', 'assistant') or row.get('isSidechain') or row.get('isMeta'):
            continue
        if row['type'] == 'user' and isinstance(content, str):
            yield number, when, 'prompt', content
            continue
        for block in content if isinstance(content, list) else []:
            if block.get('type') == 'text':
                yield number, when, 'prompt' if row['type'] == 'user' else 'reply', block['text']
            elif block.get('type') == 'tool_use':
                yield number, when, 'call', (block['id'], block['name'], json.dumps(block['input'], ensure_ascii=False))
            elif block.get('type') == 'tool_result':
                yield number, when, 'result', (block['tool_use_id'], text_of(block.get('content')), bool(block.get('is_error')))


def seconds(start, end):
    if not start or not end:
        return 0
    return max(0, (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds())


def command(given):
    """The shell command alone, so reruns match when only their description differs."""
    try:
        return json.loads(given)['command']
    except (ValueError, KeyError, TypeError):
        return given


def digest(path, detail):
    turns, tools, inputs, failures, sizes, calls = [], Counter(), Counter(), [], [], {}
    waits = {}
    for number, when, kind, value in events(path):
        if kind == 'prompt':
            text = clean(value, 1500 if detail else 300)
            if text and not text.startswith(NOT_THE_USER):
                turns.append([f'  L{number} {text}', ''])
        elif kind == 'reply':
            if turns and value.strip():
                turns[-1][1] = f'\n    → L{number} {clean(value, 1500 if detail else 300)}'
        elif kind == 'call':
            call_id, name, given = value
            tools[name] += 1
            inputs[(name, given)] += 1
            calls[call_id] = (name, given, when)
        else:
            call_id, text, failed = value
            name, given, asked = calls.get(call_id, ('?', '', None))
            label = f'{name} {clean(given, 160)}'
            sizes.append((len(text), number, label))
            if name not in ASKS_THE_USER:
                wait = waits.setdefault((name, str(command(given))), [0, 0, number])
                wait[0] += seconds(asked, when)
                wait[1] += 1
            if failed:
                failures.append(f'  L{number} {label} → {clean(text, 400 if detail else 160)}')
    top = 40 if detail else 12

    def section(title, lines):
        if lines:
            print(f'{title} ({len(lines)})')
            print('\n'.join(lines[:top]))
            if len(lines) > top:
                print(f'  … {len(lines) - top} more; use --file for detail')

    print(f"\n## {'Codex' if is_codex(path) else 'Claude Code'} {path}")
    print('started', f'{started(path):%Y-%m-%d %H:%M}', 'in', cwd_of(path))
    print('tools', ', '.join(f'{n} {c}' for n, c in tools.most_common(10)) or 'none')
    section('Prompts, each with the last reply', [prompt + reply for prompt, reply in turns])
    section('Failed calls', failures)
    section('Repeated calls', [f'  {c}x {n} {clean(g, 160)}' for (n, g), c in inputs.most_common(top) if c > 2])
    slow = sorted(((t, c, n, name, g) for (name, g), (t, c, n) in waits.items() if t >= 30), reverse=True)
    section('Slowest calls, total wait', [f'  L{n} {t:.0f}s in {c}x {name} {clean(g, 160)}' for t, c, n, name, g in slow[:top]])
    section('Largest outputs', [f'  L{n} {s // 1000}k chars {l}' for s, n, l in sorted(sizes, reverse=True)[:5] if s > 20000])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--last', type=int, default=5, help='how many recent sessions (default 5)')
    parser.add_argument('--days', type=int, default=90, help='how far back to look (default 90)')
    parser.add_argument('--repo', type=Path, default=Path.cwd(), help='project to look at (default: here)')
    parser.add_argument('--file', type=Path, help='digest this one log in more detail')
    args = parser.parse_args()
    if args.file:
        digest(args.file, True)
        return
    folders = roots(args.repo)
    found = 0
    for path in sessions(args.days):
        cwd = cwd_of(path)
        if cwd and belongs(cwd, folders):
            digest(path, False)
            found += 1
            if found == args.last:
                break
    print(f'\n{found} of {args.last} sessions found for {folders[0]} in the last {args.days} days')


if __name__ == '__main__':
    main()
