import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from hachimi_tl_vi.dialogue_stat_scope import DIALOGUE_STAT_FIELD
from scripts.translation_review_common import (
    item_scoped_context_hash, load_community_terms, load_locked_terms,
    source_bridge_term_matches,
)

ROOT=Path(__file__).resolve().parents[1]
VOICE=dict(source_path="character_system_text_dict.json",json_path=["1129","1"])


def test_generic_voice_dialogue_not_forced_to_game_stat_english():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for source,target in [
        ("哇啊…！力量从身体里涌出来了！","Oa…! Sức mạnh đang trào dâng trong người!"),
        ("力量从身体里涌出来了！","Sức mạnh đang trào dâng!"),
        ("训练员！和神鹰一起飞向世界吧！首先就从耐力跑100圈开始！","Trainer! Cùng El Condor Pasa bay ra thế giới! Bắt đầu bằng 100 vòng chạy bền!"),
        ("这里正是展现雪国的毅力的时候！","Đây chính là lúc thể hiện nghị lực xứ tuyết!"),
        ("大家今天很有干劲呢。","Hôm nay mọi người hăng hái thật đấy."),
        ("新来的孩子们，个个都充满了干劲呢。","Các em mới tới đều tràn đầy nhiệt huyết nhỉ."),
    ]:
        assert not guard.validate(source,target,**VOICE),source


def test_explicit_mechanics_in_voice_and_nonvoice_scopes_stay_strict():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for source,wrong,right in [
        ("获得力量+10","Nhận sức mạnh+10","Nhận Power+10"),
        ("智力Buff","Buff trí tuệ","Buff Wit"),
        ("基础能力[耐力]","Chỉ số cơ bản [thể lực]","Chỉ số cơ bản [Stamina]"),
        ("毅力上限提升","Tăng giới hạn nghị lực","Tăng giới hạn Guts"),
        ("干劲提高1级","Tăng tinh thần 1 cấp","Mood tăng 1 cấp"),
        ("速度Buff","Buff tốc độ","Buff Speed"),
        ("力量","Sức mạnh","Power"),
    ]:
        assert guard.validate(source,wrong,**VOICE),source
        assert not guard.validate(source,right,**VOICE),source
    assert guard.validate("力量+10","Sức mạnh+10",source_path="localize_dict.json",json_path=["Stat1"])
    assert guard.validate("力量上限提升","Tăng giới hạn sức mạnh",source_path="text_data_dict.json",json_path=["172","1"])
    assert guard.validate("毅力","Nghị lực",source_path="text_data_dict.json",json_path=["147","1"])


def test_only_voice_item_fingerprints_change_for_the_new_metadata():
    locks=[r for r in load_locked_terms(ROOT) if r["id"]=="stat.power"]
    community=[r for r in load_community_terms(ROOT) if r["id"]=="common.stat.power"]
    def context(path,lock,comm):
        return item_scoped_context_hash(key=None,source="感到力量",source_path=path,json_path=["1","2"],locked_terms=lock,community_terms=comm)
    old_locks=[{k:v for k,v in r.items() if k!=DIALOGUE_STAT_FIELD} for r in locks]
    old_comm=[{k:v for k,v in r.items() if k!=DIALOGUE_STAT_FIELD} for r in community]
    assert context("text_data_dict.json",locks,community)==context("text_data_dict.json",old_locks,old_comm)
    assert context("character_system_text_dict.json",locks,community) is None
    assert context("character_system_text_dict.json",old_locks,old_comm)
