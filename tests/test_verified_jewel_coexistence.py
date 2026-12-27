from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_jewel_coexistence import SOURCE
from scripts.translation_review_common import load_source_bridge_config,source_bridge_term_matches
ROOT=Path(__file__).resolve().parents[1]

def test_actual_shop0136_requires_both_distinct_jewel_types():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(key='Shop0136',source_path='localize_dict.json',json_path=['Shop0136'])
    good='Dùng Jewel miễn phí trước\nSau đó dùng Jewel trả phí theo thứ tự mua'
    assert not g.validate(SOURCE,good,**ctx)
    terms=load_source_bridge_config(ROOT)["terms"]
    matched=[m for m in source_bridge_term_matches(SOURCE,good,terms,**ctx) if m['id'].startswith('currency.jewel.')]
    assert {m['id'] for m in matched}=={'currency.jewel.free.shop0136_coexistence','currency.jewel.paid.shop0136_coexistence'}
    assert all(m['accepted_present'] and not m['forbidden_present'] for m in matched)
    for wrong in (good.replace('Jewel miễn phí','Jewel'),good.replace('Jewel trả phí','Jewel')):
        assert any('source_bridge_required:currency.jewel.' in e for e in g.validate(SOURCE,wrong,**ctx))
        m=source_bridge_term_matches(SOURCE,wrong,terms,**ctx)
        assert any(x['id'].endswith('shop0136_coexistence') and not x['accepted_present'] for x in m)

def test_single_kind_jewel_keeps_inverse_forbiddance():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='localize_dict.json',json_path=['Shop0135'])
    assert not g.validate('免费宝石','Jewel miễn phí',**ctx)
    assert not g.validate('付费宝石','Jewel trả phí',**ctx)
    assert 'source_bridge_forbidden:currency.jewel.free' in g.validate('免费宝石','Jewel miễn phí và Jewel trả phí',**ctx)
    assert 'source_bridge_forbidden:currency.jewel.paid' in g.validate('付费宝石','Jewel trả phí và Jewel miễn phí',**ctx)
