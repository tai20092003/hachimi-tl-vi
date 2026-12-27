from __future__ import annotations

"""Fail closed before a deliberately approved client release packages any file."""
import json
import os
from pathlib import Path


def verify(repo_root: Path, repository: str) -> None:
    parts = repository.split('/')
    if len(parts) != 2 or not all(parts) or any(c.isspace() for c in repository):
        raise ValueError('GITHUB_REPOSITORY must be an owner/repository identity')
    index = json.loads((repo_root / 'index_base.json').read_text(encoding='utf-8'))
    meta = json.loads((repo_root / 'meta.json').read_text(encoding='utf-8'))
    expected = {
        'base_url': f'https://raw.githubusercontent.com/{repository}/release/localized_data',
        'zip_url': f'https://codeload.github.com/{repository}/zip/refs/heads/release',
        'zip_dir': f'{parts[1]}-release/localized_data',
    }
    for field, value in expected.items():
        if not isinstance(index, dict) or index.get(field) != value:
            raise ValueError(f'Client release blocked: index_base.json {field} does not point to the current repository')
    expected_index = f'https://raw.githubusercontent.com/{repository}/release/index.json'
    if not isinstance(meta, list) or not meta or any(not isinstance(row, dict) or row.get('index') != expected_index for row in meta):
        raise ValueError('Client release blocked: meta.json index does not point to the current repository')


if __name__ == '__main__':
    verify(Path.cwd(), os.environ.get('GITHUB_REPOSITORY', ''))
    print('Client release URLs verified for current repository')
