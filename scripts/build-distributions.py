#!/usr/bin/env python3
"""Build native marketplaces and upload packages from the tracked plugin source."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
CLAUDE_MANIFEST = PurePosixPath('.claude-plugin/plugin.json')
CODEX_ADAPTER = PurePosixPath('platforms/codex')
CHAT_SKILL = PurePosixPath('skills/running-a-lab-in-chat')
TRACKER_SKILL = PurePosixPath('skills/tracking-project-progress')
LAB_SKILL = PurePosixPath('skills/running-the-lab/SKILL.md')
INIT_SKILL = PurePosixPath('skills/initializing-a-research-lab')
ICON = './assets/science-ultrapowers-icon.png'
SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
ROLE_DIGEST = '# science-ultrapowers body sha256: '
PACKAGE_DIRS = {'agents', 'assets', 'hooks', 'output-styles', 'skills'}
EXCLUDED_PARTS = {'tests', 'fixtures', '__pycache__', '.git', 'node_modules'}


def tracked_files() -> dict[PurePosixPath, int]:
    entries = subprocess.check_output(['git', 'ls-files', '--stage', '-z'], cwd=ROOT)
    files = {}
    for entry in entries.decode('utf-8').split('\0'):
        if not entry:
            continue
        info, name = entry.split('\t', 1)
        mode, _, stage = info.split()
        path = PurePosixPath(name)
        if stage != '0' or path.is_absolute() or '..' in path.parts or '\\' in name:
            raise ValueError(f'unsafe index entry: {name}')
        files[path] = int(mode, 8)
    return files


def source(path: PurePosixPath, files: dict[PurePosixPath, int]) -> Path:
    target = ROOT / path
    if files.get(path) not in {0o100644, 0o100755} or target.resolve() != target or not target.is_file():
        raise ValueError(f'package input must be a tracked regular file: {path}')
    return target


def write(dest: Path, data: str | bytes, mode: int = 0o644) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data.encode('utf-8') if isinstance(data, str) else data)
    dest.chmod(mode & 0o777)


def write_json(dest: Path, data: dict) -> None:
    write(dest, json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def split_markdown(markdown: str) -> tuple[str, str]:
    header, delimiter, body = markdown.removeprefix('---\n').partition('\n---\n')
    if not markdown.startswith('---\n') or not delimiter:
        raise ValueError('expected a Markdown file with frontmatter')
    return header, body.lstrip('\n')


def local_skill(path: PurePosixPath, markdown: str, init_adapter: str) -> str:
    header, body = split_markdown(markdown)
    if path == INIT_SKILL / 'SKILL.md':
        body = init_adapter
    body = body.replace('${CLAUDE_PLUGIN_ROOT}', '<plugin-root>')
    body = body.replace('Tools in Claude Code:', 'Tools in Codex:')
    body = body.replace('**Claude Code:** delegate', '**Codex:** delegate')
    body = body.replace('issue one Agent call per lens', 'assign one subagent per lens')
    body = body.replace('(CLAUDE.md, direct requests)', '(AGENTS.md, direct requests)')
    if path == LAB_SKILL:
        body = body.replace(
            'Assign a role as `science-ultrapowers:<agent>`.',
            'Assign a native project role by its bare ID from the table. Load its required skills. '
            'If the role is unavailable, arrange an independent review before recording approval.',
        )
    context = (
        'In Codex, select a bundled skill from the native skill list or read its installed file. '
        'A `science-ultrapowers:<skill>` reference names that bundled skill. '
        'Resolve `<plugin-root>` from the installed path above `skills/` before running a helper.'
    )
    if path.parent.name == 'migrating-from-claude-science':
        body = body.replace(
            "for Claude Code's user memory, by hand", 'for the researcher to review by hand',
        ).replace(
            '`CONNECTORS.md` ends with the `init --connectors` line.',
            '`CONNECTORS.md` gives the researcher the connector inventory to review for native setup.',
        ).replace(
            '`PERMISSIONS.md` is a checklist; its domains feed `init --permissions --allow-domain ...` on request.',
            '`PERMISSIONS.md` records the old permissions. Use the native permission settings if the researcher approves a change.',
        ).replace(
            '`SKILLS.md` shows which Claude Science skills reach Claude Code and which do not.',
            '`SKILLS.md` records the imported skill inventory.',
        )
    return f'---\n{header}\n---\n\n> {context}\n\n{body}'


def chat_tracker_skill(markdown: str) -> str:
    """The tracker skill for the ChatGPT package: the same text, with the place of its script in that package."""
    header, body = split_markdown(markdown)
    context = (
        'In ChatGPT, this skill works on the files the researcher supplies: start with "In a chat with supplied files". '
        'Resolve `<plugin-root>` from the folder of this file, two levels above it. '
        'A skill that this text names and this package does not hold belongs to a local lab.'
    )
    body = body.replace('${CLAUDE_PLUGIN_ROOT}', '<plugin-root>')
    return f'---\n{header}\n---\n\n> {context}\n\n{body}'


def role_toml(name: str, markdown: str, scholarly_style: str) -> str:
    header, body = split_markdown(markdown)
    if f'name: {name}' not in header.splitlines():
        raise ValueError(f'role name in frontmatter must match {name}')
    description = next(line.removeprefix('description: ') for line in header.splitlines() if line.startswith('description: '))
    required = re.findall(r'^  - (science-ultrapowers:[a-z0-9-]+)$', header, flags=re.MULTILINE)
    if not required:
        raise ValueError(f'role has no required skills: {name}')
    instructions = (
        'Read these bundled skills before work. They are binding for this assignment.\n'
        + '\n'.join(f'- {entry}' for entry in required)
        + '\n\nOpen the project brief and respect its restricted folders. '
        'Return the TASK REPORT block from science-ultrapowers:running-the-lab. '
        'Do not run Git write commands, edit the artifact archive, or write lab memory.\n\n'
    )
    if 'disallowedTools: [Agent]' in header.splitlines():
        instructions += 'Report work that needs delegation to the lead session. Do not delegate it yourself.\n\n'
    instructions += body
    if name in {'academic-paper-author', 'documentation-writer'}:
        instructions += '\n\nApply this scholarly output style when drafting lab deliverables.\n\n' + scholarly_style
    values = {'name': name, 'description': json.loads(description), 'developer_instructions': instructions}
    toml = ''.join(f'{key} = {json.dumps(value, ensure_ascii=False)}\n' for key, value in values.items())
    return ROLE_DIGEST + hashlib.sha256(toml.encode('utf-8')).hexdigest() + '\n' + toml


def openai_manifest(identity: dict, *, local: bool) -> dict:
    if local:
        summary = 'Run a research lab in a local project with native roles, session hooks, DOI checks and a versioned archive.'
        prompt = 'Open the lab session in this project and show the next stage approval.'
    else:
        summary = 'Run a research workflow with supplied files, traceable evidence, independent review requests, a project tracker page and portable handovers.'
        prompt = 'Start a science-ultrapowers lab in this chat and help me frame the research question.'
    manifest = {key: identity[key] for key in ('name', 'version', 'author', 'homepage', 'repository', 'license', 'keywords')}
    interface = {
        'displayName': 'science-ultrapowers',
        'shortDescription': 'Research lab workflows',
        'longDescription': summary,
        'developerName': identity['author']['name'],
        'category': 'Productivity',
        'websiteURL': identity['homepage'],
        'defaultPrompt': [prompt],
        'composerIcon': ICON,
        'logo': ICON,
    }
    if local:
        interface['capabilities'] = ['Read', 'Write']
        return {
            **manifest, 'description': summary, 'skills': './skills/',
            'hooks': './hooks/hooks.json', 'interface': interface,
        }
    return {
        '$schema': SCHEMA, **manifest, 'description': summary,
        'extensions': {'com.openai': {'interface': interface}},
    }


def marketplace(name: str) -> dict:
    return {
        'name': name,
        'interface': {'displayName': 'science-ultrapowers'},
        'plugins': [{
            'name': name,
            'source': {'source': 'local', 'path': f'./plugins/{name}'},
            'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
            'category': 'Productivity',
        }],
    }


def chat_reference(lab_skill: str) -> str:
    roster = lab_skill[lab_skill.index('## Roster'):lab_skill.index('## Review toolkit')]
    roster = roster.replace('Assign a role as `science-ultrapowers:<agent>`.', 'Use the role IDs in task and review assignments.')
    formats = lab_skill[lab_skill.index('## Task assignment'):lab_skill.index('## Escalation')]
    return (
        '# Lab roles, stage approvals and task records\n\n'
        'Use these lab rules with the files and reviewers available to the researcher. '
        'The chat entry skill governs how to handle missing capabilities and records.\n\n'
        + roster + formats
    )


def archive(package: Path, dest: Path, modes: dict[PurePosixPath, int]) -> None:
    with ZipFile(dest, 'w', compression=ZIP_DEFLATED, compresslevel=9) as out:
        for path in sorted(package.rglob('*')):
            if path.is_file():
                relative = path.relative_to(package).as_posix()
                entry = ZipInfo(relative)
                entry.create_system = 3
                entry.external_attr = modes.get(PurePosixPath(relative), 0o100644) << 16
                out.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


def build(output: Path) -> None:
    files = tracked_files()
    manifest = json.loads(source(CLAUDE_MANIFEST, files).read_text(encoding='utf-8'))
    name, version = manifest['name'], manifest['version']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('expected a stable plugin name and a three-part release version')
    root = output / 'marketplaces'
    codex = root / 'plugins' / name
    cloud_market = root / 'chatgpt'
    cloud = cloud_market / 'plugins' / name
    claude = output / 'claude'
    claude_icon = PurePosixPath(manifest['icon'])
    icon = source(claude_icon, files).read_bytes()
    adapter = source(CODEX_ADAPTER / 'initializing-a-research-lab.md', files).read_text(encoding='utf-8')
    style = source(PurePosixPath('output-styles/scholarly-explanatory.md'), files).read_text(encoding='utf-8')

    for path, mode in sorted(files.items()):
        if path not in {CLAUDE_MANIFEST, PurePosixPath('LICENSE')} and path.parts[0] not in PACKAGE_DIRS:
            continue
        if EXCLUDED_PARTS.intersection(path.parts) or path.suffix in {'.pyc', '.pyo'}:
            continue
        src = source(path, files)
        data = src.read_bytes()
        write(claude / path, data, mode)
        if path.is_relative_to(CHAT_SKILL) or path.is_relative_to(TRACKER_SKILL) or path == PurePosixPath('LICENSE'):
            is_tracker_text = path == TRACKER_SKILL / 'SKILL.md'
            write(cloud / path, chat_tracker_skill(src.read_text(encoding='utf-8')) if is_tracker_text else data, mode)
        if path.parts[0] in {'skills', 'assets', 'agents', 'output-styles'} or path == PurePosixPath('LICENSE'):
            if path.name == 'SKILL.md':
                data = local_skill(path, src.read_text(encoding='utf-8'), adapter)
            write(codex / path, data, mode)

    write(claude / claude_icon, icon)
    write(codex / ICON, icon)
    write(cloud / ICON, icon)
    write_json(codex / '.codex-plugin/plugin.json', openai_manifest(manifest, local=True))
    write_json(cloud / 'plugin.json', openai_manifest(manifest, local=False))
    write(root / '.gitattributes', '* text=auto eol=lf\n')
    for market_root in (root, cloud_market):
        write_json(market_root / '.agents/plugins/marketplace.json', marketplace(name))

    for filename in ('hooks.json', 'lab_context.mjs'):
        path = CODEX_ADAPTER / filename
        write(codex / 'hooks' / filename, source(path, files).read_bytes(), files[path])

    templates = codex / INIT_SKILL / 'templates'
    section = (templates / 'CLAUDE_SECTION.md').read_text(encoding='utf-8')
    section = section.replace('@research_lab/project/PROJECT_BRIEF.md', 'Read `research_lab/project/PROJECT_BRIEF.md`.')
    section = section.replace('@research_lab/memory/MEMORY.md', 'Read `research_lab/memory/MEMORY.md` when it exists.')
    write(templates / 'AGENTS_SECTION.md', section)
    for entry in manifest['agents']:
        role = PurePosixPath(entry)
        text = source(role, files).read_text(encoding='utf-8')
        write(templates / 'codex-agents' / f'{role.stem}.toml', role_toml(role.stem, text, style))

    for filename in ('README.md', 'docs/platforms.md'):
        readme = PurePosixPath(filename)
        write(claude / readme, source(readme, files).read_bytes())

    reference_dir = cloud / CHAT_SKILL / 'references'
    write(reference_dir / 'lab.md', chat_reference(source(LAB_SKILL, files).read_text(encoding='utf-8')))
    records = INIT_SKILL / 'templates/research_lab/templates'
    for path in sorted(files):
        if path.parent == records and path.suffix == '.md':
            write(reference_dir / 'templates' / path.name, source(path, files).read_bytes())
    for host, package in (('claude', claude), ('chatgpt', cloud)):
        archive(package, output / f'{name}-{host}-{version}.zip', files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='empty output directory outside the source checkout')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
        parser.error('output must be an empty directory outside the source checkout')
    try:
        build(output)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f'could not build plugin packages: {error}', file=sys.stderr)
        return 1
    print(f'Built marketplaces and plugin packages in {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
