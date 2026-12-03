#!/usr/bin/env python3
"""Deterministic synthetic benchmark; never overwrite unrelated files."""
from pathlib import Path
import argparse
ROOT = Path(__file__).resolve().parents[1]

def generate(folder, sizes):
    folder.mkdir(parents=True, exist_ok=True)
    expected = {f'bench_{i:03}.txt' for i in range(len(sizes))}
    unexpected = [p.name for p in folder.iterdir() if p.name not in expected]
    if unexpected:
        raise RuntimeError(f'Unexpected entries in {folder}; choose a clean directory: {unexpected[:5]}')
    for i, size in enumerate(sizes):
        path = folder / f'bench_{i:03}.txt'
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise RuntimeError(f'Not a regular file: {path}')
        with path.open('w', encoding='utf-8', newline='\n') as f:
            for n in range(1, size+1):
                if n % 100 == 0:
                    text = 'memory management and shared resources'
                elif n % 250 == 0:
                    text = 'Memory allocation and page tables'
                else:
                    text = 'CPU scheduling and threads in operating systems'
                f.write(f'{i:03}:{n:06} {text}\n')
    print(f'{folder}: {len(sizes)} files, {sum(sizes):,} lines, {sum(n//100 for n in sizes):,} lowercase memory matches')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset', choices=['large','uneven','all'], default='all')
    args = p.parse_args()
    if args.dataset in ('large','all'):
        generate(ROOT/'benchmark_data', [2000]*100)
    if args.dataset in ('uneven','all'):
        # 10 heavy files all map to worker 0 for 2/4/8-way round-robin.
        heavy = set(range(0,80,8))
        generate(ROOT/'benchmark_uneven', [91000 if i in heavy else 1000 for i in range(100)])
if __name__ == '__main__': main()
