from pathlib import Path
import json

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags, load_locked_terms, locked_term_matches
from scripts.harden_verified_jp_skill_identity import ROWS, RISK_IDS, harden

ROOT = Path(__file__).resolve().parents[1]


def _ctx(category, key):
    return dict(source_path='text_data_dict.json', json_path=[category, key])


def test_exact_jp_skill_names_and_actual_gate_scope():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    terms = load_locked_terms(ROOT)
    for row in ROWS:
        key, source, target = row['id'], row['source'], row['draft']
        ctx = _ctx('47', key)
        assert guard.validate(source, target, **ctx) == [], key
        assert semantic_guard_flags(source, target, **ctx) == [], key
        assert any(flag.startswith(('community_required:', 'locked_term_required:'))
                   for flag in guard.validate(source, 'Tên kỹ năng sai', **ctx)), key
        outside = locked_term_matches(source, target, terms, **_ctx('47','999999'))
        assert all(match.get('target_vi') != target for match in outside), key


def test_eishin_and_mecha_title_families_keep_the_same_name_in_all_pinned_contexts():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    cases = [('此身为剑所天成 拔剑！', 'Giương Cao Thanh Kiếm Linh Hồn!', '47', '900471')]
    for i in range(1,4):
        cases.extend([
            ('此身为剑所天成,拔剑！', 'Giương Cao Thanh Kiếm Linh Hồn!', '147', f'1047010{i}'),
            ('耐力上限和智力上限提升 ,\\n能获得「此身为剑所天成 拔剑！」技能折扣的因子',
             'Tăng giới hạn Stamina và Wit ,\\nSpark giúp giảm giá Skill 「Giương Cao Thanh Kiếm Linh Hồn!」', '172', f'1047010{i}'),
            ('梦想的再生', 'Cách Tái Sinh Giấc Mơ', '147', f'210340{i}'),
            ('能获得「梦想的再生」技能折扣的因子', 'Spark giúp giảm giá Skill 「Cách Tái Sinh Giấc Mơ」', '172', f'210340{i}'),
        ])
    assert len(cases) == 13
    for source, target, category, key in cases:
        ctx = _ctx(category,key)
        assert guard.validate(source,target,**ctx) == [], key
        assert semantic_guard_flags(source,target,**ctx) == [], key


def test_exact_dual_alias_masks_do_not_disable_generic_concepts():
    guard = TranslationQualityGuard(ROOT / 'glossary')
    for source,target,category,key,flag in [
        ('赛事','Sự kiện','5','1','locked_term_required:race.generic'),
        ('心动','Bồi hồi','47','99999','locked_term_required:reviewed.skill_name.3346bd209f49'),
        # Restless now has its own exact 201281 title with current Mã Nương policy.
        ('悍马娘','Uma Musume bất kham','47','201281','locked_term_required:reviewed.skill_name.e03cd93256b6'),
        ('神鹰','Đại bàng','170','1014','character_name_required:1014'),
        ('力量','Sức mạnh','5','1','community_required:common.stat.power'),
        ('毅力','Nghị lực','5','1','community_required:common.stat.guts'),
    ]:
        assert flag in guard.validate(source, target, **_ctx(category,key)), source


def test_generated_bridge_risks_retire_via_compiled_scope_without_erasing_old_defers():
    risks = json.loads((ROOT/'glossary/source_bridge_risks.generated.json').read_bytes())
    decisions = json.loads((ROOT/'glossary/terminology_reviews.json').read_bytes())['decisions']
    registry = json.loads((ROOT/'glossary/term_registry.json').read_bytes())['terms']
    assert risks['summary']['untrusted_source_count'] == len(risks['untrusted_sources'])
    unresolved = {source for risk in risks['untrusted_sources'] for source in risk['zh_cn_exact']}
    assert not unresolved.intersection(row['source'] for row in ROWS if row['id'] in RISK_IDS)
    for row in ROWS:
        if row['id'] in RISK_IDS:
            assert any(d.get('source_zh_cn') == row['source'] and d.get('action') == 'defer' for d in decisions)
            assert any(t.get('locked') and row['source'] in t.get('zh_cn',[])
                       and ['47',row['id']] in t.get('json_path_prefixes',[])
                       and t.get('target_vi') == row['draft'] for t in registry)
    assert not harden(ROOT)
