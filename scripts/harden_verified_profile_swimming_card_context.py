from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

# Every phrase was located exactly in source queue e7776e4:
# profile 144/1086 and 144/1100 (one occurrence each);
# training label 138/30 (one occurrence, swimming is not a race distance);
# visual card name 14/105501, 5/105501 (two occurrences).
RULES={
    "term_registry.json":{
        "reviewed.skill_name.129dce8a1fe3":["至高无上的爱"],
        "stat.guts":["充满毅力"],
        "distance.long":["长距离游泳"],
        "reviewed.skill_name.3346bd209f49":["☆闪亮★心动☆雀跃∞美妙∞"],
    },
    "ui_community_terms.json":{
        "skill.supreme_be":["至高无上的爱"],
        "common.stat.guts":["充满毅力"],
        "common.distance.long":["长距离游泳"],
    },
}
def harden(root:Path=ROOT):
    changed=False
    for file,rules in RULES.items():
        p=root/"glossary"/file;d=json.loads(p.read_bytes())
        before=json.dumps(d,sort_keys=True,ensure_ascii=False)
        for term_id,phrases in rules.items():
            term=next((r for r in d["terms"] if r.get("id")==term_id),None)
            if term is None:raise ValueError(f"missing canonical term {term_id}")
            term["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(term.get("exclude_alias_occurrences_within") or []),*phrases]))
            # Migrate the existing coarse phrase exemption for perseverance to
            # occurrence masking rather than ignoring a second stat in a row.
            if term_id=="common.stat.guts":
                term["exclude_source_contains"]=[s for s in term.get("exclude_source_contains",[]) if s!="充满毅力"]
        if before!=json.dumps(d,sort_keys=True,ensure_ascii=False):
            p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n");changed=True
    # Mirror reviewed-rule metadata to keep the existing terminology compiler
    # strict and idempotent; never rely on conflicting generator inputs.
    registry=json.loads((root/"glossary"/"term_registry.json").read_bytes())["terms"]
    review_path=root/"glossary"/"terminology_reviews.json"
    review=json.loads(review_path.read_bytes())
    before=json.dumps(review,sort_keys=True,ensure_ascii=False)
    for term_id in ("reviewed.skill_name.129dce8a1fe3","reviewed.skill_name.3346bd209f49"):
        term=next(r for r in registry if r.get("id")==term_id)
        decision=next(r for r in review["decisions"] if r.get("decision_id")==term["review"]["decision_id"])
        decision["exclude_alias_occurrences_within"]=list(term["exclude_alias_occurrences_within"])
    if before!=json.dumps(review,sort_keys=True,ensure_ascii=False):
        review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n");changed=True
    # Do not modify the historical generated regression memory. A subsequent
    # accepted review of 138/30 can supersede the mistaken old approved target
    # via the existing regression-memory builder.
    return changed

if __name__=="__main__":print("verified_profile_swimming_card_changed="+str(harden()).lower())
