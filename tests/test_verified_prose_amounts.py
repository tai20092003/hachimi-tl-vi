from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard

LIGHT_YEARS = "希望能到达──「FTL」的境界。\\n因为我「想探索」138亿光年的彼端。"
SUBSCRIBERS = "在4.5周年纪念活动中，\\n频道订阅人数达到1000万"


def _flagged(source: str, target: str, path: list[str]) -> bool:
    guard = TranslationQualityGuard(Path(__file__).resolve().parents[1] / "glossary")
    return "numeric_token_mismatch" in guard.validate(source, target, source_path="text_data_dict.json", json_path=path)


def test_light_years_use_the_natural_magnitude() -> None:
    text = "Mong rằng sẽ đến được── cảnh giới 「FTL」.\\nVì tôi 「muốn khám phá」 bờ bên kia cách {} năm ánh sáng."
    assert not _flagged(LIGHT_YEARS, text.format("13,8 tỷ"), ["232", "1005"])
    assert _flagged(LIGHT_YEARS, text.format("138 tỷ"), ["232", "1005"])
    assert _flagged(LIGHT_YEARS, text.format("1,38 tỷ"), ["232", "1005"])
    assert _flagged(LIGHT_YEARS, text.format("13,8 tỷ"), ["232", "1006"])


def test_subscriber_count_keeps_the_anniversary_number() -> None:
    text = "Trong sự kiện kỷ niệm {} năm,\\nđạt {} người đăng ký kênh"
    assert not _flagged(SUBSCRIBERS, text.format("4.5", "10 triệu"), ["66", "730002"])
    assert _flagged(SUBSCRIBERS, text.format("4.5", "100 triệu"), ["66", "730002"])
    assert _flagged(SUBSCRIBERS, text.format("5", "10 triệu"), ["66", "730002"])
