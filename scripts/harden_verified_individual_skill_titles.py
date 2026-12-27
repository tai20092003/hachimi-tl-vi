from __future__ import annotations

import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# IDs cross-checked against the pinned source queue e7776e4, official JP Skill
# metadata (Cygames notice https://umamusume.jp/news/detail?id=3413), and
# retained curation/JP identity evidence. Translate individual title imagery
# using the Vietnamese skill-name style, never substitute English effect text.
# Each rule covers only the listed exact Skill and factor record keys.
SKILLS=[
    (("cf-f2c7abe6e1249223",),"威震八方！特雷森应援团！！","轟！トレセン応援団！！","Vang Dội! Đội Cổ Vũ Tracen!!","110611","106102",("110611","910611"),True,"Official cheer-squad title; preserve Tracen identity and emphatic punctuation."),
    (("cf-eb56a4f009587010",),"百炼成钢","百錬成鋼","Bách Luyện Thành Cương","100631","106301",("100631","900631"),True,"The original is the same concise literary motif of steel forged by repeated refinement."),
    (("cf-d7964fa5a221c691",),"千岁，以此流转","千歳、廻りて","Ngàn Năm, Luân Chuyển","110631","106302",("110631","910631"),False,"JP poetic image of a thousand years turning/passing; the factor-name alias differs, so only verified title and inheritance keys."),
    (("cf-9cb56398dc0b0a22",),"健健康康","いつまでも健やかに","Mãi Khỏe Mạnh","210322","21032",("210322",),True,"Retained curation work/curation/results/term-0015/cur-20260826T092452Z-b8c41e7a.json verified the title and proposed Mãi khỏe mạnh; title capitalization per current policy."),
    (("cf-9d5cbb793365ceca",),"原原本本","あるがままに","Cứ Như Vốn Có","210362","21036",("210362",),True,"Retained curation work/curation/results/term-0023/b1c0f51e-16df-4b8e-a173-600501039761.json verified JP identity; preserve the sense of accepting things as they are rather than Chinese literal Nguyên bản."),
    (("cf-6ab40884a6af8961","cf-ccbcbab825b8d493"),"苍炎","蒼炎","Lam Diễm","110851","108502",("110851","910851"),True,"JP original denotes azure flames; compact evocative skill styling. Not the separate category 4/5 card title."),
    (("cf-b59eaced2bdd8b98",),"灰色的临界点","灰色の臨界点","Điểm Tới Hạn Xám","110161","101602",("110161","910161"),True,"Original gray critical-point imagery; verify JP via official Cygames and skill ID 110161, not English semantic rewrite."),
    (("cf-6ae55b3b8f53fa87",),"穿过岁月的潺潺溪流","時かけるせせらぎ","Dòng Suối Xuyên Thời Gian","111101","111002",("111101","911101"),True,"Exact JP Skill 111101 title from game-data identity https://umamusu.wiki/Game:Skills/111101; preserve flowing-stream/time motif."),
    (("cf-904a263688275413",),"暴走","キレる脚","Bước Chân Bứt Phá","202452","20245",("202452",),True,"Verified Skill 202452 by exact factor/title IDs and https://umamusu.wiki/Game:Skills/202452; JP denotes a sharp burst of running, not generic runaway behavior or distinct 暴走模式！."),
    (("cf-62b546f275e9315f",),"灼然灵验无敌棒神谕","霊験灼然チョベリグ神託","Thần Dụ Linh Ứng, Đỉnh Của Đỉnh!","120041","100403",("120041","920041"),True,"Official character https://umamusume.jp/character/maruzensky confirms her retro gyaru チョベリグ catchphrase; preserve divine oracle plus playful slang, not literal unmatched Chinese word."),
    (("cf-d7670a8a6fa7388a",),"超越彼方…","彼方、その先へ…","Về Phía Xa, Xa Hơn Nữa…","100591","105901",("100591","900591"),True,"Official Cygames skill listing and https://umamusume.jp/character/mejirodober support quiet determined aspiration and ellipsis rather than a literal Chinese destination."),
    (("cf-ecd6f49ab12cb9da",),"奔向那名为悸动的彼方","ときめきが呼ぶほうへ","Để Trái Tim Dẫn Lối","110591","105902",("110591","910591"),True,"JP title calls toward what stirs the heart; summer Mejiro Dober, Skill 110591; avoid adding a literal race/run imperative absent from JP."),
    (("cf-c542bfb235f89f98",),"一定就在前方…！","きっとその先へ…！","Nhất Định Vươn Xa Hơn…!","100601","106001",("100601","900601"),True,"Original determination to go farther; https://umamusume.jp/character/nicenature documents her modest self-image and aspiration; preserve emphatic ellipsis."),
    (("cf-e5471e2827487798",),"咚、啪、呣","どんっ、パッ、むんっ","Nào, Nào, Mun!","100621","106201",("100621","900621"),True,"Cygames https://umamusume.jp/news/detail?id=1871 documents signature えい、えい、むん！ pose; preserve Mun catchphrase and enthusiastic rhythmic pep instead of inventing literal Chinese sound effects."),
    (("cf-8758bee3b2929016",),"钻石桥","ポンテ・デ・ディアマン","Ponte de Diamant","120671","106703",("120671","920671"),True,"Stylistic foreign proper title. Official JP listing confirms title; GameTora https://gametora.com/umamusume/characters/106703-satono-diamond and game-data wiki independently render Ponte de Diamant. Stable Latin interpretation, not claimed official Global English. Avoid unsupported literal bridge calque (French ponte and pont differ)."),
    (("cf-9916e8acb15a0bbb",),"憧憬着跨越樱花！","憧れは桜を越える！","Khát Vọng Vượt Qua Hoa Anh Đào!","100691","106901",("100691","900691"),True,"Official Cygames https://umamusume.jp/news/detail?id=155 confirms skill; https://umamusume.jp/character/sakurachiyonoo shows aspiration to challenge Maruzensky and spring/blossoming sayings. Preserve Sakura flower/name motif without inventing obstacle."),
]

def prefixes(factor,skill_keys,has_factor_title):
    result=[["47",key] for key in skill_keys]
    if has_factor_title:result.extend([["147",factor+f"{i:02d}"] for i in range(1,4)])
    result.extend([["172",factor+f"{i:02d}"] for i in range(1,4)])
    return result

def upsert(rows,record,key):
    old=next((r for r in rows if r.get(key)==record[key]),None)
    if old is None:rows.append(record)
    else:old.update(record)

def harden(root:Path=ROOT):
    paths={n:root/"glossary"/(n+".json") for n in ("canonical_findings","ui_community_terms","terminology_reviews")}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    findings=data["canonical_findings"]["findings"]
    terms=data["ui_community_terms"]["terms"]
    decisions=data["terminology_reviews"]["decisions"]
    for ids,zh,ja,target,skill,factor,keys,has_title,note in SKILLS:
        scope=prefixes(factor,keys,has_title)
        for fid in ids:
            r=next((row for row in findings if row.get("finding_id")==fid and row.get("source_zh_cn")==zh),None)
            if r is None:raise ValueError(f"missing verified skill finding {fid}")
            evidence=r.get("evidence") or []
            if not evidence or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path") in scope and zh in e.get("source_text","") for e in evidence):
                raise ValueError(f"unverified skill scope {fid}")
            r["json_path_prefixes"]=list(dict.fromkeys(tuple(e["json_path"]) for e in evidence))
            r["json_path_prefixes"]=[list(p) for p in r["json_path_prefixes"]]
            r["suggested_targets_vi"]=list(dict.fromkeys([*(r.get("suggested_targets_vi") or []),target]))
        rule_scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=scope,match_mode="contains",invalidation_scope="item")
        basis=f"JP {ja}, Skill {skill}. {note} Scope is pinned skill/factor/description keys, not generic prose."
        upsert(terms,dict(id="skill.verified_title."+skill,category="skill_name",source_aliases=[zh],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**rule_scope),"id")
        upsert(decisions,dict(decision_id="audit.finding.verified-skill-"+skill,source_zh_cn=zh,action="lock",target_vi=target,kind="skill_name",category="skill_name",note=basis,**rule_scope),"decision_id")
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_individual_skill_titles_changed="+str(harden()).lower())
