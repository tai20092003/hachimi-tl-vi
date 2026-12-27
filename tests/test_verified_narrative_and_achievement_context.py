from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
ROOT=Path(__file__).resolve().parents[1]

def test_exact_pinned_nonmechanical_contexts_do_not_force_stat_or_style():
    guard=TranslationQualityGuard(ROOT/"glossary")
    cases=[
        ("据说是证明赛马娘实现了梦想的辉煌力量。\\n可用于觉醒Lv强化。","Tương truyền đây là sức mạnh rực rỡ chứng minh Mã Nương đã thực hiện được ước mơ.\\nCó thể dùng để tăng Lv Thức Tỉnh.",["10","44"]),
        ("就是拥有认真迎战的意志力\\n和不轻言放弃的毅力！","Đó chính là ý chí nghiêm túc đón nhận thử thách\\nvà nghị lực không dễ bỏ cuộc!",["205","36"]),
        ("你似乎在训练时重新检视了自己跑法对吗？","Có vẻ bạn đã xem xét lại cách chạy của mình trong lúc tập luyện, đúng không?",["231","179"]),
    ]
    for source,target,path in cases:
        assert not guard.validate(source,target,source_path="text_data_dict.json",json_path=path)
    assert guard.validate("辉煌力量 力量+10","Sức mạnh rực rỡ, sức mạnh+10",source_path="text_data_dict.json",json_path=["10","44"])
    assert guard.validate("不轻言放弃的毅力 毅力+10","Nghị lực không dễ bỏ cuộc, nghị lực+10",source_path="text_data_dict.json",json_path=["205","36"])
    assert guard.validate("重新检视了自己跑法 跑法","Xem lại cách chạy, cách chạy",source_path="text_data_dict.json",json_path=["231","179"])

def test_senior_autumn_title_variants_and_separate_senior_class():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["111","195"])
    assert not guard.validate("古马级秋三冠","Senior Autumn Triple Crown",**ctx)
    assert guard.validate("古马级秋三冠","Senior Class",**ctx)
    assert guard.validate("古马级秋三冠 古马级","Senior Autumn Triple Crown",**ctx)
    assert not guard.validate("古马级秋三冠 古马级","Senior Autumn Triple Crown Senior Class",**ctx)
    assert not guard.validate("达成秋季古马三冠！","Chinh phục Senior Autumn Triple Crown!",source_path="text_data_dict.json",json_path=["181","501015316"])
