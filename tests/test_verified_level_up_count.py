from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard

SOURCE = "在农田中累计提升蔬菜Lv100次"


def _errors(target: str) -> list[str]:
    guard = TranslationQualityGuard(Path(__file__).resolve().parents[1] / "glossary")
    return guard.validate(SOURCE, target, source_path="text_data_dict.json", json_path=["66", "508103"])


def test_level_up_count_accepts_only_the_exact_count() -> None:
    assert "numeric_token_mismatch" not in _errors("Nâng Lv rau củ trên nông trại tổng cộng 100 lần")
    assert "numeric_token_mismatch" in _errors("Nâng Lv rau củ trên nông trại tổng cộng 10 lần")
    assert "numeric_token_mismatch" in _errors("Nâng Lv rau củ trên nông trại nhiều lần")
