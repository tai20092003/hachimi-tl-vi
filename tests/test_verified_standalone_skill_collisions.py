from pathlib import Path

from hachimi_tl_vi.numeric_unit_identity import is_verified_unit_scope, verified_unit_equivalence
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags

ROOT = Path(__file__).resolve().parents[1]
TITLES = [
    ('100103211', '日本第一的超毅力', 'Ý chí thép số một Nhật Bản'),
    ('100951', '正因心怀信念', 'Tâm Niệm, Chính Vì Tin'),
    ('900951', '正因心怀信念', 'Tâm Niệm, Chính Vì Tin'),
    ('102003211', '夏风领跑者', 'Kẻ dẫn đầu gió hè'),
    ('103502111', '千万马力！！！', '10.000.000 mã lực!!!'),
    ('105003111', '零延迟', 'Độ trễ bằng 0'),
    ('106601111', '输出1000万%！！', 'Công suất 10.000.000%!!'),
    ('105601111', '此乃吉兆！', 'Điềm lành đây!'),
    ('200331', '弧线教授', 'Giáo Sư Cung Tuyến'),
    ('200353', '弯道回复×', 'Hồi Phục Khúc Cua×'),
    ('202021', '强攻策', 'Cường Công Kế'),
    ('202061', '日本第一赛马娘', 'Mã Nương số một Nhật Bản'),
    ('203041', '怦然心动', 'Trái tim rung động'),
]


def test_thirteen_verified_titles_and_inherited_spark_descriptions():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    for key, source, target in TITLES:
        ctx = dict(source_path='text_data_dict.json', json_path=['47', key])
        assert not guard.validate(source, target, **ctx), key
        assert not semantic_guard_flags(source, target, **ctx), key
    for key in ['10950101', '10950102', '10950103']:
        ctx = dict(source_path='text_data_dict.json', json_path=['172', key])
        source = '能获得「正因心怀信念」技能折扣的因子'
        target = 'Spark giúp giảm giá Skill 「Tâm Niệm, Chính Vì Tin」'
        assert not guard.validate(source, target, **ctx), key
        assert not semantic_guard_flags(source, target, **ctx), key


def test_title_masks_do_not_relax_generic_terms_or_actual_character_names():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    cases = [
        ('毅力', 'Nghị lực', ['5', '3'], 'community_required:common.stat.guts'),
        # The exact real Top Runner title is a full-name lock only at 47/201271;
        # elsewhere the generic registry still enforces Front Runner.
        ('领跑者', 'Người dẫn đầu', ['47', '999'], 'locked_term_required:style.nige'),
        ('信念', 'Niềm tin', ['170', '1095'], 'character_name_required:1095'),
        ('吉兆', 'Điềm lành', ['170', '1083'], 'character_name_required:1083'),
        ('赛马娘', 'Uma Musume', ['5', '3'], 'community_required:common.world.umamusume'),
        ('心动', 'Trái tim rung động', ['47', '999'], 'locked_term_required:reviewed.skill_name.3346bd209f49'),
        ('宝石', 'Đá quý', ['5', '3'], 'locked_term_required:currency.jewel'),
    ]
    for source, target, path, flag in cases:
        assert flag in guard.validate(source, target, source_path='text_data_dict.json', json_path=path)
    assert not guard.validate('怦然心动的瞬间', 'Khoảnh khắc trái tim rung động',
                              source_path='text_data_dict.json', json_path=['14', '999'])


def test_number_word_localization_only_for_three_verified_skill_titles():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    wrong_targets = ['1.000.000 mã lực!!!', 'Độ trễ bằng 1', 'Công suất 10.000.000%!! 2']
    for (key, source, target), wrong in zip(TITLES[4:7], wrong_targets):
        ctx = dict(source_path='text_data_dict.json', json_path=['47', key])
        assert is_verified_unit_scope(source, **ctx)
        assert verified_unit_equivalence(source, target, **ctx)
        assert not verified_unit_equivalence(source, wrong, **ctx)
        assert 'numeric_token_mismatch' in guard.validate(source, wrong, **ctx)
        assert 'numeric_token_mismatch' in semantic_guard_flags(source, wrong, **ctx)
        outside = dict(source_path='text_data_dict.json', json_path=['47', '999'])
        assert not is_verified_unit_scope(source, **outside)
        assert not verified_unit_equivalence(source, target, **outside)
        assert 'numeric_token_mismatch' in guard.validate(source, target, **outside)
        assert 'numeric_token_mismatch' in semantic_guard_flags(source, target, **outside)

def test_previously_resolved_distinct_support_title_stays_resolved():
    import json
    from scripts.review_finding_resolution import refresh_review_resolutions
    from scripts.canonical_findings import active_findings
    ledger = json.loads((ROOT / 'glossary/canonical_findings.json').read_bytes())
    regenerated = 'cf-f260f3b9c8816da4'
    current = refresh_review_resolutions(ROOT, ledger)
    finding = next(row for row in current['findings'] if row['finding_id'] == regenerated)
    assert finding['canonical_resolution']['layer'] == 'context_guard'
    assert regenerated not in {row['finding_id'] for row in active_findings(current)}
    # A new/other source item is not covered merely by a matching old ID.
    wrong = dict(finding, canonical_resolution=None, evidence=[dict(finding['evidence'][0], json_path=['150','20045'])])
    from scripts.resolve_heart_flutter_support_title_finding import resolve
    assert not resolve(ROOT, ledger={'findings':[wrong]})
