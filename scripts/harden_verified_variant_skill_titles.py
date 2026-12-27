from __future__ import annotations

import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# The same JP Skill may have three different punctuation or wording variants
# across skill-name (47), Spark-name (147), and Spark-description (172).
# Exact recovered keys and all distinct aliases were independently checked in
# e7776e4. No punctuation normalization or global alias relaxation.
# Primary Cygames title list: https://umamusume.jp/news/detail?id=3413 .
# For JP-only identities also use the exact game-data skill ID URL cited below.
# Record: finding, description variant, factor-title variant, skill-title
# variant, JP, VI, skill key, factor stem, skill keys, evidence.
SKILLS=[
    ("cf-b77273c9f8860755","为你奉上 胜利奖券！","为你奉上,胜利奖券！","为你奉上、胜利奖券！","勝利のチケットを、君にッ！","Tấm vé chiến thắng này, tặng bạn!","100351","103501",("100351","900351"),"JP Skill 100351; preserve existing reviewed title for the same skill identity. Name pun is ticket to victory, not a person reference; keep proper character identity elsewhere."),
    ("cf-818fa3802e6677f0","永世光辉 照耀那晦暝吧","永世光辉,照耀那晦暝吧","永世光辉、照耀那晦暝吧","晦冥を照らせ永遠の耀き","Vĩnh Quang Chiếu Rọi U Minh","100671","106701",("100671","900671"),"Official title invokes eternal light illuminating deep darkness; compact literary Vietnamese."),
    ("cf-990dc27d9ce8d96d","驰骋于光 猎取群星","驰骋于光,猎取群星","驰骋于光、猎取群星","駆るは光、狩るは星々","Cưỡi Ánh Sáng, Săn Tinh Tú","110701","107002",("110701","910701"),"Official paired verb wordplay 駆る and 狩る, preserving the paired light/stars image."),
    ("cf-ca445c61582ffaf9","烈火缭乱 无敌之舞","烈火缭乱,无敌之舞","烈火缭乱、无敌之舞","烈火繚乱、無敵之舞","Liệt Hỏa Rực Nở, Vũ Điệu Vô Song","100721","107201",("100721","900721"),"Official fiery blooming dance motif, preserve distinct title from the other sword-themed skill."),
    ("cf-770b0019c80c6241","刚勇果断 烈火之刀","刚勇果断,烈火之刀","刚勇果断、烈火之刀","剛勇果断、烈火之刀","Cương Dũng Quả Đoán, Đao Liệt Hỏa","110721","107202",("110721","910721"),"Official four-character heroic resolve and fire blade; compact Han-Viet title cadence."),
    ("cf-60fe48548cb0a68a","志如鸿鹄 先驱通途","志如鸿鹄,先驱通途","志如鸿鹄、先驱通途","ふくらむ夢、先駆の途","Ước Mơ Lớn Dần, Lối Tiên Phong","101241","112401",("101241","901241"),"Exact JP Skill https://umamusu.wiki/Game:Skills/101241; retain growing dream and pioneering path, not the added Chinese swan metaphor."),
    ("cf-ebf50532a681e450","开拓晓霞，紧握朝阳","开辟晓霞，把握晨曦","开拓晓霞，紧握朝阳","暁霞を拓き、朝を掴む","Mở Lối Ráng Sớm, Nắm Lấy Bình Minh","111241","112402",("111241","911241"),"Official dawn imagery, opening the morning haze and taking hold of the morning; both bridge variants share the exact IDs."),
    ("cf-aa1b1b6f57719799","『旅途愉快 朋友』","『旅途愉快,朋友』","『旅途愉快、朋友』","『それでは、よき旅を』","『Vậy Nhé, Chúc Chuyến Đi Tốt Lành』","101191","111901",("101191","901191"),"Exact JP Skill https://umamusu.wiki/Game:Skills/101191; polite quoted farewell with prelude, not added Chinese friend address."),
    ("cf-f1199d3f0347dc77","熊熊燃烧的绝对意志","熊熊燃烧的绝对意志","熊熊燃烧的绝对意志","燃え盛るは絶対の意志","Quyết Tâm Tuyệt Đối Bùng Cháy","100731","107301",("100731","900731"),"Exact JP Skill https://umamusu.wiki/Game:Skills/100731; absolute determination burning fiercely; quyết tâm is a natural Vietnamese rendering of 意志, distinct from the gameplay Guts stat."),
    ("cf-a1c0e0265d66a50b","悠远极北","悠远极北","悠远极北","悠遠のファーノース","Cực Bắc Xa Xăm","101181","111801",("101181","901181"),"Official Far North loanword plus distant, faraway sense; natural Vietnamese motif."),
    ("cf-79f856e0c88d67ef","激昂锐意","激昂锐意","激昂锐意","鋭気のアレグロ","Allegro Hào Khí","101171","111701",("101171","901171"),"Exact JP Skill https://umamusu.wiki/Game:Skills/101171; keep musical term Allegro as a title motif instead of losing the image through Chinese calque."),
    ("cf-bc12c77e997a0fbd","燃起来燃起来气氛炒起来！","燃起来燃起来气氛炒起来！","燃起来燃起来气氛炒起来！","アゲてアゲてぷちょへんざ！","Quẩy Lên, Quẩy Lên, Giơ Tay Nào!","100651","106501",("100651","900651"),"Official playful repeated hype plus slang pronunciation of put your hands up; preserve the rhythm and crowd call."),
    ("cf-90dad566da9d0894","豪华☆喷泉","豪华☆喷泉","豪华☆喷泉","デラックス☆ファウンテン","Đài Phun Nước☆Xa Hoa","100911","109101",("100911","900911"),"Official deluxe fountain motif, preserve star and natural Vietnamese title ordering."),
]

def prefixes(factor,keys):
    return [["47",k] for k in keys]+[[cat,factor+f"{i:02d}"] for cat in ("147","172") for i in range(1,4)]

def upsert(rows,record,key):
    old=next((r for r in rows if r.get(key)==record[key]),None)
    if old is None:rows.append(record)
    else:old.update(record)

def harden(root:Path=ROOT):
    names=("canonical_findings","term_registry","terminology_reviews","ui_community_terms","characters")
    paths={n:root/"glossary"/(n+".json") for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    findings=data["canonical_findings"]["findings"];terms=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    for fid,desc,fac,title,ja,target,skill,factor,keys,note in SKILLS:
        scope=prefixes(factor,keys);aliases=list(dict.fromkeys([desc,fac,title]))
        r=next((i for i in findings if i.get("finding_id")==fid and i.get("source_zh_cn")==desc),None)
        if r is None:raise ValueError(f"missing verified finding {fid}")
        evidence=r.get("evidence") or []
        if not evidence or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path") in scope and any(a in e.get("source_text","") for a in aliases) for e in evidence):
            raise ValueError(f"unverified variant scope {fid}")
        r["json_path_prefixes"]=[list(k) for k in dict.fromkeys(tuple(e["json_path"]) for e in evidence)]
        r["suggested_targets_vi"]=list(dict.fromkeys([*(r.get("suggested_targets_vi") or []),target]))
        rule_scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=scope,match_mode="contains",invalidation_scope="item")
        basis=f"JP Skill {skill} {ja}. {note} Verified e7776e4 exact punctuation/source variants and item keys only."
        upsert(terms,dict(id="skill.verified_variant."+skill,category="skill_name",source_aliases=aliases,preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**rule_scope),"id")
        upsert(decisions,dict(decision_id="audit.finding.verified-variant-"+skill,source_zh_cn=desc,zh_cn_aliases=aliases[1:],action="lock",target_vi=target,kind="skill_name",category="skill_name",note=basis,**rule_scope),"decision_id")
    # Winning Ticket's Skill title is a pun on a winning ticket, not a character
    # name reference. Mask only three exact title variants, including quoted
    # descriptions, while retaining direct name requirements in other contexts.
    masks=["为你奉上 胜利奖券！","为你奉上,胜利奖券！","为你奉上、胜利奖券！"]
    reg=next(r for r in data["term_registry"]["terms"] if r.get("id")=="character.winning_ticket")
    char=data["characters"]["characters"]["1035"]
    dec=next(r for r in decisions if r.get("decision_id")==reg["review"]["decision_id"])
    for r in (reg,char,dec):r["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(r.get("exclude_alias_occurrences_within") or []),*masks]))
    # Preserve the already reviewed exact canonical variant (same target),
    # restrict its old unscoped lock to its two actual title records, and
    # mirror compiler scope rather than silently changing an existing target.
    old_title=next(r for r in data["term_registry"]["terms"] if r.get("id")=="reviewed.skill_name.93639d3d8b21")
    old_review=next(r for r in decisions if r.get("decision_id")==old_title["review"]["decision_id"])
    if old_title.get("target_vi")!="Tấm vé chiến thắng này, tặng bạn!":raise ValueError("unexpected existing Winning Ticket skill target")
    exact_scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","100351"],["47","900351"]],match_mode="exact",invalidation_scope="item")
    for row in (old_title,old_review):row.update(exact_scope)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_variant_skill_titles_changed="+str(harden()).lower())
