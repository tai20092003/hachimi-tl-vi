from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_verified_veteran_umamusume import FINDING,TARGET
ROOT=Path(__file__).resolve().parents[1]

def test_verified_veteran_system_identity_across_all_four_source_paths():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for path,key in (("localize_dict.json",["Circle249001"]),("text_data_dict.json",["63","102"]),("hashed_dict.json",["10623456902605935600"]),("character_system_text_dict.json",["9001","260000"])):
        ctx=dict(source_path=path,json_path=key)
        assert not guard.validate("殿堂赛马娘",TARGET,**ctx)
        assert guard.validate("殿堂赛马娘","Mã Nương Điện Danh Vọng",**ctx)
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    assert FINDING not in {r["finding_id"] for r in active_findings(ledger)}

def test_veteran_compound_masks_only_its_nested_world_alias():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["63","102"])
    assert not guard.validate("殿堂赛马娘 和赛马娘","Veteran Umamusume và Mã Nương",**ctx)
    assert guard.validate("殿堂赛马娘 和赛马娘","Veteran Umamusume",**ctx)
    assert guard.validate("赛马娘","Veteran Umamusume",**ctx)
    assert not guard.validate("赛马娘","Mã Nương",**ctx)
