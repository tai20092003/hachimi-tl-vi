import hashlib,json,os,subprocess
from pathlib import Path
import pytest
from hachimi_tl_vi.numeric_unit_identity import verified_mission_threshold_value,verified_unit_equivalence
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
ROOT=Path(__file__).resolve().parents[1]
F=json.loads((ROOT/'tests/fixtures/verified_mission66_hashed_single_amount_metadata.json').read_bytes())
def test_exact_numeric_registry_metadata_and_scope_exclusions():
    from hachimi_tl_vi.verified_mission66_values import CATEGORY66_SINGLE_AMOUNT
    from hachimi_tl_vi.numeric_unit_identity import _VERIFIED_HASHED_SINGLE_AMOUNTS
    assert len(CATEGORY66_SINGLE_AMOUNT)==303 and len(_VERIFIED_HASHED_SINGLE_AMOUNTS)==28
    assert len(F['rows'])==331 and len(F['legacy_current_hold'])==25 and len(F['excluded_multi'])==3
    for r in F['rows']:
        m=CATEGORY66_SINGLE_AMOUNT if r['source_path']=='text_data_dict.json' else _VERIFIED_HASHED_SINGLE_AMOUNTS
        assert m[r['json_path'][-1]]==(r['source_fingerprint'],r['value'])
    for r in F['legacy_current_hold']+F['excluded_multi']:
        assert r['json_path'][-1] not in CATEGORY66_SINGLE_AMOUNT
def test_exact_original_sources_and_numeric_native_semantic_rejection():
    g=os.environ.get('HACHIMI_PINNED_SOURCE_REPO',str(ROOT));pin=F['source_pin'];batches={}
    try:subprocess.run(['git','-C',g,'--no-lazy-fetch','cat-file','-e',pin+':work/source_batches/batch-00001.json'],check=True,capture_output=True)
    except (OSError,subprocess.CalledProcessError):pytest.skip('exact pin not materialized on this runner')
    q=TranslationQualityGuard(ROOT/'glossary')
    for r in F['rows']:
        b=r['batch']
        if b not in batches:batches[b]=json.loads(subprocess.check_output(['git','-C',g,'--no-lazy-fetch','show',f'{pin}:work/source_batches/batch-{b:05d}.json']))['entries']
        x=next(x for x in batches[b] if x['uid']==r['uid']);s=x['source_text'];c=dict(source_path=r['source_path'],json_path=r['json_path'])
        assert x['source_path']==c['source_path'] and x['json_path']==c['json_path'] and hashlib.sha256(s.encode()).hexdigest()==r['source_fingerprint']
        v=r['value'];assert verified_mission_threshold_value(s,**c)==v
        good=f'{v/1000000:g}'.replace('.',',')+' triệu' if v>=1000000 else f'{v//1000} nghìn'
        for t in (good,f'{v:,}'.replace(',','.')):
            assert verified_unit_equivalence(s,t,**c)
            assert 'numeric_token_mismatch' not in q.validate(s,t,**c)
            assert 'numeric_token_mismatch' not in semantic_guard_flags(s,t,**c)
        for bad in (f'{v+1000}',good+' 2','-'+good,'+'+good,good+' tỷ'):
            assert not verified_unit_equivalence(s,bad,**c)
            assert 'numeric_token_mismatch' in q.validate(s,bad,**c)
            assert 'numeric_token_mismatch' in semantic_guard_flags(s,bad,**c)
        assert verified_mission_threshold_value(s+'!',**c) is None
        assert verified_mission_threshold_value(s,source_path='localize_dict.json',json_path=r['json_path']) is None
        assert verified_mission_threshold_value(s,source_path=r['source_path'],json_path=['invalid']) is None
