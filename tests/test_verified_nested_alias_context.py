from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard

ROOT=Path(__file__).resolve().parents[1]


def test_confirmed_narrative_power_and_single_event_title_not_stat():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for source,target,path in [
        ("把憧憬变成力量！","Biến niềm ngưỡng mộ thành sức mạnh!",["1114","1250"]),
        ("那天的约定给我带来了力量……\n无论多远都能继续努力！","Lời hẹn ngày ấy tiếp thêm sức mạnh cho em…\nDù xa đến đâu em vẫn có thể cố gắng!",["1114","20003"]),
        ("知识就是力量呢。","Tri thức chính là sức mạnh mà.",["1119","91004"]),
        ("用这份力量，抓住胜利。","Dùng sức mạnh này để nắm lấy chiến thắng.",["1129","1"]),
    ]:
        assert not guard.validate(source,target,source_path="character_system_text_dict.json",json_path=path)
    assert not guard.validate("力量的泉源","Nguồn sức mạnh",source_path="text_data_dict.json",json_path=["181","501014518"])
    assert guard.validate("把憧憬变成力量，力量+10","Biến niềm ngưỡng mộ thành sức mạnh, +10",source_path="text_data_dict.json",json_path=["181","1"])
    assert not guard.validate("力量+10","Power+10",source_path="text_data_dict.json",json_path=["147","1"])
    assert not guard.validate("精神力量","Sức mạnh tinh thần",source_path="text_data_dict.json",json_path=["147","3100801"])
    assert not guard.validate("精神力","Nghị lực",source_path="text_data_dict.json",json_path=["147","1"])


def test_race_names_game_brand_and_exact_goal_race_label():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["111","1"])
    assert not guard.validate("京都赛马娘锦标","Kyoto Uma Musume Stakes",**ctx)
    assert not guard.validate("阪神赛马娘锦标","Hanshin Uma Musume Stakes",**ctx)
    assert guard.validate("京都赛马娘锦标","Kyoto Himba Stakes",**ctx)
    assert guard.validate("阪神赛马娘锦标","Hanshin Himba Stakes",**ctx)
    assert not guard.validate("中山赛马娘锦标","Nakayama Uma Musume Stakes",**ctx)
    assert guard.validate("赛马娘参加京都赛马娘锦标","Tham gia Kyoto Uma Musume Stakes",**ctx)
    assert not guard.validate("赛马娘参加京都赛马娘锦标","Mã Nương tham gia Kyoto Uma Musume Stakes",**ctx)
    assert not guard.validate("赛马娘，Pretty Derby！","Umamusume: Pretty Derby!",source_path="character_system_text_dict.json",json_path=["1129","12"])
    assert not guard.validate("目标比赛","Goal Race",source_path="localize_dict.json",json_path=["SingleMode585006"],key="SingleMode585006")
    assert guard.validate("参加目标比赛","Tham gia mục tiêu",source_path="localize_dict.json",json_path=["SingleMode0164"],key="SingleMode0164")


def test_exact_social_and_support_effect_titles_are_not_nested_skill_labels():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["181","400004201"])
    assert not guard.validate("从追踪者：三，开始交流","Bắt đầu giao lưu với ba người theo dõi",**ctx)
    assert not guard.validate("追踪者","Kẻ truy đuổi",source_path="text_data_dict.json",json_path=["147","1"])
    assert not guard.validate("Mission『心灵的营养补给』","Mission『Tiếp tế dinh dưỡng cho tâm hồn』",source_path="text_data_dict.json",json_path=["150","30141"])
    assert not guard.validate("营养补给","Bổ sung dinh dưỡng",source_path="text_data_dict.json",json_path=["147","1"])
    assert not guard.validate("这就是我的赛马娘偶像道☆","Đây chính là con đường thần tượng Mã Nương của tôi☆",source_path="text_data_dict.json",json_path=["150","30017"])


def test_light_hello_alias_only_in_independently_verified_records():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["120","14"])
    assert not guard.validate("骏川手纲和光辉致意","Hayakawa Tazuna và Light Hello",**ctx)
    assert guard.validate("骏川手纲和光辉致意","Hayakawa Tazuna và Fine Motion",**ctx)
    assert not guard.validate("光辉致意②","Light Hello②",source_path="text_data_dict.json",json_path=["68","227"])
    assert not guard.validate("光辉致意②","Lời chào rạng rỡ②",source_path="text_data_dict.json",json_path=["99","227"])
