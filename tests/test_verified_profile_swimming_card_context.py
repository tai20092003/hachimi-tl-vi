from pathlib import Path
import json, shutil
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import load_community_terms,load_locked_terms,community_term_matches,locked_term_matches
ROOT=Path(__file__).resolve().parents[1]

def test_profile_skill_or_stat_aliases_mask_only_proven_narrative_phrases():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["144","1086"])
    s="将至高无上的爱献给比赛……\\n绝世独立，绽放于顶点的魔性之花"
    t="Dâng tình yêu cao cả nhất cho cuộc đua…\\nĐóa hoa mê hoặc độc nhất, nở rộ nơi đỉnh cao"
    assert not guard.validate(s,t,**ctx)
    # Complete pinned-title inventory now proves this adjective is not a
    # Skill in the profile context, even if repeated; actual title keys remain strict.
    assert not guard.validate("至高无上的爱 至高无上","Tình yêu cao cả nhất, tối cao",**ctx)
    assert guard.validate("至高无上","Tối cao",source_path="text_data_dict.json",json_path=["47","100851"])
    ctx=dict(source_path="text_data_dict.json",json_path=["144","1100"])
    s="悠然自得、不骄不躁而又充满毅力。\\n永不言弃的有骨气的赛马娘"
    t="Ung dung tự tại, không kiêu căng nóng vội mà đầy nghị lực.\\nMột Mã Nương đầy khí phách, không bao giờ bỏ cuộc"
    assert not guard.validate(s,t,**ctx)
    assert guard.validate("充满毅力 毅力+10","Đầy nghị lực, nghị lực+10",**ctx)

def test_swimming_distance_does_not_require_racing_long_but_regression_retained(tmp_path):
    ctx=dict(source_path="text_data_dict.json",json_path=["138","30"])
    s="长距离游泳";t="Bơi đường dài"
    assert not locked_term_matches(s,t,load_locked_terms(ROOT),**ctx)
    assert not community_term_matches(None,s,t,load_community_terms(ROOT),**ctx)
    guard=TranslationQualityGuard(ROOT/"glossary")
    assert guard.validate("长距离","Cự ly dài",source_path="text_data_dict.json",json_path=["111","1"])
    # Fixture the old historical review so this test remains valid after a
    # real later accepted review supersedes that old decision in live memory.
    for file in ("term_registry.json","ui_community_terms.json","source_bridge_terms.json"):
        shutil.copy2(ROOT/"glossary"/file,tmp_path/file)
    (tmp_path/"translation_regressions.generated.json").write_text(json.dumps({"entries":[{"id":"old_review","uid":"zhcn:ede1fe6de89e12e7f1a7d315","scope":"uid","source_text":s,"rejected_targets":[t],"approved_target":"Bơi cự ly Long"}]}),encoding="utf8")
    historical=TranslationQualityGuard(tmp_path)
    assert historical.validate(s,t,**ctx)==["known_bad_regression:old_review"]

def test_card_title_fluttering_is_not_same_individual_skill():
    guard=TranslationQualityGuard(ROOT/"glossary")
    s="☆闪亮★心动☆雀跃∞美妙∞"
    t="☆Lấp Lánh★Rung Động☆Hân Hoan∞Marvelous∞"
    ctx=dict(source_path="text_data_dict.json",json_path=["14","105501"])
    assert not guard.validate(s,t,**ctx)
    assert guard.validate(s+" 心动",t,**ctx)
    assert guard.validate("心动","Rung động",source_path="text_data_dict.json",json_path=["47","1"])
