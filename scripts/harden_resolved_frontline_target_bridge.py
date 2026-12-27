from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE="前行"
TARGET="Nhắm Tuyến Đầu"
TITLE_KEYS=[["47","201682"]]+[["147","201680"+str(i)] for i in range(1,4)]
SPARK_KEYS=[["172","201680"+str(i)] for i in range(1,4)]
TERM_ID="reviewed.skill_name.321d0fec9832"
DECISION_ID="audit.finding.skill-frontline-target"
RISK_ID="bridge.skill.frontline_target"

def harden(root:Path=ROOT):
    names=("term_registry","terminology_reviews","ui_community_terms","source_bridge_terms","canonical_findings")
    paths={n:root/"glossary"/(n+".json") for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    # Existing canonical lock and review already verify JP 前列狙い / 201682.
    # Pinned e7776e4: exactly four complete title rows and three quoted Spark
    # descriptions, no other bare 前行. Distinct 稳步前行 must stay separate.
    term=next(r for r in data["term_registry"]["terms"] if r.get("id")==TERM_ID)
    decision=next(r for r in data["terminology_reviews"]["decisions"] if r.get("decision_id")==DECISION_ID)
    if term.get("target_vi")!=TARGET or decision.get("target_vi")!=TARGET or decision.get("action")!="lock":raise ValueError("missing verified canonical target")
    title_scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=TITLE_KEYS,match_mode="exact",invalidation_scope="item")
    for r in (term,decision):r.update(title_scope)
    terms=data["ui_community_terms"]["terms"]
    community=next(r for r in terms if r.get("id")=="skill.frontline_target")
    community.update(title_scope)
    spark=dict(community)
    spark.update(id="skill.frontline_target.inheritance172",json_path_prefixes=SPARK_KEYS,match_mode="contains",
                 basis="Same verified Skill 201682 / JP 前列狙い as named title, exact recovered factor description keys only.")
    old=next((r for r in terms if r.get("id")==spark["id"]),None)
    if old is None:terms.append(spark)
    else:old.update(spark)
    bridge=data["source_bridge_terms"]
    risks=bridge["untrusted_sources"];resolved=bridge.setdefault("resolved_sources",[])
    old=next((r for r in risks if r.get("id")==RISK_ID),None)
    if old is not None:
        if old.get("zh_cn_exact")!=[SOURCE] or old.get("mode")!="defer_until_canonical":raise ValueError("unexpected risk identity")
        record=dict(old)
        record.update(resolution="canonical_verified",canonical_term_id=TERM_ID,canonical_target=TARGET,source_path="text_data_dict.json",json_path_prefixes=TITLE_KEYS+SPARK_KEYS,
                      resolution_note="Lossy bridge risk superseded only after existing verified lock and all seven pinned source occurrences checked; other unresolved risks remain hard-defer.")
        resolved.append(record);risks.remove(old)
    elif not any(r.get("id")==RISK_ID and r.get("canonical_target")==TARGET for r in resolved):
        raise ValueError("missing historical risk evidence")
    for r in data["canonical_findings"]["findings"]:
        if r.get("finding_id") not in {"cf-d1d7567f20e4ab58","cf-e3ab912489ddc5f5"}:continue
        if r.get("source_zh_cn")!=SOURCE or not r.get("evidence") or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path") in TITLE_KEYS and e.get("source_text")==SOURCE for e in r["evidence"]):
            raise ValueError("unverified title finding evidence")
        r["json_path_prefixes"]=[list(k) for k in dict.fromkeys(tuple(e["json_path"]) for e in r["evidence"])]
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("resolved_frontline_target_bridge_changed="+str(harden()).lower())
