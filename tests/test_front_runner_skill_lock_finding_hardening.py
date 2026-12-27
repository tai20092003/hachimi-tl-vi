import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_front_runner_skill_lock_finding import SKILLS, harden


def test_front_runner_family_migration_is_scoped_and_repeatable(tmp_path):
    g = tmp_path / "glossary"
    g.mkdir()
    def put(name, payload):
        (g / name).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    put("ui_community_terms.json", {"terms": [{"id":"common.style.front_runner", "preferred":"Front Runner","forbidden":["Nige"]}]})
    rows = [{"category":"skill_name","locked":True,"zh_cn":[k],"target_vi":"ABC Nige ○"} for k in sorted(SKILLS)]
    controls = [{"category":"proper_name","locked":True,"zh_cn":["领放诀窍○"],"target_vi":"Nige"}, {"category":"skill_name","locked":True,"zh_cn":["别的技能"],"target_vi":"Nige"}, {"category":"skill_name","locked":False,"zh_cn":["领放直线○"],"target_vi":"Nige"}]
    put("term_registry.json",{"terms":rows+controls})
    put("terminology_reviews.json",{"decisions":[{"kind":"skill_name","action":"lock","source_zh_cn":"领放直线○","target_vi":"ABC Nige ○"}]})
    assert harden(tmp_path)
    snapshot = {p:p.read_bytes() for p in g.iterdir()}
    assert not harden(tmp_path)
    assert snapshot == {p:p.read_bytes() for p in g.iterdir()}
    terms = json.loads((g/"term_registry.json").read_text(encoding="utf-8"))["terms"]
    assert all(x["target_vi"] == "ABC Front Runner ○" for x in terms[:len(SKILLS)])
    assert terms[len(SKILLS):] == controls
    decisions = json.loads((g/"terminology_reviews.json").read_text(encoding="utf-8"))["decisions"]
    assert decisions[0]["target_vi"] == "ABC Front Runner ○"


def test_real_front_runner_spark_titles_pass_both_registries_and_keep_grade():
    guard = TranslationQualityGuard(Path(__file__).resolve().parents[1] / "glossary")
    for name, target, key in [("领放直线○","Đường thẳng Front Runner ○","2012401"),("领放诀窍○","Mẹo Front Runner ○","2015201")]:
        def errors(title):
            return guard.validate(f"能获得「{name}」技能折扣的因子",f"Spark giúp giảm chi phí học Skill 「{title}」",source_path="text_data_dict.json",json_path=["172",key])
        assert errors(target) == []
        assert errors(target.replace("Front Runner","Nige"))
        assert errors(target.removesuffix(" ○"))

