"""Exact pinned original/inherited/F-Spark identity pairs, independently JP-verified."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Original and inherited IDs are separately verified against the Japanese
# display titles, not inferred merely from matching zh-CN strings.
ROWS=(
    ("100511","900511","105101","花苞绽放之时","つぼみ、ほころぶ時","Khi Nụ Hoa Hé Nở","The poetic bud beginning to open, preserve existing good original phrasing."),
    ("100521","900521","105201","满怀期待地迎接顶点吧","ワクワククライマックス","Háo Hức Chờ Cao Trào","Haru Urara's excited anticipation of the climax, not a literal summit or rank."),
    ("100531","900531","105301","热血！！风纪进击","熱血！！風紀アタック","Nhiệt Huyết!! Xung Phong Giữ Kỷ Luật","Bamboo Memory's disciplinary charge; retain the punchy repeated exclamation."),
    ("100541","900541","105401","疾风爆走天马冲刺！","疾風爆走ペガサスダッシュ！","Thiên Mã Bứt Tốc Như Gió Lốc!","Biko Pegasus's superhero dash and wind imagery; preserve existing original title."),
    ("100561","900561","105601","快来了要来了让它来啊！","来ます来てます来させます！","Sắp Tới, Đang Tới, Gọi Tới Nào!","Fukukitaru's fortune-telling catchphrase builds future, present, causative; preserve all three beats."),
    ("100661","900661","106601","引擎全开！大喷射！","エンジン全開！大噴射！","Động Cơ Hết Công Suất! Phun Phản Lực Cực Đại!","Twin Turbo's engine and exaggerated jet imagery; existing factor title rather than generic acceleration."),
    ("100931","900931","109301","幸福的湛蓝光芒","幸せの青い光","Ánh Lam Hạnh Phúc","K.S. Miracle's poetic blue light of happiness, compact existing original."),
    ("100961","900961","109601","知宵欺敌、百战不殆","知宵欺敵、百戦不殆","Thấu thời lừa địch, trăm trận không nguy","Preserve the previously approved No Reason title used by the comma/space factor variants. Only the missing ideographic-comma standalone alias is added; 知宵 is stylized and 百戦不殆 means free from peril, not undefeated."),
    ("110011","910011","100102","激动人心♪海中深潜","わやかわ♪マリンダイヴ","Siêu Dễ Thương♪Lặn Biển","Special Week's cute Hokkaido dialect わやかわ combines extreme/cute, not emotional excitement; https://yabeebear.hokkaido.jp/hokkaidoben/post-139/ confirms vernacular 可愛すぎてわや. マリンダイヴ is marine dive."),
    ("110021","910021","100202","向海平线的彼端","水平線のその先へ","Tới Bên Kia Đường Chân Trời","Beyond the horizon, rather than just looking toward it; preserve existing inherited title."),
    ("110031","910031","100302","非我莫属","絶対は、ボクだ","Không Ai Ngoài Ta","Tokai Teio's emphatic self-assurance; existing identical factor title expresses exclusive certainty naturally."),
    ("110041","910041","100402","直击心脏♪Chu","グッときて♪Chu","Chạm Thẳng Tim♪Chu","グッときて expresses emotional impact; inherited title preserves the affectionate Chu, not a combat strike."),
)


def scoped_keys(original,inherited,card):
    keys=[["47",original],["47",inherited]]
    if original!="100961":
        keys.extend([[c,card+f"0{i}"] for c in ("147","172") for i in range(1,4)])
    return keys


def harden(root:Path=ROOT):
    names=("ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    community=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    def upsert(items,row,key):
        old=next((r for r in items if r.get(key)==row[key]),None)
        if old is None:items.append(row)
        else:old.update(row)
    for original,inherited,card,source,jp,target,note in ROWS:
        assert any(d.get("source_zh_cn")==source and d.get("action")=="defer" for d in decisions),source
        keys=scoped_keys(original,inherited,card)
        basis=f"Exact Japanese names of unique Skill {original} and inherited {inherited}: https://umamusu.wiki/Game:Skills/{original} and https://umamusu.wiki/Game:Skills/{inherited}. Pinned source confirms matching trainee {card} factor triplets. {note}"
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,
                   match_mode="exact" if original=="100961" else "contains",invalidation_scope="item")
        upsert(community,dict(id=f"skill.verified_pair.{original}",category="skill_name",source_aliases=[source],
                              preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.skill-pair-consistency.{original}",source_zh_cn=source,
                              ja=[jp],action="lock",target_vi=target,kind="skill_name",category="skill_name",note=basis,**scope),"decision_id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_skill_pair_consistency_changed="+str(harden()).lower())
