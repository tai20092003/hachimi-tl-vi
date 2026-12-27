"""Establish exact Mecha Umamusume named scenario/robot scopes from primary evidence."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MECHA = "Mecha Umamusume"
MECHA_TEXT_KEYS = (
    [["119","9"],["120","9"]]
    + [["131",str(i)] for i in range(331,337)]
    + [[c,k] for c in ("14","15") for k in ("200801","200803")]
    + [["147",str(i)] for i in (
        3102101,3102102,3102103,3102201,3102202,3102203,3102301,3102302,3102303,
        3102401,3102402,3102403,3102501,3102502,3102503)]
    + [["181","400009100"],["187","738"],["237","9"],["252","1094"],
       ["389","9001"],["453","2008"],["63","258"],["63","260"],["63","262"],
       ["65","320008"],["65","509101"],["66","509101"]]
    + [["67",str(i)] for i in list(range(1002179,1002190))+list(range(2200216,2200237,2))]
    + [["70","30163"]]
)
MECHA_LOCALIZE_KEYS = [["SingleModeScenarioMecha194045"],["SingleModeScenarioMecha194057"]]
MECHA_BASIS = (
    "Cygames official scenario https://umamusume.jp/contents/game/scenario/mechaumamusume/ "
    "names the specific robot メカウマ娘, constructed by Sugar Lights, and shows "
    "MECHAUMAMUSUME branding; confirms UGE, Mecha EN/Gear, Research Level and Overdrive. "
    "Official scenario index https://umamusume.jp/contents/game/scenario/ and publisher "
    "https://umamusume.jp/news/detail?id=2160 identify 走れ！メカウマ娘 -夢繋ぐ発明-. "
    "Pinned e7776e4 exactly 65 occurrences of 机械赛马娘; 64 identify this named "
    "scenario/robot, exact keys verified. Award category65/320008 = 成績優秀メカウマ娘賞 "
    "and 509101 = 走れ！メカウマ娘 exact numeric title identities "
    "https://wiki.biligame.com/umamusume/中日文对比表; generic Mã Nương and "
    "distinct title 130/335 are not this scope. No broad alias replacement."
)
MASTER_BASIS = (
    "Pinned 130/335 source 机械赛马娘明星 paired 131/335 requirement total research "
    "Lv >=2500, exact JP title メカウマスター (Mecha Uma + Master wordplay), "
    "https://umamusume.wikiru.jp/?%E4%BA%8C%E3%81%A4%E5%90%8D%E4%B8%80%E8%A6%A7= "
    "and https://askz.sakura.ne.jp/column/game/uma_musume/directory/ corroborate "
    "exact title/condition. Not a star. Independent Vietnamese editorial review "
    "accepts Bậc Thầy Mecha Uma, distinct from named scenario/robot."
)


def harden(root: Path = ROOT) -> bool:
    names = ("ui_community_terms", "terminology_reviews")
    paths = {n: root/"glossary"/f"{n}.json" for n in names}
    data = {n: json.loads(p.read_bytes()) for n,p in paths.items()}
    before = json.dumps(data,ensure_ascii=False,sort_keys=True)
    terms=data["ui_community_terms"]["terms"]
    decisions=data["terminology_reviews"]["decisions"]
    def upsert(records,row,key):
        old=next((r for r in records if r.get(key)==row[key]),None)
        if old is None:records.append(row)
        else:old.update(row)
    assert len(MECHA_TEXT_KEYS)==62 and len(MECHA_LOCALIZE_KEYS)==2
    for ident,alias,target,jp,category,source_paths,keys,mode,basis in (
        ("scenario.mecha.named_identity", "机械赛马娘", MECHA, "メカウマ娘",
         "scenario", ["text_data_dict.json","localize_dict.json"], MECHA_TEXT_KEYS+MECHA_LOCALIZE_KEYS,
         "contains", MECHA_BASIS),
        ("achievement.mecha_uma_master", "机械赛马娘明星", "Bậc Thầy Mecha Uma",
         "メカウマスター", "achievement_title", ["text_data_dict.json"],
         [["130","335"]], "exact", MASTER_BASIS),
    ):
        scope=dict(source_paths=source_paths,json_path_prefixes=keys,match_mode=mode,invalidation_scope="item")
        upsert(terms,dict(id=ident,category=category,source_aliases=[alias],preferred=target,
                          compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.{ident}",source_zh_cn=alias,ja=[jp],
                              action="lock",target_vi=target,kind=category,category=category,note=basis,**scope),"decision_id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_mecha_scenario_identity_changed="+str(harden()).lower())
