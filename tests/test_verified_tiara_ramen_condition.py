from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_verified_tiara_ramen_condition import TIARA,GAUGE,BUD
ROOT=Path(__file__).resolve().parents[1]

def test_tiara_identity_at_seven_actual_profile_event_voice_keys():
    g=TranslationQualityGuard(ROOT/'glossary')
    s='我是莱茵力量！继承心意，\\n开拓道路，连接未来。\\n我想要成为这样的后冠赛马娘！';t='Tôi là Rhein Kraft! Kế thừa tâm ý,\\nmở lối đi và kết nối tương lai.\\nTôi muốn trở thành một Mã Nương tuyến Tiara như thế!'
    pairs=[('text_data_dict.json',['163','1109'],s,t),('text_data_dict.json',['88','10114'],s,t),('text_data_dict.json',['181','501109116'],'后冠赛马娘',TIARA),('text_data_dict.json',['181','501109404'],'后冠赛马娘',TIARA),('character_system_text_dict.json',['1109','20037'],'即使状态不好，也应该有\r\n能做的事情。后冠赛马娘们，\r\n一定也是这样挺过来的……！','Dù phong độ không tốt, chắc vẫn có\r\nđiều mình làm được. Các Mã Nương tuyến Tiara\r\nchắc cũng đã vượt qua như thế…!'),('character_system_text_dict.json',['1109','70001'],'后冠赛马娘既强大，又华丽……\r\n啊，之前也说过这话呢！\r\n……欸嘿嘿。','Mã Nương tuyến Tiara vừa mạnh mẽ, vừa lộng lẫy…\r\nÀ, trước đây em cũng nói câu này rồi nhỉ!\r\n… Ehehe.'),('character_system_text_dict.json',['1109','92002'],'准备OK！\r\n我已经复习过\r\n所有后冠赛马娘的影像了！','Chuẩn bị OK!\r\nEm đã xem lại\r\ntất cả thước phim về các Mã Nương tuyến Tiara rồi!')]
    for path,key,source,target in pairs:
        ctx=dict(source_path=path,json_path=key)
        assert not g.validate(source,target,**ctx),(key,g.validate(source,target,**ctx))
        assert g.validate(source,target.replace(TIARA,'Mã Nương đội vương miện'),**ctx)
    # Triple/double winners in race commentary are a different concept.
    errs=g.validate('三后冠赛马娘','Mã Nương vô địch Triple Tiara',source_path='race_jikkyo_message_dict.json',json_path=['1510'])
    assert not any('tiara_umamusume' in x for x in errs)

def test_ramen_acquisition_gauge_exact_seven_mechanic_entries():
    g=TranslationQualityGuard(ROOT/'glossary')
    pairs=[('076','习得槽',GAUGE),('077','根据所选地区，<color=#FF911C>习得槽获取量</color>将获得加成','Theo khu vực đã chọn, <color=#FF911C>mức tăng Thanh bí quyết</color> sẽ được cộng Bonus'),('078','习得槽获取量','Mức tăng Thanh bí quyết'),('097','这是根据当前所选地区而获得的习得槽获取量加成','Đây là Bonus mức tăng Thanh bí quyết theo khu vực đang chọn'),('098','当前习得槽获取量加成','Bonus mức tăng Thanh bí quyết hiện tại'),('114','{0}的习得槽<color=#FF6D26>获得了{1}</color>','Thanh bí quyết của {0}<color=#FF6D26> đã nhận {1}</color>')]
    for key,s,t in pairs:
        p='SingleModeScenarioRamen619'+key;ctx=dict(source_path='localize_dict.json',json_path=[p],key=p)
        assert not g.validate(s,t,**ctx),(key,g.validate(s,t,**ctx))
        assert g.validate(s,t.replace(GAUGE,'Thanh khác'),**ctx)
    s='为制作拉面，首先来学习拉面诀窍吧！\\n诀窍共有<color=#ff911c>3种</color>，<color=#ff911c>合计最多持有10个</color>。\\n拉面诀窍可通过<color=#ff911c>积攒对应槽</color>来获得。\\n习得槽<color=#ff911c>每回合固定增加</color>，<color=#ff911c>槽满后</color>\\n即可<color=#ff911c>获得1个对应诀窍</color>。'
    t='Để nấu ramen, trước hết hãy học bí quyết ramen!\\nCó <color=#ff911c>3 loại</color> bí quyết, <color=#ff911c>tổng cộng giữ tối đa 10 cái</color>.\\nCó thể học bí quyết ramen bằng cách <color=#ff911c>tích lũy thanh tương ứng</color>.\\nThanh bí quyết <color=#ff911c>tăng cố định mỗi lượt</color>, <color=#ff911c>khi thanh đầy</color>\\nthì <color=#ff911c>nhận 1 bí quyết tương ứng</color>.'
    ctx=dict(source_path='text_data_dict.json',json_path=['63','365'])
    assert not g.validate(s,t,**ctx),g.validate(s,t,**ctx)
    assert g.validate(s,t.replace(GAUGE,'Thanh khác'),**ctx)

def test_prior_approved_spring_bud_condition_and_all_three_findings_resolved():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='text_data_dict.json',json_path=['142','24'])
    assert not g.validate('待春之蕾',BUD,**ctx)
    assert g.validate('待春之蕾','Nụ hoa chờ xuân',**ctx)
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());active={r['finding_id'] for r in active_findings(ledger)}
    assert not active.intersection({'cf-4913f1001e36d78b','cf-b42d17e3249f4950','cf-bbd5eb705be28b90'})
