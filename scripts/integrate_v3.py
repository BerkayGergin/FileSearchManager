#!/usr/bin/env python3
"""Reviewable V3 overlay; no deletion, commit, push, or merge."""
import argparse
import subprocess
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo', type=Path)
    ap.add_argument('--apply', action='store_true', help='copy reviewed changes into a non-main branch')
    args = ap.parse_args()
    root = args.repo.resolve()
    if root == SOURCE or SOURCE.is_relative_to(root) or root.is_relative_to(SOURCE):
        ap.error('source and target must be separate project folders')
    if Path(git(root, 'rev-parse', '--show-toplevel')).resolve() != root:
        ap.error('target must be the repository root')
    if git(root, 'branch', '--show-current') != 'release/v3-final':
        ap.error('switch to release/v3-final first')
    if git(root, 'status', '--porcelain', '--untracked-files=no'):
        ap.error('tracked changes exist; review/commit them before applying the overlay')
    tracked = set(git(root, 'ls-files').splitlines())
    plan = []
    paths = [Path(x) for x in ('README.md', 'CMakeLists.txt', 'requirements.txt', 'V3_RELEASE', 'Start_V3.bat', 'Install_Desktop_Shortcut.bat', '.gitignore')]
    for folder in ('include', 'src', 'gui', 'scripts', 'tests', 'docs', 'evidence', 'samples', '.github/workflows'):
        paths.extend(p.relative_to(SOURCE) for p in (SOURCE / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    for rel in sorted(paths):
        src = SOURCE / rel
        if src.is_symlink():
            ap.error(f'symlink source: {rel}')
        dest = root / rel
        data = src.read_bytes()
        if rel.parts[0] == 'samples' and dest.exists():
            print(f'KEEP existing sample  {rel}')
            continue
        if rel == Path('.github/workflows/ci.yml') and dest.is_file() and dest.read_bytes() != data:
            rel = Path('.github/workflows/v3-ci.yml')
            dest = root / rel
        if any(p.is_symlink() for p in (dest, *dest.parents) if p != root and p.is_relative_to(root)):
            ap.error(f'symlink destination: {rel}')
        if dest.exists() and not dest.is_file():
            ap.error(f'not a file: {rel}')
        if rel == Path('.gitignore') and dest.exists():
            existing = dest.read_text(encoding='utf-8')
            rules = data.decode('utf-8').splitlines()
            extra = [rule for rule in rules if rule and rule not in existing.splitlines()]
            data = (existing.rstrip('\n')+'\n\n# V3 generated artifacts\n'+'\n'.join(extra)+'\n').encode() if extra else dest.read_bytes()
        if dest.exists() and dest.read_bytes() == data:
            continue
        if dest.exists() and rel.as_posix() not in tracked:
            ap.error(f'would overwrite untracked file: {rel}')
        plan.append((dest, data))
        print(f'{"UPDATE" if dest.exists() else "ADD   "} {rel}')
    print(f'{len(plan)} file(s) to copy. No deletions.')
    if args.apply:
        for dest, data in plan:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        print('Applied locally. Review git diff and test before committing.')
    else:
        print('Dry run only; use --apply after review.')


if __name__ == '__main__':
    main()
