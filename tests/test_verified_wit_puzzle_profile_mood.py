from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
ROOT=Path(__file__).resolve().parents[1]

def test_interlocking_puzzle_is_not_wit_stat_but_separate_stat_is_checked():
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["165","1143"])
    assert not g.validate("解智力扣","Giải đố tháo vòng",**ctx)
    assert g.validate("解智力扣 智力+10","Giải đố tháo vòng, trí tuệ+10",**ctx)
    assert not g.validate("解智力扣 智力+10","Giải đố tháo vòng, Wit+10",**ctx)

def test_earmuff_profile_habit_is_ordinary_enthusiasm_not_named_mood():
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["166","1104"])
    s="换衣服时最后带上耳罩，充满了干劲"
    t="Thay đồ xong mới đeo chụp tai, tràn đầy nhiệt huyết."
    assert not g.validate(s,t,**ctx)
    assert g.validate(s+" 干劲提高1级",t+" Tinh thần tăng 1 cấp",**ctx)
    assert not g.validate(s+" 干劲提高1级",t+" Mood tăng 1 cấp",**ctx)
