"""Four exact pinned title/full-name aliases using the publisher's Global brands."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ROWS=(
    ("104601","[绝对☆LOVE]","醒目飞鹰","[あぶそりゅーと☆LOVE]","スマートファルコン","[LOVE☆4EVER]","Smart Falcon",
     "Publisher Global title metadata https://www.youtube.com/watch?v=VITCewKp-qE; exact game ID https://gametora.com/umamusume/characters/104601-smart-falcon. Lexical 4EVER means forever, not gameplay quantity. JP identity corroborated by https://www.famitsu.com/news/202105/06219880.html."),
    ("105602","[吉兆·初岚]","待兼福来","[吉兆・初あらし]","マチカネフクキタル","[Lucky Tidings]","Matikanefukukitaru",
     "Publisher Global title metadata https://www.youtube.com/watch?v=n0bMxbyBv6k, exact game ID https://gametora.com/umamusume/characters/105602-matikanefukukitaru; publisher JP title https://umamusume.jp/news/detail?id=2998. Costume epithet 吉兆 is not Symboli Kris S."),
)


def harden(root:Path=ROOT):
    p=root/"glossary/terminology_reviews.json"
    data=json.loads(p.read_bytes())
    rows=data["decisions"]
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for ident,source,cn,jp,ja,title,name,basis in ROWS:
        for category,src,original,target,kind in (
            ("5",source,jp,title,"trainee_card_title"),
            ("4",source+cn,jp+ja,title+" "+name,"trainee_card_full_name"),
        ):
            assert any(d.get("source_zh_cn")==src and d.get("action")=="defer" for d in rows), src
            row=dict(decision_id=f"audit.finding.verified-global-costume.{ident}.{category}",source_zh_cn=src,
                     ja=[original],action="lock",target_vi=target,kind=kind,category=kind,
                     source_paths=["text_data_dict.json"],json_path_prefixes=[[category,ident]],
                     match_mode="exact",invalidation_scope="item",note=basis)
            old=next((d for d in rows if d.get("decision_id")==row["decision_id"]),None)
            if old is None:rows.append(row)
            else:old.update(row)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_global_costume_titles_changed="+str(harden()).lower())
