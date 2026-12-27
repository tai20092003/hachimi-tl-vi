from __future__ import annotations

"""Distinct Kitasan title and gold Vanguard Spirit vs Pioneer overlap."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KITA_SOURCE = "众星捧月、一马当先！"
KITA_ALIASES = ["众星捧月,一马当先！", "众星捧月 一马当先！"]
KITA_TITLE = "Trở Thành Tớ Của Mọi Người!"
KITA_KEYS = [["47","120681"],["47","920681"]] + [[c,f"1068030{i}"] for c in ("147","172") for i in range(1,4)]
VANGUARD_SOURCE = "先锋的心得"
VANGUARD_TITLE = "Bí quyết tiên phong"
KITA_BASIS = (
    "Publisher Cygames explicitly confirms ミンナノアタシへ！ as both unique and inherited Skill "
    "https://umamusume.jp/news/detail?id=155 and https://umamusume.jp/news/detail?id=3413. "
    "Exact numeric Skill 120681 https://umamusu.wiki/Game:Skills/120681, character Kitasan Black "
    "[結願のしまい華]. The original title voices becoming everyone's Kitasan, not the Chinese-derived "
    "moon/first-place idiom, nor separate Skill 202691 誰より前へ！. Preserve the aspiration and "
    "first-person casual title styling in Vietnamese only for eight pinned family keys."
)


def _upsert(rows,row,key):
    prev=next((r for r in rows if r.get(key)==row[key]),None)
    if prev is None:
        rows.append(row)
    else:
        prev.update(row)


def _mask(row,values):
    row["exclude_alias_occurrences_within"]=list(dict.fromkeys([
        *(row.get("exclude_alias_occurrences_within") or []), *values]))


def harden(root:Path=ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    d={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(d,ensure_ascii=False,sort_keys=True)
    terms=d["term_registry"]["terms"];community=d["ui_community_terms"]["terms"];decisions=d["terminology_reviews"]["decisions"]
    def term(ident):return next(t for t in terms if t.get("id")==ident)
    def decision(row):return next(r for r in decisions if r.get("decision_id")==row["review"]["decision_id"])
    if not any(r.get("source_zh_cn")==KITA_SOURCE and r.get("action")=="defer" for r in decisions):
        raise ValueError("missing historical Kitasan defer")
    old=term("skill.dareyori_mae_e")
    if old.get("target_vi")!="Tiến lên trước tất cả!":
        raise ValueError("unexpected distinct Skill 202691 target")
    _mask(old,[KITA_SOURCE,*KITA_ALIASES])
    if old.get("review",{}).get("decision_id"):
        decision(old)["exclude_alias_occurrences_within"]=list(old["exclude_alias_occurrences_within"])
    scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=KITA_KEYS,
               match_mode="contains",invalidation_scope="item")
    _upsert(community,dict(id="skill.kitasan.minna_no_atashi_e",category="skill_name",
             source_aliases=[KITA_SOURCE,*KITA_ALIASES],preferred=KITA_TITLE,compact=[],accepted=[KITA_TITLE],
             forbidden=[],require_accepted=True,basis=KITA_BASIS,**scope),"id")
    _upsert(decisions,dict(decision_id="audit.finding.kitasan-minna-no-atashi-e",
             source_zh_cn=KITA_SOURCE,zh_cn_aliases=KITA_ALIASES,ja=["ミンナノアタシへ！"],
             action="lock",target_vi=KITA_TITLE,kind="skill_name",category="skill_name",
             note=KITA_BASIS,**scope),"decision_id")
    pioneer=term("reviewed.skill_name.8317e6923da1")
    if pioneer.get("target_vi")!="Người tiên phong":
        raise ValueError("unexpected distinct Pioneer 202952 title")
    _mask(pioneer,[VANGUARD_SOURCE])
    decision(pioneer)["exclude_alias_occurrences_within"]=list(pioneer["exclude_alias_occurrences_within"])
    vanguard=term("reviewed.skill_name.a09217a8ec82")
    assert vanguard["target_vi"]==VANGUARD_TITLE and decision(vanguard)["target_vi"]==VANGUARD_TITLE
    scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","201191"]],
               match_mode="exact",invalidation_scope="item")
    for r in (vanguard,decision(vanguard)):
        r.update(scope)
        note=" Exact JP 先陣の心得 and distinct numeric gold Skill 201191 https://umamusu.wiki/Game:Skills/201191, publisher https://umamusume.jp/news/detail?id=3413. Pinned factor2011901–03 actually names white 保持领先, so this gold-title lock deliberately does not extend to that factor."
        if note.strip() not in r.get("note",""):
            r["note"]=r.get("note","")+note
    if before==json.dumps(d,ensure_ascii=False,sort_keys=True):
        return False
    for n,p in paths.items():
        p.write_text(json.dumps(d[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_kitasan_vanguard_scope_changed="+str(harden()).lower())
