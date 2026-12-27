from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
from scripts.harden_verified_named_skill_scope import ROWS, harden

ROOT = Path(__file__).resolve().parents[1]


def _check(g, source, target, category, key):
    ctx = dict(source_path='text_data_dict.json', json_path=[category,key])
    assert g.validate(source,target,**ctx) == [], key
    assert semantic_guard_flags(source,target,**ctx) == [], key


def test_nine_exact_named_skill_contexts():
    g = TranslationQualityGuard(ROOT/'glossary')
    for key,source,jp,target,_,_,_ in ROWS:
        _check(g, source, target, '47',key)
    for i in range(1,4):
        _check(g,'战栗之奔','Bước Chạy Mê Hoặc','147',f'203940{i}')
        _check(g,'可获得「激动人心的跑法」技能灵感的因子',
               'Spark có thể nhận Skill Hint 「Bước Chạy Mê Hoặc」','172',f'203940{i}')


def test_exact_title_masks_preserve_real_race_style_power_and_skill_hint():
    g = TranslationQualityGuard(ROOT/'glossary')
    ctx = dict(source_path='text_data_dict.json',json_path=['5','1'])
    for source,target,flag in [
        ('跑法','Lối chạy','community_required:common.style'),
        ('比赛','Trận thi','locked_term_required:race.generic'),
        ('力量','Sức mạnh','community_required:common.stat.power'),
    ]:
        assert flag in g.validate(source,target,**ctx)
    assert 'community_required:common.skill_hint' in g.validate(
        '可获得「激动人心的跑法」技能灵感的因子','Spark có thể nhận 「Bước Chạy Mê Hoặc」',
        source_path='text_data_dict.json',json_path=['172','2039401'])
    assert not harden(ROOT)
