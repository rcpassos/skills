"""List installed agent skills with facts and mechanical problems. Read-only; runs nothing it finds."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

HOME = Path.home()
CODEX = Path(os.environ.get('CODEX_HOME') or HOME / '.codex')
CLAUDE = Path(os.environ.get('CLAUDE_CONFIG_DIR') or HOME / '.claude')
SKIP = {'.git', 'node_modules', '.venv', '__pycache__', 'worktrees'}
# The open spec's fields, then the ones only Claude Code reads (code.claude.com/docs/en/skills).
FIELDS = set('''name description license compatibility metadata allowed-tools
    when_to_use argument-hint arguments disable-model-invocation user-invocable disallowed-tools model effort
    context agent background hooks paths shell'''.split())
TRUE = {'true', 'yes', 'on', '1'}


def run(*command, cwd=None):
    try:
        done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def frontmatter(text):
    """Top-level fields, body, and problems. Covers the YAML that skills use, not all of YAML."""
    match = re.match(r'---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)', text, re.S)
    if not match:
        return {}, text, ['no frontmatter: the first line must be ---, with a closing ---']
    fields, problems, key = {}, [], None
    for line in match.group(1).splitlines():
        top = re.match(r'([\w-]+):(?:[ \t]+(.*)|$)', line)
        if top:
            key, value = top.group(1), (top.group(2) or '').strip()
            if value and value[0] not in '"\'|>[{' and re.search(r':(\s|$)', value):
                problems.append(f'{key}: unquoted value contains ": ", which is invalid YAML and drops every field')
            fields[key] = '' if re.fullmatch(r'[|>][+-]?\d?', value) else value
        elif key and line.strip() and not line.lstrip().startswith('#'):
            fields[key] = (fields[key] + ' ' + line.strip()).strip()
    for name, value in fields.items():
        if len(value) > 1 and value[0] == value[-1] and value[0] in '"\'':
            fields[name] = value[1:-1]
    return fields, text[match.end():], problems


def bundled(folder):
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in files:
            if name != '.DS_Store' and not name.endswith('.pyc'):
                yield Path(root, name)


def read(path):
    return path.read_text(errors='replace')


def inspect(folder):
    text = read(folder / 'SKILL.md')
    fields, body, problems = frontmatter(text)
    name, description = fields.get('name', ''), fields.get('description', '')
    if name and name != folder.name:
        problems.append(f'name "{name}" differs from its folder "{folder.name}"')
    if not re.fullmatch(r'(?!.*--)[a-z0-9][a-z0-9-]{0,63}(?<!-)', name or folder.name):
        problems.append('name must be 1-64 lowercase letters, digits, and single hyphens')
    if not name:
        problems.append('no name (the spec and Codex require it)')
    if not description:
        problems.append('no description')
    if len(description) > 1024:
        problems.append(f'description is {len(description)} characters; the limit is 1024')
    if re.search(r'<[/\w]', description):
        problems.append('description contains a tag or <placeholder>')
    unknown = sorted(set(fields) - FIELDS)
    if unknown:
        problems.append('unrecognised frontmatter fields: ' + ', '.join(unknown))

    files = sorted(bundled(folder))
    docs = {f: read(f) for f in files if f.suffix == '.md'}
    for doc, content in docs.items():
        prose = re.sub(r'^[ \t]*(```+|~~~+).*?^[ \t]*\1[ \t]*$', '', content, flags=re.S | re.M)
        prose = re.sub(r'`[^`\n]*`', '', prose)
        for target in re.findall(r'\]\(<?([^)\s>]+)', prose):
            if re.match(r'[a-z][\w+.-]*:|[#/~$]', target, re.I):
                continue
            if not (doc.parent / target.split('#')[0]).exists():
                problems.append(f'{doc.relative_to(folder)}: broken link {target}')
    mentions = '\n'.join(read(f) for f in files if f.suffix in {'.md', '.py', '.sh', '.js', '.ts', '.mjs', '.yaml', '.yml'})
    extras = [f for f in files if f.name != 'SKILL.md' and f.relative_to(folder).parts[0] != 'agents'
              and not re.search(r'license|notice|readme|changelog|agents\.md|claude\.md|manifest|\btests?[/_]', str(f.relative_to(folder)), re.I) and not f.relative_to(folder).parts[0].startswith('.')]
    unnamed = [f for f in extras if f.name not in mentions and f.stem not in mentions
               and not any(f'{part}/' in mentions for part in f.relative_to(folder).parts[1:-1])]
    if unnamed:
        shown = ', '.join(str(f.relative_to(folder)) for f in unnamed[:4])
        problems.append(f'{len(unnamed)} bundled files never named in the skill: {shown}')

    manual = fields.get('disable-model-invocation', '').lower() in TRUE
    metadata = folder / 'agents' / 'openai.yaml'
    policy = re.search(r'allow_implicit_invocation:\s*(\w+)', read(metadata)) if metadata.is_file() else None
    codex_manual = bool(policy) and policy.group(1).lower() not in TRUE
    digest = hashlib.sha256()
    for f in files:
        digest.update(str(f.relative_to(folder)).encode() + b'\0' + f.read_bytes() + b'\0')
    listed = f"{description} {fields.get('when_to_use', '')}".strip()
    return {
        'name': folder.name, 'path': folder, 'description': listed, 'claude_manual': manual,
        'codex_manual': codex_manual, 'lines': len(body.splitlines()), 'words': len(body.split()),
        'files': [(str(f.relative_to(folder)), len(read(f).splitlines()) if f.suffix in {'.md', '.py', '.sh', '.js'} else None)
                  for f in extras],
        'grants': {k: fields[k] for k in ('allowed-tools', 'hooks', 'model', 'effort', 'context') if k in fields},
        'injects': bool(re.search(r'(^|\s)!`[^`]+`|^```!', body, re.M)),
        'problems': problems, 'digest': digest.hexdigest(), 'seen': set(), 'origin': '',
    }


def children(root):
    return sorted(p.parent for p in root.glob('*/SKILL.md')) if root.is_dir() else []


def repo_root():
    top = run('git', 'rev-parse', '--show-toplevel')
    return Path(top.strip()) if top else None


def plugin_roots():
    listing = run('claude', 'plugin', 'list', '--json')
    for plugin in json.loads(listing or '[]'):
        if plugin.get('enabled') and plugin.get('installPath'):
            yield 'claude', plugin['id'], Path(plugin['installPath'])
    config = CODEX / 'config.toml'
    text = read(config) if config.is_file() else ''
    for name, market, body in re.findall(r'^\[plugins\."([^"@]+)@([^"]+)"\]\n((?:(?!\[).*\n?)*)', text, re.M):
        if not re.search(r'^enabled\s*=\s*false', body, re.M):
            versions = sorted((CODEX / 'plugins/cache' / market / name).glob('*/'), key=lambda p: p.stat().st_mtime)
            if versions:
                yield 'codex', f'{name}@{market}', versions[-1]


def installed(with_plugins):
    """Yield (agent, origin, folder) for everything each agent loads from disk here."""
    for folder in children(CLAUDE / 'skills'):
        yield 'claude', 'user', folder
    for root in (HOME / '.agents/skills', CODEX / 'skills', Path('/etc/codex/skills')):
        for folder in children(root):
            yield 'codex', 'user', folder
    here, top = Path.cwd(), repo_root()
    for level in [here, *here.parents] if top else [here]:
        for agent, sub in (('claude', '.claude/skills'), ('codex', '.agents/skills')):
            if level != HOME:
                for folder in children(level / sub):
                    yield agent, 'project', folder
        if level == top:
            break
    if with_plugins:
        for agent, plugin, root in plugin_roots():
            for folder in children(root / 'skills'):
                yield agent, f'plugin {plugin}', folder


def opened(log):
    """Names of the skills a Codex session used: started by the user, or read by a tool call. The skill list doesn't count."""
    names, unpack = set(), None
    try:
        if log.suffix == '.zst':
            unpack = subprocess.Popen(['zstd', '-dcq', str(log)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        with unpack.stdout if unpack else open(log, 'rb') as stream:
            for line in stream:
                for name in re.findall(rb'<skill>\\n<name>(?:[\w-]+:)?([\w-]+)</name>', line):
                    names.add(name.decode())
                if b'/SKILL.md' in line and b'_call"' in line:
                    payload = json.loads(line).get('payload') or {}
                    if payload.get('type') in ('function_call', 'custom_tool_call', 'local_shell_call'):
                        call = json.dumps([payload.get(k) for k in ('arguments', 'input', 'action')])
                        names.update(re.findall(r'([\w-]+)/SKILL\.md', call))
    except (OSError, ValueError):
        pass
    finally:
        if unpack:
            unpack.wait()
    return names


def codex_usage(days):
    since, logs = time.time() - days * 86400, []
    for root in (CODEX / 'sessions', CODEX / 'archived_sessions'):
        logs += [f for f in root.rglob('*.jsonl*') if f.stat().st_mtime >= since] if root.is_dir() else []
    with ThreadPoolExecutor(4) as pool:
        counts = Counter(name for names in pool.map(opened, logs) for name in names)
    return len(logs), counts


def in_tree(root):
    for path, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        if 'SKILL.md' in files:
            yield Path(path)


def sources():
    lock = HOME / '.agents/.skill-lock.json'
    try:
        return {name: entry.get('source', '') for name, entry in json.loads(read(lock))['skills'].items()}
    except (OSError, ValueError, KeyError):
        return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('targets', nargs='*', help='skill names or folders; none lists everything installed')
    parser.add_argument('--no-plugins', action='store_true', help='leave out skills that plugins provide')
    parser.add_argument('--codex-usage', type=int, metavar='DAYS',
                        help='also count the Codex sessions of the last DAYS days that used each skill')
    args = parser.parse_args()

    skills, others, source, missing = {}, {}, sources(), []

    def add(folder, agent, origin):
        real = folder.resolve()
        if real not in skills:
            skills[real] = inspect(real)
            skills[real]['origin'] = origin
        if agent:
            skills[real]['seen'].add(agent)

    names = []
    for target in args.targets:
        path = Path(target).expanduser()
        found = list(in_tree(path)) if path.is_dir() else [path.parent] if path.name == 'SKILL.md' and path.is_file() else []
        for folder in found:
            add(folder, None, 'given path')
        if not found:
            names.append(target.lstrip('/$').split(':')[-1])
    if names or not args.targets:
        for agent, origin, folder in installed(not args.no_plugins):
            if not names or folder.name in names:
                add(folder, agent, origin)
            elif folder.name not in others:
                others[folder.name] = inspect(folder.resolve())
        top = repo_root()
        for folder in in_tree(top) if names and top else []:
            if folder.name in names:
                add(folder, None, 'this repo')
        missing = [n for n in names if n not in {s['name'] for s in skills.values()}]

    by_name = defaultdict(list)
    for skill in sorted(skills.values(), key=lambda s: (s['origin'].startswith('plugin'), s['origin'], s['name'])):
        by_name[skill['name']].append(skill)
        invoked = {(False, False): 'model or user', (True, True): 'user only',
                   (True, False): 'user only in Claude Code, model or user in Codex',
                   (False, True): 'model or user in Claude Code, user only in Codex'}[skill['claude_manual'], skill['codex_manual']]
        origin = skill['origin']
        if '/.agents/skills/' in str(skill['path']) and origin == 'user' and source.get(skill['name']):
            origin += f", from {source[skill['name']]}"
        elif origin == 'user':
            origin += ', source unknown'
        if origin.startswith('plugin') and not args.targets:
            print(f"- {skill['name']} ({origin}, {'/'.join(sorted(skill['seen']))}, {invoked}): {skill['description']}")
            for problem in skill['problems']:
                print(f'  PROBLEM {problem}')
            continue
        print(f"## {skill['name']} ({origin})")
        print(f"path: {skill['path']}")
        print(f"loaded by: {', '.join(sorted(skill['seen'])) or 'none (not an installed copy)'} | invoked by: {invoked}")
        print(f"description ({len(skill['description'])} characters): {skill['description']}")
        print(f"body: {skill['lines']} lines, {skill['words']} words")
        if len(skills) <= 10:
            for name, count in skill['files']:
                print(f'file: {name}' + (f' ({count} lines)' if count is not None else ''))
        elif skill['files']:
            print(f"files: {len(skill['files'])}")
        for name, value in skill['grants'].items():
            print(f'{name}: {value}')
        if skill['injects']:
            print('runs shell commands when loaded (!`…`)')
        if skill['claude_manual'] != skill['codex_manual'] and not origin.startswith('plugin'):
            skill['problems'].append('Claude Code and Codex disagree on whether the model may invoke it')
        for problem in skill['problems']:
            print(f'PROBLEM {problem}')
        print()

    if others:
        print('# Other installed skills the model can invoke')
        for skill in sorted(others.values(), key=lambda s: s['name']):
            if not (skill['claude_manual'] and skill['codex_manual']):
                text = skill['description']
                print(f"- {skill['name']}: {text if len(text) <= 160 else text[:160] + '…'}")
        print()
    print('# Set')
    print(f'{len(skills)} skills')
    for agent in ('claude', 'codex'):
        listed = [s for s in skills.values() if agent in s['seen'] and not s[f'{agent}_manual']]
        size = sum(len(s['name']) + len(s['description']) for s in listed)
        if listed:
            print(f'{agent}: {len(listed)} the model can invoke, {size} characters of names and descriptions')
    for name, group in by_name.items():
        # Plugins prefix their skills' names, so those never collide.
        group = [s for s in group if not s['origin'].startswith('plugin')]
        if len(group) > 1:
            same = 'identical' if len({s['digest'] for s in group}) == 1 else 'DIFFERENT CONTENT'
            print(f"same name, {same}: {name}: " + ' | '.join(str(s['path']) for s in group))
    if args.codex_usage:
        total, counts = codex_usage(args.codex_usage)
        print(f'Codex sessions that used each skill, of {total} in {args.codex_usage} days:')
        names = sorted(n for n, group in by_name.items() if any('codex' in s['seen'] for s in group))
        for name in sorted((n for n in names if counts[n]), key=lambda n: -counts[n]):
            print(f'  {counts[name]:>5}  {name}')
        print('  none: ' + ', '.join(n for n in names if not counts[n]))
    for name in missing:
        print(f'NOT FOUND {name}')


if __name__ == '__main__':
    main()
