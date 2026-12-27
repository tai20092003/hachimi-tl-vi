import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from hachimi_tl_vi.context_registry import select_relevant_characters
from hachimi_tl_vi.model import SourceEntry
from scripts.translation_review_common import source_bridge_term_matches

ROOT=Path(__file__).resolve().parents[1]


def test_mood_bridge_honors_existing_and_verified_exact_phrase_contexts():
    guard=TranslationQualityGuard(ROOT/"glossary")
    bridge=json.loads((ROOT/"glossary/source_bridge_terms.json").read_bytes())["terms"]
    context=dict(source_path="text_data_dict.json",json_path=["147","202312"])
    assert not guard.validate("干劲十足","Khí thế tràn đầy",**context)
    assert not any(t["id"]=="state.mood" for t in source_bridge_term_matches("干劲十足","Khí thế tràn đầy",bridge,**context))
    for source,target,ctx in [
        ("太有干劲，被宠过头了","Hăng hái quá mức, cũng được chiều quá mức",dict(source_path="text_data_dict.json",json_path=["181","501106401"])),
        ("个个都充满了干劲呢。","Ai cũng tràn đầy nhiệt huyết nhỉ.",dict(source_path="character_system_text_dict.json",json_path=["1129","91012"])),
    ]:
        assert not guard.validate(source,target,**ctx)
        assert not source_bridge_term_matches(source,target,bridge,**ctx)
    assert guard.validate("干劲下降","Tinh thần giảm",**context)
    assert not guard.validate("干劲下降","Mood giảm",**context)


def test_believe_name_vs_general_faith_and_lawn_vs_race_surface():
    guard=TranslationQualityGuard(ROOT/"glossary")
    context=dict(source_path="character_system_text_dict.json",json_path=["1129","20025"])
    source="怀有强烈的信念！"
    assert not guard.validate(source,"Luôn có niềm tin mãnh liệt!",**context)
    assert guard.validate(source+" 信念","Luôn có niềm tin mãnh liệt!",**context)
    assert guard.validate("信念","Niềm tin",**context)
    assert not guard.validate("信念","Believe",**context)
    chars=json.loads((ROOT/"glossary/characters.json").read_bytes())
    entry=SourceEntry("test","text_data",source,{})
    assert "1095" not in select_relevant_characters([entry],chars)
    assert "1095" in select_relevant_characters([entry,SourceEntry("name","text_data","信念",{})],chars)
    assert not guard.validate("穿着全身绿色的紧身衣伪装成草地…！","Mặc đồ bó xanh để giả thành bãi cỏ…!",**context)
    assert guard.validate("草地","Bãi cỏ",source_path="text_data_dict.json",json_path=["111","1"])
    assert not guard.validate("草地","Turf",source_path="text_data_dict.json",json_path=["111","1"])


def test_distinct_unyielding_vows_do_not_inherit_passionate_vow_alias():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["142","1"])
    assert not guard.validate("不可动摇的热血誓言・短距离","Unyielding Vow - Sprint",**ctx)
    assert not guard.validate("不可动摇的热血誓言・英里","Unyielding Vow - Mile",**ctx)
    assert guard.validate("热血誓言","Unyielding Vow",**ctx)
    assert not guard.validate("热血誓言","Passionate Vow",**ctx)
