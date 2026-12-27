from pathlib import Path
import json

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_verified_title_metadata import SONGS

ROOT=Path(__file__).resolve().parents[1]

def test_verified_track_titles_only_at_their_exact_pinned_metadata_keys():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for fid,(key,zh,ja,target,slug) in SONGS.items():
        ctx=dict(source_path="text_data_dict.json",json_path=["16",key])
        assert not guard.validate(zh,target,**ctx)
        assert guard.validate(zh,"Tên bài hát",**ctx)
        assert not guard.validate(zh,"Tên bài hát",source_path="text_data_dict.json",json_path=["128",key])
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    ids={r["finding_id"] for r in active_findings(ledger)}
    assert not ids.intersection(SONGS)
    assert "cf-d24e495cca4e7448" not in ids

def test_encounter_with_u_exact_skill_and_factor_titles_plus_inheritance():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for cat,key in (("47","111051"),("47","911051"),("147","11050201"),("147","11050202"),("147","11050203")):
        ctx=dict(source_path="text_data_dict.json",json_path=[cat,key])
        assert not guard.validate("U缘奇遇","Encounter with U",**ctx)
        assert guard.validate("U缘奇遇","Kỳ ngộ nhờ duyên U",**ctx)
    assert not guard.validate("U缘奇遇","Kỳ ngộ",source_path="text_data_dict.json",json_path=["181","1"])
    ctx=dict(source_path="text_data_dict.json",json_path=["172","11050201"])
    assert not guard.validate("能获得「U缘奇遇」技能折扣的因子","Spark giúp giảm giá Skill 「Encounter with U」",**ctx)
    assert guard.validate("能获得「U缘奇遇」技能折扣的因子","Spark giúp giảm giá Skill 「Kỳ ngộ」",**ctx)

def test_song_description_hashtag_masks_only_the_single_alias_occurrence():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["128","1182"])
    s="『#kawaii』『#梦幻柔软』『#心动不已？』\\n可爱是能传达到宇宙的暗号！呐，可以再多喜欢我一点吗？"
    t="『#kawaii』『#mộng mơ mềm mại』『#tim đập thình thịch?』\\nDễ thương là mật mã truyền đến tận vũ trụ! Này, cậu thích mình thêm chút nữa được không?"
    assert not guard.validate(s,t,**ctx)
    assert guard.validate(s+" 心动",t,**ctx)
    ctx=dict(source_path="text_data_dict.json",json_path=["47","1"])
    assert guard.validate("心动","Tim đập thình thịch",**ctx)
    assert not guard.validate("心动","Nhịp tim rộn ràng",**ctx)

def test_archive_compound_preserves_separate_generic_world_term():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="character_system_text_dict.json",json_path=["1132","10021"])
    s="赛马娘名鉴等级好像上升了。\n这是Love的结晶呢♪"
    assert not guard.validate(s,"Cấp Archive hình như đã tăng rồi.\nĐây là kết tinh của Love nhỉ♪",**ctx)
    assert guard.validate(s,"Cấp danh mục hình như đã tăng rồi.\nĐây là kết tinh của Love nhỉ♪",**ctx)
    ctx=dict(source_path="localize_dict.json",json_path=["TeamBuilding619002"])
    s="本次活动的赛马娘名鉴中\n已登记全部赛马娘！"
    assert not guard.validate(s,"Đã đăng ký tất cả Mã Nương\ntrong Archive của sự kiện này!",**ctx)
    assert guard.validate(s,"Đã đăng ký tất cả nhân vật\ntrong Archive của sự kiện này!",**ctx)
