import json,os,subprocess
from pathlib import Path
import pytest
from scripts.translation_review_common import context_snapshot_hash,item_scoped_policy_hash,item_scoped_context_hash
ROOT=Path(__file__).resolve().parents[1]
def test_exact_guard_registry_bytes_change_only_item_policy(tmp_path):
    before_global=context_snapshot_hash(tmp_path);before=item_scoped_policy_hash(tmp_path)
    p=tmp_path/'src/hachimi_tl_vi/item_alias_scope.py';p.parent.mkdir(parents=True);p.write_text('first exact registry\n')
    assert item_scoped_policy_hash(tmp_path)!=before
    assert context_snapshot_hash(tmp_path)==before_global
    before=item_scoped_policy_hash(tmp_path);p.write_bytes(b'first exact registry\r\n')
    assert item_scoped_policy_hash(tmp_path)==before
    p.write_text('second exact registry\n');assert item_scoped_policy_hash(tmp_path)!=before
def test_new_numeric_item_context_locality():
    meta=json.loads((ROOT/'tests/fixtures/verified_mission66_hashed_single_amount_metadata.json').read_bytes())
    r=next(x for x in meta['rows'] if x['source_path']=='hashed_dict.json')
    g=os.environ.get('HACHIMI_PINNED_SOURCE_REPO',str(ROOT));pin=meta['source_pin']
    try: raw=subprocess.check_output(['git','-C',g,'--no-lazy-fetch','show',f"{pin}:work/source_batches/batch-{r['batch']:05d}.json"],stderr=subprocess.DEVNULL)
    except (OSError,subprocess.CalledProcessError):pytest.skip('exact pinned batch unavailable')
    s=next(x['source_text'] for x in json.loads(raw)['entries'] if x['uid']==r['uid'])
    def h(source,path,locator):return item_scoped_context_hash(key=locator[0],source=source,source_path=path,json_path=locator,locked_terms=[],community_terms=[])
    assert h(s,r['source_path'],r['json_path']) is not None
    assert h(s+'!',r['source_path'],r['json_path']) is None
    assert h(s,r['source_path'],['unrelated']) is None
    assert h(s,'localize_dict.json',r['json_path']) is None
def test_review_workflow_tracks_exact_guard_inputs():
    for name in ['sync-translation-review-plan.yml','merge-translation-review.yml']:
        s=(ROOT/'.github/workflows'/name).read_text()
        for path in ['item_alias_scope.py','numeric_unit_identity.py','verified_mission66_values.py','verified_mission67_values.py']:
            assert f'- "src/hachimi_tl_vi/{path}"' in s
    s=(ROOT/'.github/workflows/sync-translation-review-plan.yml').read_text()
    for path in ['item_alias_scope.py','numeric_unit_identity.py','verified_mission66_values.py','verified_mission67_values.py']:
        assert f'src/hachimi_tl_vi/{path} \\' in s
