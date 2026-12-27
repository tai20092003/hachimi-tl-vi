from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_belief_concepts import BELIEF_PHRASES,POWER_PHRASES
ROOT=Path(__file__).resolve().parents[1]


def test_all_20_verified_ordinary_belief_phrases_do_not_require_character_name():
    g=TranslationQualityGuard(ROOT/'glossary')
    for s in BELIEF_PHRASES:
        errs=g.validate(s,'Niềm tin',source_path='text_data_dict.json',json_path=['88','1'])
        assert 'character_name_required:1095' not in errs,s
    for s in POWER_PHRASES:
        errs=g.validate(s,'Sức mạnh của niềm tin',source_path='text_data_dict.json',json_path=['88','1'])
        assert not any('stat.power' in e for e in errs),s
    assert len(BELIEF_PHRASES)==20

def test_actual_character_name_and_mechanically_distinct_power_still_required():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='text_data_dict.json',json_path=['6','1095'])
    assert 'character_name_required:1095' in g.validate('信念','Niềm tin',**ctx)
    assert not g.validate('信念','Believe',**ctx)
    ctx=dict(source_path='character_system_text_dict.json',json_path=['1033','91019'])
    assert not g.validate('…信念同学。','… Bạn Believe.',**ctx)
    assert 'character_name_required:1095' in g.validate('…信念同学。','… Bạn niềm tin.',**ctx)
    ctx=dict(source_path='text_data_dict.json',json_path=['48','100103211'])
    s='将自己所承载的强烈信念化为力量\\n在最终弯道上大幅提升速度\\n＜长距离＞'
    t='Biến niềm tin mãnh liệt mà mình mang theo thành sức mạnh\\nTăng mạnh tốc độ ở khúc cua cuối\\n＜Long＞'
    errs=g.validate(s,t,**ctx)
    # Speed/race-description policy is independent; no forced Believe or Power.
    assert not any('character_name_required:1095' in e or 'stat.power' in e for e in errs),errs
    assert g.validate(s,t.replace('Long','Cự ly dài'),**ctx)
    ctx=dict(source_path='text_data_dict.json',json_path=['143','35'])
    s='在复苏的故乡作为舞台的决战中，为了开拓大家的未来\\n怀揣着对船桥的热爱，展现出坚定不移的力量'
    t='Trong trận quyết chiến tại quê nhà đang hồi sinh, để mở lối tương lai cho mọi người,\\nôm trọn tình yêu dành cho Funabashi, thể hiện sức mạnh kiên định không lay chuyển'
    assert not g.validate(s,t,**ctx),g.validate(s,t,**ctx)
    ctx=dict(source_path='localize_dict.json',json_path=['Test'])
    assert g.validate('化信念为力量 力量','Biến niềm tin thành nội lực',**ctx)
    assert not g.validate('化信念为力量 力量','Biến niềm tin thành nội lực, Power',**ctx)
