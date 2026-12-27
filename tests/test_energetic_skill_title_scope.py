from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_energetic_skill_title_scope import EAGER_SCOPE
ROOT=Path(__file__).resolve().parents[1]

def test_actual_enthusiasm_and_fatigue_voices_are_not_named_skills():
    g=TranslationQualityGuard(ROOT/"glossary")
    s="精神满满！精力充沛～！！\r\n训练员，不管什么训练都放马过来吧！\r\n我会以雪国的毅力，好好完成的～！"
    t="Tinh thần hăng hái! Sức lực tràn đầy～!!\r\nTrainer, bài tập nào cứ đưa hết đây đi ạ!\r\nBằng sự kiên cường của người xứ tuyết, em sẽ làm tốt hết～!"
    assert not g.validate(s,t,source_path="character_system_text_dict.json",json_path=["1029","20002"])
    s="嗒～就像化掉的雪一样提不起劲啊。\r\n哈啊……";t="Chà～ chẳng có chút sức sống nào, như tuyết đã tan ấy.\r\nHaa…"
    assert not g.validate(s,t,source_path="character_system_text_dict.json",json_path=["1029","20010"])

def test_named_energetic_and_eager_skills_stay_enforced():
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["47","203731"])
    assert not g.validate("精力充沛","Đầy sức sống",**ctx)
    assert g.validate("精力充沛","Sức lực tràn đầy",**ctx)
    for p in EAGER_SCOPE["json_path_prefixes"]:
        ctx=dict(source_path="text_data_dict.json",json_path=p)
        source="起劲" if p[0]!="172" else "能获得「起劲」技能折扣的因子"
        good="Hăng hái" if p[0]!="172" else "Spark giúp giảm giá Skill 「Hăng hái」"
        bad="Thiếu sức sống" if p[0]!="172" else "Spark giúp giảm giá Skill 「Thiếu sức sống」"
        assert not g.validate(source,good,**ctx)
        assert g.validate(source,bad,**ctx)
