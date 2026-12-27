"""Narrow publisher promotional metadata and missing Red Desire Spark title scope."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CINDERELLA_KEYS=[["64",str(i)] for i in range(10086,10095)]+[["64","10103"]]
CINDERELLA_SOURCE="赛马娘 芦毛灰姑娘"
CINDERELLA_ALT="赛马娘 芦娘灰姑娘"
CINDERELLA_TARGET="Umamusume: Cinderella Gray"
BOSS_SOURCE="BOSS×赛马娘"
BOSS_TARGET="BOSS×Umamusume"
COCOS_SOURCE="COCO'S×赛马娘"
COCOS_TARGET="COCO'S×Umamusume"
PRAYER_SOURCE="无垢之祷·圣洁之光"
PRAYER_TARGET="Lời Nguyện Tinh Khôi・Thánh Quang"


def harden(root:Path=ROOT):
    names=("ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    terms=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    def upsert(records,row,key):
        old=next((r for r in records if r.get(key)==row[key]),None)
        if old is None:records.append(row)
        else:old.update(row)
    for ident,source,alts,target,jp,keys,basis in (
        ("product.cinderella_gray_bluray",CINDERELLA_SOURCE,[CINDERELLA_ALT],CINDERELLA_TARGET,"ウマ娘 シンデレラグレイ",CINDERELLA_KEYS,
         "Cygames official English corporate history https://www.cygames.co.jp/en/corporate/history/ identifies anime Umamusume: Cinderella Gray; publisher official Blu-ray purchase serial/linked purchase metadata https://anime-cinderellagray.com/news/84itmw0ao2uo/. Pinned source ten catalog keys, including exact typo 芦娘灰姑娘 on 10093; preserve volume numbers, use official title."),
        ("product.boss_umamusume_campaign",BOSS_SOURCE,[],BOSS_TARGET,"BOSS×ウマ娘",[["64","10082"]],
         "Official Suntory BOSS collaboration announcement https://www.suntory.co.jp/softdrink/news/pr/article/SBF1578.html and campaign site https://mobile.suntory.co.jp/cpn/softdrink/boss/20250602/ identify the Umamusume game brand and in-game rewards. Exact abbreviated source BOSS×赛马娘, not generic race-girl."),
        ("product.cocos_umamusume_campaign",COCOS_SOURCE,[],COCOS_TARGET,"ココス×ウマ娘",[["64","10099"]],
         "Cygames official news https://umamusume.jp/news/detail?id=2998 announces ココス×ウマ娘 プリティーダービー ココスへようこそ！ウマいものフェス！. Exact pinned COCO'S collaboration redemption reward record, preserve abbreviated game brand."),
    ):
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,match_mode="contains",invalidation_scope="item")
        upsert(terms,dict(id=ident,category="product_title",source_aliases=[source,*alts],
                          preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        row=dict(decision_id=f"audit.finding.{ident}",source_zh_cn=source,ja=[jp],action="lock",target_vi=target,
                 kind="product_title",category="product_title",note=basis,**scope)
        if alts:row["zh_cn_aliases"]=alts
        upsert(decisions,row,"decision_id")
    original=next(r for r in terms if r.get("id")=="skill.red_desire.pure_prayer_holy_light")
    assert original["preferred"]==PRAYER_TARGET and original.get("match_mode")=="exact"
    # The prior reviewed title remains authoritative. Its exact-title rule is
    # intentionally untouched; add only the three quoted Spark contexts.
    basis=("Existing approved Red Desire title 無垢の祈り・ホーリーライト, exact unique 101361 https://umamusu.wiki/Game:Skills/101361 "
           "and inherited 901361 https://umamusu.wiki/Game:Skills/901361. Pinned 172/11360101..03 quote the exact same title. "
           "Keep existing preferred form; do not replace generic/other prayer prose.")
    upsert(terms,dict(id="skill.red_desire.pure_prayer_holy_light.spark",category="skill_name",source_aliases=[PRAYER_SOURCE],
                      preferred=PRAYER_TARGET,compact=[],accepted=[PRAYER_TARGET],forbidden=original.get("forbidden",[]),
                      require_accepted=True,basis=basis,source_paths=["text_data_dict.json"],
                      json_path_prefixes=[["172",f"1136010{i}"] for i in range(1,4)],match_mode="contains",invalidation_scope="item"),"id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_promo_brand_spark_scope_changed="+str(harden()).lower())
