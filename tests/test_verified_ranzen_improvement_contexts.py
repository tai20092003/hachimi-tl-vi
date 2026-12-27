from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_ranzen_improvement_contexts import RANZEN,IMPROVE
from scripts.canonical_findings import active_findings
ROOT=Path(__file__).resolve().parents[1]


def test_ranzen_and_improvement_all_15_exact_title_factor_records():
    g=TranslationQualityGuard(ROOT/'glossary');n=0
    for scope,alias,target in ((RANZEN,'灿然阔步','Sải Bước Huy Hoàng'),(IMPROVE,'精益求精','Vươn tới tầm cao mới')):
        for path in scope['json_path_prefixes']:
            s=alias if path[0]!='172' else ('速度上限和力量上限提升 ,\\n能获得「{}」技能折扣的因子' if scope is RANZEN else '能获得「{}」技能折扣的因子').format(alias)
            t=target if path[0]!='172' else ('Tăng giới hạn Speed và Power,\\nSpark giúp giảm giá Skill 「{}」' if scope is RANZEN else 'Spark giúp giảm giá Skill 「{}」').format(target)
            ctx=dict(source_path='text_data_dict.json',json_path=path)
            assert not g.validate(s,t,**ctx),(path,g.validate(s,t,**ctx))
            assert g.validate(s,t.replace(target,'Tên khác'),**ctx);n+=1
    assert n==15
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());assert 'cf-84bac56a7f559d24' not in {r['finding_id'] for r in active_findings(ledger)}


def test_actual_literal_belief_polite_giving_improvement_and_ordinary_strength():
    g=TranslationQualityGuard(ROOT/'glossary')
    pairs=(
      ('character_system_text_dict.json',['1085','91018'],'从青竹身上，我感受到了一种\n贯彻自我正义的信念。\n这值得尊敬。','Từ Bamboo, tôi cảm nhận được niềm tin\nkiên trì với lẽ công bằng của bản thân.\nĐiều đó đáng được kính trọng.'),
      ('character_system_text_dict.json',['1086','10013'],'そうだ、貴方…アクセサリーを\r\n試してみたら。今日は家に、\r\nたくさん届くの…差し上げるわ。','À đúng rồi, anh… thử đeo phụ kiện xem.\r\nHôm nay ở nhà sẽ có\r\nrất nhiều đồ được gửi đến… tôi tặng anh nhé.'),
      ('character_system_text_dict.json',['1023','40001'],'不断验证并精益求精……\r\n这就是──「我的方程式」！','Không ngừng kiểm chứng và cải tiến đến mức tinh tế hơn…\r\nĐây chính là──「Phương trình của tôi」!'),
      ('localize_dict.json',['Race0460'],'真是一场精彩的比赛呢！　粉丝和队友的应援\n也提供了力量，跑的很棒呢。','Một Cuộc đua thật tuyệt vời!　Sự cổ vũ của fan và đồng đội\ncũng tiếp thêm sức mạnh, chạy hay lắm.'),
      ('text_data_dict.json',['163','1088'],'我是里见皇冠哦。我一定要为里见家夺得荣冠。\\n为此我会做好一切准备，\\n化逆境为力量！敬请期待！','Tôi là Satono Crown đây. Tôi nhất định sẽ mang vinh quang về cho nhà Satono.\\nVì thế, tôi sẽ chuẩn bị chu đáo mọi thứ,\\nbiến nghịch cảnh thành sức mạnh! Hãy chờ xem nhé!'),
    )
    for source_path,path,s,t in pairs:
        ctx=dict(source_path=source_path,json_path=path)
        assert not g.validate(s,t,**ctx),(path,g.validate(s,t,**ctx))


def test_real_mechanical_and_person_identity_unchanged():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='localize_dict.json',json_path=['Test'])
    for s,bad,good in (('力量','Sức mạnh','Power'),('差し','Tặng','Late Surger'),('信念','Niềm tin','Believe')):
        assert g.validate(s,bad,**ctx);assert not g.validate(s,good,**ctx)
    assert g.validate('化逆境为力量 力量','Biến nghịch cảnh thành sức mạnh',**ctx)
    assert not g.validate('化逆境为力量 力量','Biến nghịch cảnh thành nội lực, Power',**ctx)
