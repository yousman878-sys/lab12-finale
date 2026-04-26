#!/usr/bin/env python
# Check XML formatting

with open('data/properties.xml', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    print(f'Total lines: {len(lines)}')
    print('\n=== Premières 35 lignes ===')
    for i, line in enumerate(lines[:35], 1):
        print(f'{i:3}: {line.rstrip()}')
