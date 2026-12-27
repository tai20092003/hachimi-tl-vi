import pytest

from hachimi_tl_vi.bridge_credit import VERIFIED_CREDITS
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard


@pytest.mark.parametrize("key", sorted(VERIFIED_CREDITS))
def test_verified_credit_omits_only_the_pinned_bridge_line(key):
    source, target = VERIFIED_CREDITS[key]
    context = dict(source_path="text_data_dict.json", json_path=["17", key])
    assert structural_qa(source, target, **context)["passed"]
    assert not structural_qa(source, target)["passed"]
    assert not structural_qa(source, target, source_path="text_data_dict.json", json_path=["18", key])["passed"]
    assert not structural_qa(source + "!", target, **context)["passed"]
    assert not structural_qa(source, target.replace("Cygames", "Another"), **context)["passed"]
    assert not structural_qa(source, target + "\\nBản dịch tiếng Trung: yingyingyingqwq", **context)["passed"]
    assert not structural_qa(source, target + "{0}", **context)["passed"]
    guard = TranslationQualityGuard("glossary")
    assert "verified_bridge_credit_mismatch" in guard.validate(source, target + "!", **context)
    assert "verified_bridge_credit_mismatch" not in guard.validate(source, target, **context)
