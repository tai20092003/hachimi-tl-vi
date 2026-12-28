import hashlib
import json
import os
from pathlib import Path
import subprocess

import pytest

from hachimi_tl_vi.item_alias_scope import (
    verified_item_alias_spans, _VERIFIED_ITEM_ALIAS_SPANS, _VERIFIED_CHARACTER_SYSTEM_ALIAS_SPANS,
)
ROOT=Path(__file__).resolve().parents[1]


def test_all_78_exact_role_registry_entries_are_isolated_from_foreign_contexts():
    fixture=json.loads((ROOT/'tests/fixtures/verified_partial_role_source_metadata.json').read_bytes())
    rows=fixture['rows']
    assert len(rows)==len({r['uid'] for r in rows})==78
    for r in rows:
        p,f=r['json_path'],r['source_path']
        registry=_VERIFIED_ITEM_ALIAS_SPANS if f=='text_data_dict.json' else _VERIFIED_CHARACTER_SYSTEM_ALIAS_SPANS
        fp,span,terms=registry[tuple(p)]
        assert fp==r['source_fingerprint'] and span and terms
        for term in terms:
            assert not verified_item_alias_spans('unrelated fixture',term,source_path=f,json_path=p)
            assert not verified_item_alias_spans('unrelated fixture',term,source_path='localize_dict.json',json_path=p)


def test_pinned_originals_match_only_their_exact_declared_role():
    fixture=json.loads((ROOT/'tests/fixtures/verified_partial_role_source_metadata.json').read_bytes())
    git_dir=os.environ.get('HACHIMI_PINNED_SOURCE_REPO',str(ROOT))
    ref=fixture['source_ref']
    try:
        subprocess.run(['git','-C',git_dir,'--no-lazy-fetch','cat-file','-e',ref+':work/source_batches/batch-00001.json'],
                       check=True,capture_output=True)
    except (subprocess.CalledProcessError,FileNotFoundError):
        pytest.skip('exact pinned queue object not present in this isolated test checkout')
    for row in fixture['rows']:
        p,f=row['json_path'],row['source_path']
        raw=subprocess.check_output(['git','-C',git_dir,'--no-lazy-fetch','show',f"{ref}:work/source_batches/batch-{row['batch']:05d}.json"])
        batch=json.loads(raw)
        assert batch['source_commit']==fixture['source_commit']
        original=next(x for x in batch['entries'] if x['uid']==row['uid'])
        assert original['source_path']==f and original['json_path']==p
        s=original['source_text']
        assert hashlib.sha256(s.encode()).hexdigest()==row['source_fingerprint']
        registry=_VERIFIED_ITEM_ALIAS_SPANS if f=='text_data_dict.json' else _VERIFIED_CHARACTER_SYSTEM_ALIAS_SPANS
        _,span,terms=registry[tuple(p)]
        for term in terms:
            assert verified_item_alias_spans(s,term,source_path=f,json_path=p)==(span,)
            assert not verified_item_alias_spans(s+'。',term,source_path=f,json_path=p)
            assert not verified_item_alias_spans(s,term,source_path=f,json_path=[p[0],'0'])
            assert not verified_item_alias_spans(s,term,source_path='localize_dict.json',json_path=p)
