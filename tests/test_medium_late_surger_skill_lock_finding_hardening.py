from pathlib import Path

import pytest
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_medium_late_surger_skill_lock_finding import SKILLS

ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("digest,alias,old,target,decision",SKILLS)
def test_verified_grade_title_has_compatible_canonical_terms(digest,alias,old,target,decision):
    guard=TranslationQualityGuard(ROOT/"glossary")
    context=dict(source_path="text_data_dict.json",json_path=["147","1"])
    assert not guard.validate(alias,target,**context)
    assert guard.validate(alias,old,**context)
    assert guard.validate(alias,target[:-1],**context)
    factor_context=dict(source_path="text_data_dict.json",json_path=["172","1"])
    assert not guard.validate(f"能获得「{alias}」技能折扣的因子",f"Spark giúp giảm giá Skill 「{target}」",**factor_context)
