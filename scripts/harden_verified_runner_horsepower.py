from __future__ import annotations

"""Exact Top Runner/Restless and native horsepower display titles."""

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TOP_SOURCE="领跑者"
TOP_TARGET="Người dẫn đầu"
RESTLESS_TARGET="Mã Nương bất kham"
SIS_TARGET="Chị Gái Bất Kham"
MILLION_TARGET="1.000.000 mã lực"
HUNDRED_THOUSAND_TARGET="100.000 mã lực"
HUNDRED_KEYS=[["47","201412"]]+[[c,f"201410{i}"] for c in ("147","172") for i in range(1,4)]


def _upsert(rows,row,key):
    existing=next((r for r in rows if r.get(key)==row[key]),None)
    if existing is None:
        rows.append(row)
    else:
        existing.update(row)


def harden(root:Path=ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    d={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(d,ensure_ascii=False,sort_keys=True)
    terms=d["term_registry"]["terms"];community=d["ui_community_terms"]["terms"];decisions=d["terminology_reviews"]["decisions"]
    def term(ident): return next(r for r in terms if r.get("id")==ident)
    def decision(row): return next(r for r in decisions if r.get("decision_id")==row["review"]["decision_id"])
    def scope(keys,exact=True): return dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,match_mode="exact" if exact else "contains",invalidation_scope="item")
    def lock(ident,source,jp,target,keys,basis,exact=True):
        s=scope(keys,exact)
        _upsert(community,dict(id=ident,category="skill_name",source_aliases=[source],preferred=target,
                 compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**s),"id")
        _upsert(decisions,dict(decision_id="audit.finding."+ident,source_zh_cn=source,ja=[jp],action="lock",
                 target_vi=target,kind="skill_name",category="skill_name",note=basis,**s),"decision_id")

    # 领跑者 occurs alone only at exact pinned Skill 201271; 16 other
    # occurrences are longer separate titles/commentary. The generic community
    # source-exact exclusion does NOT disable registry style.nige (领跑).
    # At the actual Skill key only, a specific community title sharing the
    # alias 领跑 overrides that older generic registry. Outside the exact key
    # the registry still demands Front Runner, even for the same source.
    generic=next(r for r in community if r.get("id")=="common.style.front_runner")
    generic["exclude_source_exact"]=list(dict.fromkeys([*(generic.get("exclude_source_exact") or []),TOP_SOURCE]))
    top=term("reviewed.skill_name.bf23b0f11fe8")
    assert top["target_vi"]==decision(top)["target_vi"]==TOP_TARGET
    for r in (top,decision(top)):r.update(scope([["47","201271"]]))
    _upsert(community,dict(id="skill.top_runner.201271",category="skill_name",source_aliases=[TOP_SOURCE,"领跑"],
               preferred=TOP_TARGET,compact=[],accepted=[TOP_TARGET],forbidden=[],require_accepted=True,
               basis="Cygames lists トップランナー, exact Skill ID 201271 https://umamusu.wiki/Game:Skills/201271; "
                     "not the generic 逃げ style. Unique pinned title key; preserve all actual generic matches elsewhere.",
               **scope([["47","201271"]],exact=False)),"id")

    restless=term("reviewed.skill_name.e03cd93256b6")
    for r in (restless,decision(restless)):
        if r["target_vi"] not in ("Uma Musume bất kham",RESTLESS_TARGET):raise ValueError("unexpected prior Restless target")
        r.update(target_vi=RESTLESS_TARGET,**scope([["47","201281"]]))
        note=(
            " Exact JP じゃじゃウマ娘 https://umamusu.wiki/Game:Skills/201281, official Cygames 3413. "
            "Prior Uma Musume term was explicit then-current world policy; align this one title to current Mã Nương. "
            "Do not force this exact title inside distinct evolution titles."
        )
        if note.strip() not in r.get("note",""):r["note"]=r.get("note","")+note
    if not any(r.get("source_zh_cn")=="悍马娘姐姐" and r.get("action")=="defer" for r in decisions):
        raise ValueError("unexpected missing existing Ines defer")
    lock("skill.stubborn_sis.103101111","悍马娘姐姐","じゃじゃウマお姉ちゃん",SIS_TARGET,[["47","103101111"]],
         "Exact evolution Skill 103101111 https://umamusu.wiki/Game:Skills/103101111, distinct from 201281. "
         "Ines Fujin's sister role and stubborn/unruly wordplay both retained in compact Vietnamese.")

    if not any(r.get("source_zh_cn")=="百万马力" and r.get("action")=="defer" for r in decisions):
        raise ValueError("unexpected missing horsepower defer")
    lock("skill.million_horsepower.201411","百万马力","百万バリキ",MILLION_TARGET,[["47","201411"]],
         "Cygames explicitly lists 百万バリキ and 十万バリキ https://umamusume.jp/news/detail?id=3413; "
         "exact Skill 201411 https://umamusu.wiki/Game:Skills/201411. Preserve million Japanese horsepower motif, "
         "consistent with previously approved 100.000 and 10.000.000 mã lực. Category65 identical text is not included.")
    hundred=term("reviewed.skill_name.d745d7f4db95")
    assert hundred["target_vi"]==decision(hundred)["target_vi"]==HUNDRED_THOUSAND_TARGET
    for r in (hundred,decision(hundred)):
        r.update(scope(HUNDRED_KEYS,exact=False))
        note=" Exact white Skill 201412 https://umamusu.wiki/Game:Skills/201412 plus six pinned matching factor/Spark keys, preserve approved native 100.000 mã lực title."
        if note.strip() not in r.get("note",""):r["note"]=r.get("note","")+note

    if before==json.dumps(d,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(d[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_runner_horsepower_changed="+str(harden()).lower())
