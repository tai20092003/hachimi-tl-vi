from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_race_bonus_yodo_energy import ENERGY_KEYS
ROOT=Path(__file__).resolve().parents[1]

def test_yodo_race_identity_does_not_require_sprint_word_inside_proper_name():
    g=TranslationQualityGuard(ROOT/"glossary")
    for cat,key in [("28","400301"),("29","400301"),("32","4003"),("33","4003")]:
        ctx=dict(source_path="text_data_dict.json",json_path=[cat,key])
        assert not g.validate("淀短距离锦标","Yodo Tankyori Stakes",**ctx)
        assert g.validate("淀短距离锦标","Yodo Sprint Stakes",**ctx)
    assert g.validate("短距离","Cự ly ngắn",source_path="text_data_dict.json",json_path=["111","1"])

def test_race_bonus_label_preserves_percent_and_separate_race_meaning():
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["449","3"])
    assert not g.validate("赛事加成 <color=#ff6d26>100%</color>","Race Bonus <color=#ff6d26>100%</color>",**ctx)
    ctx=dict(source_path="text_data_dict.json",json_path=["487","3"])
    s="比赛加成<color=#ff6d26>提升了100％</color>"
    assert not g.validate(s,"Race Bonus<color=#ff6d26>tăng 100％</color>",**ctx)
    assert g.validate(s,"Race Bonus<color=#ff6d26>tăng 100%</color>",**ctx)
    assert not g.validate("比赛加成 和比赛","Race Bonus và Cuộc đua",**ctx)
    assert g.validate("比赛加成 和比赛","Race Bonus",**ctx)

def test_exact_eleven_training_energy_keys_do_not_change_race_or_narrative_stamina():
    g=TranslationQualityGuard(ROOT/"glossary")
    assert len(ENERGY_KEYS)==11
    for key in ENERGY_KEYS:
        path="text_data_dict.json" if len(key)==2 else ("hashed_dict.json" if key[0].isdigit() else "localize_dict.json")
        ctx=dict(source_path=path,json_path=key)
        assert not g.validate("消耗体力","Tiêu hao Energy",**ctx)
        assert g.validate("消耗体力","Tiêu hao thể lực",**ctx)
    for p,key in [("text_data_dict.json",["48","110441"]),("character_system_text_dict.json",["1016","91013"])]:
        flags=g.validate("消耗体力","Hao sức",source_path=p,json_path=key)
        assert not any("common.energy.verified_training_consumption" in f for f in flags)
