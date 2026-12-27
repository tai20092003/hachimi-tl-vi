from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_vivlos_desert_jewel import SOURCE,TARGET
ROOT=Path(__file__).resolve().parents[1]

def test_actual_vivlos_evolved_skill_is_desert_not_dessert_currency():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='text_data_dict.json',json_path=['47','109102111'])
    assert not g.validate(SOURCE,TARGET,**ctx)
    assert g.validate(SOURCE,'Mê mẩn viên ngọc bánh ngọt',**ctx)
    assert g.validate(SOURCE,'Mê mẩn Jewel bánh ngọt',**ctx)
    assert not any('currency.jewel' in x for x in g.validate(SOURCE,TARGET,**ctx))
    ctx=dict(source_path='localize_dict.json',json_path=['ShopTest'])
    assert g.validate('宝石','Đá quý',**ctx)
    assert not g.validate('宝石','Jewel',**ctx)
    assert g.validate(SOURCE+' 宝石',TARGET,**ctx)
    assert not g.validate(SOURCE+' 宝石',TARGET+' Jewel',**ctx)
