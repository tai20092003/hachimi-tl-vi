from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
ROOT=Path(__file__).resolve().parents[1]

def test_legend_race_aliases_and_daily_mode_share_official_identity():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["67","2004519"])
    assert not guard.validate("【期间限定任务】参加6次传奇赛事","【Nhiệm vụ giới hạn】Tham gia Legend Races 6 lần",**ctx)
    assert not guard.validate("参加6次传奇比赛","Tham gia Legend Race 6 lần",**ctx)
    assert guard.validate("参加6次传奇赛事","Tham gia Giải đấu Huyền thoại 6 lần",**ctx)
    assert not guard.validate("参加1次每日传奇赛事","Tham gia Daily Legend Races 1 lần",**ctx)
    assert guard.validate("参加1次每日传奇赛事","Tham gia Legend Races 1 lần",**ctx)
    ctx=dict(source_path="localize_dict.json",json_path=["Character0335"])
    assert not guard.validate("传奇比赛参赛中，无法移籍","Đang tham gia Legend Race, không thể chuyển đội",**ctx)

def test_legend_race_compound_does_not_hide_a_separate_race_noun():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["67","2004519"])
    assert not guard.validate("传奇比赛 和比赛","Legend Race và Cuộc đua",**ctx)
    assert guard.validate("传奇比赛 和比赛","Legend Race",**ctx)
    assert guard.validate("传奇赛事 和比赛","Legend Races",**ctx)
    assert guard.validate("比赛","Legend Race",**ctx)
