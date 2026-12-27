"""JP-verified original/inherited and exact factor/Spark title identity."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Both original and inherited IDs on the Japanese display were independently
# verified. Existing approved good standalone titles are retained, rather than
# taking the inconsistent factor or Spark translation as authoritative.
ROWS=(
    ("100031","900031","100301","究极帝王舞步","究極テイオーステップ","Bước Nhảy Teio Tối Thượng","Both current titles retain Teio's name/pun; do not genericize it to emperor."),
    ("110101","910101","101002","旅途愉快!","Joyful Voyage!","Joyful Voyage!","Actual Japanese title is already Latin script, preserve it exactly."),
    ("100121","900121","101201","单挑！白热化！","タイマン！デッドヒート！","Quyết Đấu! Nảy Lửa!","Preserve both matching standalone Vietnamese titles, a heated head-to-head contest."),
    ("110121","910121","101202","大碗的爱！一生有口福！","大盛り！ファーストバイト！","Suất Siêu To! Miếng Bánh Đầu Tiên!","Actual Hishi Amazon wedding outfit title and first-bite cake ritual, not lifelong eating luck; https://gamewith.jp/uma-musume/article/show/401057 corroborates exact wedding identity."),
    ("100131","900131","101301","显贵的使命仍需完成","貴顕の使命を果たすべく","Hoàn Thành Sứ Mệnh Cao Quý","Preserve both matching current standalone titles; the purpose of fulfilling a noble duty, not a missed duty or obligation still outstanding."),
    ("110131","910131","101302","赌上最强之名","最強の名を懸けて","Đặt Cược Danh Hiệu Mạnh Nhất","Retain current original's meaning of staking the strongest title."),
    ("120131","920131","101303","波光粼粼、闪耀似君","きらめくは海、まばゆきは君","Biển Lấp Lánh, Người Rạng Ngời","Japanese parallel predicates describe sea and beloved separately, not waves shining like somebody."),
    ("100141","900141","101401","胜利者☆飞扑","プランチャ☆ガナドール","Plancha☆Ganador","Preserve both matching standalone titles and the original Spanish lucha libre vocabulary, rather than a Chinese generic winner who dives."),
    ("100151","900151","101501","献给维多利亚的舞蹈","ヴィットーリアに捧ぐ舞踏","Vũ Điệu Dâng Vittoria","Preserve both matching standalone titles and Italian Vittoria (victory), not the English personal name Victoria."),
    ("120201","920201","102003","悠然随海风","海風にまったり身を任せ","Thong Dong Theo Gió Biển","Both matching existing standalone titles and factor title convey relaxing with the sea breeze naturally."),
    ("110261","910261","102602","行动代号・可可","オペレーション・Cacao","Mật Danh Tác Chiến・Cacao","Preserve actual stylized Latin Cacao, not Cocoa from the Chinese bridge."),
    ("100271","900271","102701","成长吧我的肌肉！","レッツ・アナボリック！","Nào, Cùng Tăng Cơ!","Anabolic muscle-building exclamation, localized into idiomatic Vietnamese instead of awkward English or literal muscles growing by command."),
    ("110291","910291","102902","祝你胃口嘎嘎好！","いっぱいおあげんしぇ！","Ăn Thật Nhiều Vào Nhé!","Yukino's Iwate dialect polite invitation to eat plenty; publisher dictionary article https://dictionary.sanseido-publ.co.jp/column/chiikigo001 explains おあげんせ, and Akita prefectural newsletter https://www.pref.akita.lg.jp/uploads/public/archive_0000005705_00/%E3%82%B9%E3%83%9E%E3%82%A4%E3%83%AB%EF%BC%91%EF%BC%94%EF%BC%95%E5%8F%B7.pdf#page=1 gives おあげんしぇ as 召し上がりください."),
    ("100301","900301","103001","蓝蔷薇追猎者","ブルーローズチェイサー","Kẻ Đuổi Theo Hoa Hồng Xanh","Chaser pursuing a blue rose in Rice Shower's poetic motif, not hunter. The Japanese title itself is katakana."),
    ("110311","910311","103102","清新☆茶室","フレッシュ☆パーラー","Tiệm Giải Khát☆Tươi Mát","Parlor indicates refreshments, not exclusively a tea ceremony room; retain playful star and fresh imagery."),
    ("110391","910391","103902","快意刚劲","快なる剛力","Uy Lực Hứng Khởi","剛力 means mighty physical force (uy lực) and 快 denotes exhilaration (hứng khởi). The named Skill is not a separate Power stat or mere mood; distinguish title from actual Power ceiling in its Spark."),
    ("100411","900411","104101","优等生×爆进=大胜利","優等生×バクシン＝大勝利ッ","Học Sinh Ưu Tú×Bakushin=Đại Thắng","Preserve both matching existing standalone titles and Sakura Bakushin O's signature Bakushin, not literal Bạo Tiến."),
    ("110451","910451","104502","转圈圈妈咪恶作剧♡","ぐるぐるマミートリック♡","Mummy Quay Tít, Bày Trò♡","Famitsu https://www.famitsu.com/news/202109/29235300.html verifies Halloween chiffon mummy costume and exact skill. Both maternal and wrapping mummy motifs are intentional; preserve Mummy rather than literal mother."),
    ("110531","910531","105302","奥义・灼热常夏！！","奥義・常夏バーニング！！","Bí Kỹ・Hè Bất Tận Rực Lửa!!","Summer burning special technique retains 常夏 perpetual summer, not a vague scorching season."),
    ("110671","910671","106702","箭光向日黑云开","玄雲散らす、黄金甲矢","Mũi Tên Vàng Xua Mây Đen","Exact Japanese is a golden arrow dispersing dark clouds, not an arrow aimed at the sun."),
    ("110711","910711","107102","翩翩起舞惜当下","Danser le présent","Danser le présent","Actual Japanese display is French Latin-script title, preserve accents and original lowercase présent."),
    ("100801","900801","108001","情报：已捕获","Info: Acquired","Info: Acquired","Actual Japanese title is already Latin script, preserve matching current standalone titles exactly."),
)
HOP=("120241","920241","102403","跃动舞步♪锁定！","HOP STEP♪LOCK ON!","HOP STEP♪LOCK ON!","Existing approved factor title, extend only its linked original/inherited and three Spark references.")


def scoped_keys(original,inherited,card):
    return [["47",original],["47",inherited],*[[c,card+f"0{i}"] for c in ("147","172") for i in range(1,4)]]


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
        basis=f"Exact Japanese names of original Skill {original} and inherited {inherited}: https://umamusu.wiki/Game:Skills/{original} and https://umamusu.wiki/Game:Skills/{inherited}. Pinned exact same-source trainee {card} factor/Spark triplets. {note}"
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,match_mode="contains",invalidation_scope="item")
        upsert(community,dict(id=f"skill.verified_linked.{original}",category="skill_name",source_aliases=[source],
                              preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.verified-linked-skill.{original}",source_zh_cn=source,
                              ja=[jp],action="lock",target_vi=target,kind="skill_name",category="skill_name",note=basis,**scope),"decision_id")
    original,inherited,card,source,jp,target,note=HOP
    prior=next(r for r in community if r.get("id")=="skill.hop_step_lock_on")
    assert prior["preferred"]==target and prior["match_mode"]=="exact" and prior["json_path_prefixes"]==[["147"]]
    keys=[k for k in scoped_keys(original,inherited,card) if k[0]!="147"]
    basis=f"Existing approved HOP STEP title. Exact JP original {original} https://umamusu.wiki/Game:Skills/{original} and inherited {inherited} https://umamusu.wiki/Game:Skills/{inherited}; pinned same-source Spark triplet. Keep exact category147 prior lock unchanged."
    upsert(community,dict(id=f"skill.hop_step_lock_on.linked",category="skill_name",source_aliases=[source],
                          preferred=target,compact=[],accepted=[target],forbidden=prior.get("forbidden",[]),require_accepted=True,basis=basis,
                          source_paths=["text_data_dict.json"],json_path_prefixes=keys,match_mode="contains",invalidation_scope="item"),"id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_linked_skill_titles_changed="+str(harden()).lower())
