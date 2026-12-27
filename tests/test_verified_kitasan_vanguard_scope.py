from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
from scripts.harden_verified_kitasan_vanguard_scope import (
    KITA_SOURCE,KITA_ALIASES,KITA_TITLE,VANGUARD_SOURCE,VANGUARD_TITLE,harden,
)

ROOT=Path(__file__).resolve().parents[1]


def test_eight_exact_kitasan_title_records_and_distinct_vanguard():
    g=TranslationQualityGuard(ROOT/'glossary')
    rows=[('47','120681',KITA_SOURCE,KITA_TITLE),('47','920681',KITA_SOURCE,KITA_TITLE),
          ('47','201191',VANGUARD_SOURCE,VANGUARD_TITLE)]
    for i in range(1,4):
        rows.extend([
            ('147',f'1068030{i}',KITA_ALIASES[0],KITA_TITLE),
            ('172',f'1068030{i}','速度上限和根性上限提升 ,\\n能获得「众星捧月 一马当先！」技能折扣的因子',
             'Tăng giới hạn Speed và Guts,\\nSpark giúp giảm chi phí học Skill 「'+KITA_TITLE+'」'),
        ])
    for category,key,source,target in rows:
        ctx=dict(source_path='text_data_dict.json',json_path=[category,key])
        assert not g.validate(source,target,**ctx), key
        assert not semantic_guard_flags(source,target,**ctx), key


def test_actual_pioneer_and_ahead_of_everyone_locks_not_relaxed():
    g=TranslationQualityGuard(ROOT/'glossary')
    assert 'locked_term_required:skill.dareyori_mae_e' in g.validate(
        '一马当先！','Tớ của mọi người',source_path='text_data_dict.json',json_path=['47','202691'])
    assert 'locked_term_required:reviewed.skill_name.8317e6923da1' in g.validate(
        '先锋','Bí quyết tiên phong',source_path='text_data_dict.json',json_path=['47','202952'])
    # Gold 201191 and white base factor are different Skill identities.
    assert not g.validate('保持领先','Giữ vững dẫn đầu',source_path='text_data_dict.json',json_path=['47','201192'])
    assert not harden(ROOT)
