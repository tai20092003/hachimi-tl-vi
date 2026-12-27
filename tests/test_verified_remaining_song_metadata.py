from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_remaining_song_metadata import SONGS
from scripts.canonical_findings import active_findings
ROOT=Path(__file__).resolve().parents[1]

def test_13_publisher_track_metadata_titles_at_exact_keys():
    guard=TranslationQualityGuard(ROOT/'glossary')
    for fid,key,zh,ja,target,slug,url in SONGS:
        ctx=dict(source_path='text_data_dict.json',json_path=['16',key])
        assert not guard.validate(zh,target,**ctx),(key,guard.validate(zh,target,**ctx))
        assert guard.validate(zh,'Tên bài khác',**ctx),key
        # Do not apply proper-name lock to a different title/context.
        other=guard.validate(zh,'Tên bài khác',source_path='text_data_dict.json',json_path=['181',key])
        assert not any('song.'+slug.replace('-','_') in x for x in other)
    assert len(SONGS)==13
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());active={r['finding_id'] for r in active_findings(ledger)}
    assert not active.intersection(r[0] for r in SONGS)
