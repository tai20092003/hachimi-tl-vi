from __future__ import annotations

# Metadata only: official Cygames/Lantis track titles, no lyrics or audio.
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SONGS = {
    "cf-7f776fa29323cbf4": ("1182", "#快夸我可爱吧？", "#カワイイって言って？", "#Kawaii tte Itte?", "kawaii-tte-itte"),
    "cf-b104644c29c072af": ("1183", "我当主角不行吗？", "私が主役じゃダメですか？", "Watashi ga Shuyaku ja Dame Desu ka?", "watashi-ga-shuyaku-ja-dame-desu-ka"),
    "cf-e459146adbd2fae0": ("1185", "海蓝色・魔法♡", "マリンブルー・マジック♡", "Marine Blue Magic♡", "marine-blue-magic"),
    "cf-daf04fbb58b7375b": ("1186", "没有魔法可没法开始吧？", "魔法がなくちゃはじまらないでしょ？", "Mahou ga Nakucha Hajimaranai Desho?", "mahou-ga-nakucha-hajimaranai-desho"),
    "cf-a337291b2d0a6869": ("1202", "仰望即尊Mission!", "仰げば尊Mission!", "Aogeba Touto Mission!", "aogeba-touto-mission"),
}

def load(path):
    return json.loads(path.read_bytes())

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

def upsert(rows, row, key):
    old=next((r for r in rows if r.get(key)==row[key]),None)
    if old is None: rows.append(row)
    else: old.update(row)

def harden(root: Path=ROOT) -> bool:
    paths={name: root/"glossary"/(name+".json") for name in ("canonical_findings","ui_community_terms","terminology_reviews","term_registry")}
    data={name: load(p) for name,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    ledger=data["canonical_findings"]["findings"]
    term=data["ui_community_terms"]["terms"]
    decisions=data["terminology_reviews"]["decisions"]
    for fid,(key,zh,ja,target,slug) in SONGS.items():
        rows=[r for r in ledger if r.get("finding_id")==fid and r.get("source_zh_cn")==zh]
        if len(rows)!=1: raise ValueError(f"missing exact title finding {fid}")
        row=rows[0]; evidence=row.get("evidence") or []
        if not evidence or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path")==["16",key] and e.get("source_text")==zh for e in evidence):
            raise ValueError(f"unverified song scope {fid}")
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["16",key]],match_mode="exact",invalidation_scope="item")
        row["json_path_prefixes"]=[["16",key]]; row["match_mode"]="exact"
        row["suggested_targets_vi"]=list(dict.fromkeys([*(row.get("suggested_targets_vi") or []),target]))
        official="https://umamusume.jp/goods/detail/?id=2x16ohihb" if key=="1202" else "https://umamusume.jp/news/detail?id=2847"
        basis=f"Official named track metadata {ja} at {official}; preserve stable Latin title identity rather than semantic Chinese calque. Source queue e7776e4 category 16/{key} only."
        upsert(term,dict(id="song."+slug.replace("-","_"),category="song",source_aliases=[zh],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id="audit.finding.song-"+slug,source_zh_cn=zh,action="lock",target_vi=target,kind="proper_name",category="song",note=basis,**scope),"decision_id")
    # Encounter with U already has a second, independently verified cat172 rule.
    # The exact same source identity occurs 3 times in factor names (147),
    # twice in skill names (47), and 3 times in inheritance descriptions (172).
    encounter_zh="U缘奇遇"; encounter="Encounter with U"
    rows=[r for r in ledger if r.get("finding_id")=="cf-d24e495cca4e7448" and r.get("source_zh_cn")==encounter_zh]
    if len(rows)!=1: raise ValueError("missing Encounter with U finding")
    row=rows[0]
    if not row.get("evidence") or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path",[])[:1]==["147"] and e.get("source_text")==encounter_zh for e in row["evidence"]):
        raise ValueError("unverified Encounter with U factor scope")
    row["json_path_prefixes"]=[["147"]]; row["match_mode"]="exact"
    row["suggested_targets_vi"]=list(dict.fromkeys([*(row.get("suggested_targets_vi") or []),encounter]))
    upsert(term,dict(id="skill.encounter_with_u.title47_147",category="skill_name",source_aliases=[encounter_zh],preferred=encounter,compact=[],accepted=[encounter],forbidden=[],require_accepted=True,invalidation_scope="item",source_paths=["text_data_dict.json"],json_path_prefixes=[["47"],["147"]],match_mode="exact",basis="Same pinned Skill 111051 identity as existing inheritance172 rule. Verified e7776e4 factor 11050201-3 and skill 111051, 911051. JP and already locked target Encounter with U; no unrelated prose."),
           "id")
    # Exactly one pinned song description (128/1182) uses this hashtag as prose,
    # not as the skill 胸の高鳴り. Mask only that occurrence, keeping other skill
    # occurrences in the same text subject to the original lock.
    for rows,key,value in ((data["term_registry"]["terms"],"id","reviewed.skill_name.3346bd209f49"),
                           (decisions,"decision_id","parallel.ctx-67f8551f77807292-v1.term-0038.15")):
        row=next((r for r in rows if r.get(key)==value),None)
        if row is None: raise ValueError("missing heart-flutter skill lock")
        row["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(row.get("exclude_alias_occurrences_within") or []),"#心动不已？"]))
    # All 58 occurrences of 赛马娘名鉴 in pinned e7776e4 denote Archive:
    # 53 character-system level-up voices, three localize UI labels, two unlock
    # descriptions. Mask only the compound: a separate 赛马娘 in the same row
    # still requires the generic Mã Nương term.
    for rows,term_id in ((data["term_registry"]["terms"],"world.umamusume"),(term,"common.world.umamusume")):
        row=next((r for r in rows if r.get("id")==term_id),None)
        if row is None: raise ValueError("missing generic world term")
        row["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(row.get("exclude_alias_occurrences_within") or []),"赛马娘名鉴"]))
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for name,p in paths.items():write(p,data[name])
    return True

if __name__=="__main__":print("verified_title_metadata_changed="+str(harden()).lower())
