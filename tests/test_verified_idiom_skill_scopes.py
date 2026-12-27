from pathlib import Path
import json,copy
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_idiom_skill_scopes import RULES
from scripts.review_finding_resolution import refresh_review_resolutions
ROOT=Path(__file__).resolve().parents[1]

def test_actual_dialogue_idioms_do_not_force_skill_titles():
    g=TranslationQualityGuard(ROOT/'glossary')
    pairs=(
      (['1011','95000'],'为了胜利，我会继续努力精进的。','Vì chiến thắng, em sẽ tiếp tục cố gắng rèn giũa bản thân.'),
      (['1012','20011'],'可恶～……情绪一直都上不来啊。\r\n这种状态的话\r\n还怎么堂堂正正地单挑啊……','Đáng ghét～… cảm xúc cứ không lên nổi.\r\nPhong độ thế này\r\nlàm sao mà đấu tay đôi đường hoàng được đây…'),
      (['1012','91001'],'……真是的。想要恶作剧的话\r\n就给我堂堂正正的干啊。突然从背后\r\n挠痒痒什么的太卑鄙了……','… Thiệt tình. Muốn bày trò nghịch ngợm thì\r\ncũng phải làm đường hoàng chứ. Bất ngờ lao tới từ phía sau\r\nđể cù lét người ta là hèn quá đấy…'),
      (['1013','93004'],'将至高无上的荣誉和感谢献给你。','Xin dâng lên bạn vinh dự cao quý nhất cùng lòng biết ơn.'),
    )
    for path,source,target in pairs:
        assert not g.validate(source,target,source_path='character_system_text_dict.json',json_path=path),(source,path)

def test_all_16_actual_title_and_factor_keys_remain_strict():
    g=TranslationQualityGuard(ROOT/'glossary');n=0
    for _,_,target,alias,scope in RULES:
        for path in scope['json_path_prefixes']:
            source=alias if path[0]!='172' else f'能获得「{alias}」技能折扣的因子'
            good=target if path[0]!='172' else f'Spark giúp giảm giá Skill 「{target}」'
            bad='Tên khác' if path[0]!='172' else 'Spark giúp giảm giá Skill 「Tên khác」'
            ctx=dict(source_path='text_data_dict.json',json_path=path)
            assert not g.validate(source,good,**ctx),(path,g.validate(source,good,**ctx))
            assert g.validate(source,bad,**ctx),path
            n+=1
    assert n==16

def test_old_prose_finding_requires_actual_known_evidence_and_no_named_skill_overlap():
    ids={'cf-2411aab42ba1820a','cf-76bb24521375c568','cf-aa96f099a1027a81','cf-ce19b29487f0f44b','cf-dae17683dc3fd50f'}
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes())
    chosen=[copy.deepcopy(r) for r in ledger['findings'] if r['finding_id'] in ids]
    assert len(chosen)==5
    current=refresh_review_resolutions(ROOT,{'schema_version':1,'findings':chosen})
    assert all(r['canonical_resolution']['layer']=='context_guard' for r in current['findings'])
    row=copy.deepcopy(chosen[0]);row['evidence'].append({'source_path':'text_data_dict.json','json_path':['47','100851'],'source_text':'至高无上','current_text':'Hãy Là Tối Thượng'})
    current=refresh_review_resolutions(ROOT,{'schema_version':1,'findings':[row]})
    assert current['findings'][0]['canonical_resolution'] is None
