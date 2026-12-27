from pathlib import Path
import json
import pytest
from scripts.verify_client_release_config import verify

ROOT=Path(__file__).resolve().parents[1]


def workflow(name):
    return (ROOT/'.github/workflows'/name).read_text(encoding='utf8')


def test_client_publisher_is_manual_only_and_confirm_defaults_false():
    text=workflow('release.yml')
    trigger=text.split('\non:\n',1)[1].split('\npermissions:',1)[0]
    assert 'workflow_dispatch:' in trigger
    assert 'confirm_publish:' in trigger and 'type: boolean' in trigger and 'default: false' in trigger
    assert '\n  push:' not in trigger and '\n  workflow_run:' not in trigger and '\n  schedule:' not in trigger
    assert "if: ${{ github.event_name == 'workflow_dispatch' && inputs.confirm_publish == true }}" in text
    assert text.index('python scripts/verify_client_release_config.py')<text.index('Fetch Vietnamese game font bundles')<text.index('git push --force origin HEAD:release')
    assert 'pytest -q' in text and 'tlvi --db /tmp/tlvi.db validate' in text and 'tlvi --db /tmp/tlvi.db index' in text


def test_aggregate_remains_automatic_but_only_validates_and_pushes_main():
    text=workflow('aggregate-results.yml')
    assert 'schedule:' in text and 'workflow_dispatch:' in text
    assert 'python scripts/aggregate_parallel_results.py --repo-root .' in text
    assert 'tlvi --db /tmp/tlvi-aggregate.db validate' in text and 'tlvi --db /tmp/tlvi-aggregate.db index' in text
    assert text.index("--validated-base") < text.index('git rebase "$remote_main"') < text.index("git push origin HEAD:main")
    assert "git push --force" not in text
    assert "git merge-base --is-ancestor" in text
    assert 'HEAD:release' not in text and '_parallel_release_build' not in text
    assert 'includes_android' not in text and 'includes_win' not in text
    writers=[p.name for p in (ROOT/'.github/workflows').glob('*.yml') if 'HEAD:release' in p.read_text(encoding='utf8')]
    assert writers==['release.yml']


def test_future_deliberate_release_fails_closed_until_all_urls_correct(tmp_path):
    repo='tai20092003/hachimi-tl-vi'
    raw='https://raw.githubusercontent.com/'+repo+'/release/'
    cfg=dict(base_url=raw+'localized_data',zip_url='https://codeload.github.com/'+repo+'/zip/refs/heads/release',zip_dir='hachimi-tl-vi-release/localized_data')
    def put(c,m):
        (tmp_path/'index_base.json').write_text(json.dumps(c),encoding='utf8')
        (tmp_path/'meta.json').write_text(json.dumps([{'index':m}]),encoding='utf8')
    put(cfg,raw+'index.json');verify(tmp_path,repo)
    for key in ('base_url','zip_url','zip_dir'):
        wrong=dict(cfg);wrong[key]='wrong';put(wrong,raw+'index.json')
        with pytest.raises(ValueError,match=key):verify(tmp_path,repo)
    put(cfg,'https://raw.githubusercontent.com/tailolicon/hachimi-tl-vi/release/index.json')
    with pytest.raises(ValueError,match='meta.json'):verify(tmp_path,repo)
    with pytest.raises(ValueError,match='identity'):verify(tmp_path,'')
