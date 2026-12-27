"""Owner-approved Vietnamese ordinary Japanese Skill title identities.

2026-12-27 19:00 ICT: localize ordinary previously preserved JP-script
Skill names by Japanese meaning; preserve official brand/Latin identities.
Only the exact 103 pinned 47/147/172 records below are changed. Source JP
names and prior decisions remain traceable; do not infer other IDs or titles.
"""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Title:
    source: str
    aliases: tuple[str,...]
    jp: str
    vi: str
    ids: tuple[str,...]
    factor: str
    decision: str
    registry: str
    community: str
    findings: tuple[str,...]
    note: str

    @property
    def keys(self):
        return [["47",i] for i in self.ids]+[[c,self.factor+f"0{i}"] for c in ("147","172") for i in range(1,4)]

    @property
    def sources(self):return [self.source,*self.aliases]

    @property
    def scope(self):return dict(source_paths=["text_data_dict.json"],json_path_prefixes=self.keys,match_mode="contains",invalidation_scope="item")

    @property
    def basis(self):
        ids=" ".join(f"https://umamusu.wiki/Game:Skills/{i}" if i!="901271" else "https://xn--gck1f423k.xn--1bvt37a.tools/skills/901271" for i in self.ids)
        return (f"Verified Japanese Skill {self.jp}, exact IDs {', '.join(self.ids)}: {ids}. Pinned e7776e4 factor {self.factor} title/Spark triplets and exact source aliases. "
                f"Owner 2026-12-27 19:00 ICT explicitly approved semantic Vietnamese localization of ordinary JP-script Skill titles, preserving official brand/Latin identities. {self.note}")

TITLES=(
    Title("花开世界",(),"花開き、世界","Thế Giới Nở Hoa",("100761","900761"),"107601","audit.finding.sakura-laurel-hana-hiraki-sekai","reviewed.proper_name.e6811232d628","skill.sakura_laurel.hana_hiraki_sekai.owner_vi",("cf-06984f744bab0faa",),"Sakura Laurel's lyrical world in bloom, not an invented line about the world opening."),
    Title("至死不渝的爱",(),"解けぬ結い目","Mối Duyên Chẳng Thể Gỡ",("110861","910861"),"108602","audit.finding.mejiro-ramonu-tokenu-yuime","reviewed.proper_name.70e0b5af92f1","proper_name.mejiro_ramonu_tokenu_yuime.skill110861",("cf-03735d8f77de39a1","cf-e0a2fc58254707e4"),"Ramonu wedding costume: a knot/bond that cannot be untied, preserve the tie metaphor without Chinese lifelong/death extrapolation."),
    Title("跟上我的Mashup！",(),"ノッてけ、マッシュアップ！","Quẩy Cùng Mashup Nào!",("110651","910651"),"106502","audit.finding.skill-daitaku-helios-notteke-mashup","reviewed.skill_name.4e852040ad45","skill.daitaku_helios.notteke_mashup",("cf-1c74738dc57289c2",),"Helios's party-gal invitation to get into the groove, preserve existing Mashup music term, not a literal follow-me command."),
    Title("优雅清风待花开",(),"麗しき花信風","Gió Thanh Nhã Báo Mùa Hoa",("100741","900741"),"107401","audit.finding.skill-mejiro-bright-uruwashiki-kashinfu","reviewed.skill_name.5bc3b8580944","skill.mejiro_bright.uruwashiki_kashinfu",("cf-20daf14912d7ad9f",),"花信風 is the seasonal breeze heralding flowering, 麗しき graceful/beautiful. Reflect Bright's elegant tone; official ordinary Global translation does not displace owner VI preference."),
    Title("闪光☆着陆",(),"ひらめき☆ランディング","Lóe Sáng☆Hạ Cánh",("100241","900241"),"102401","audit.finding.skill-hirameki-landing","reviewed.skill_name.df5eb14b8d7f","skill.hirameki_landing.preserve_japanese_title",("cf-ad9a0e684ca4b05b",),"Mayano Top Gun aviation motif, flash/inspiration and landing, preserve ☆. Correct legacy locator 101311: exact skill and inherited rows are 100241/900241. Ordinary Global Flashy☆Landing is not an official brand requiring English."),
    Title("天天晴晴 年年甜甜蜜蜜",("天天晴晴,年年甜甜蜜蜜","天天晴晴、年年甜甜蜜蜜"),"もちっと・ハレハレ","Dẻo Mềm・Rạng Rỡ",("120601","920601"),"106003","audit.finding.skill-nice-nature-mochitto-harehare","reviewed.skill_name.9d1b4850c2ca","skill.nice_nature.mochitto_harehare.preserve_japanese_title",("cf-31da34af7c159e06",),"New Year Nice Nature: もちっと mochi-like chewy softness and ハレハレ bright, festive cheer; retain separator and avoid invented year-after-year sweet life."),
    Title("轻柔软绵时光",(),"ふわもこアワー","Khoảnh Khắc Bồng Bềnh",("110871","910871"),"108702","audit.finding.skill-aston-machan-fuwamoko-hour","reviewed.skill_name.2d0e3e4a74a8","skill.aston_machan.fuwamoko_hour.preserve_japanese_title",("cf-3236b7b35703be33","cf-8145ea6eed6796fe"),"Aston Machan candy costume: fluffy/puffy soft moment, playful tactile imagery rather than arbitrary psychological gentleness."),
    Title("尚为花蕾的我啊 绽放吧！",("尚为花蕾的我啊,绽放吧！","尚为花蕾的我啊、绽放吧！"),"咲け咲け！私！","Nở Rộ Nào, Mình Ơi!",("110691","910691"),"106902","audit.finding.skill-sake-sake-watashi","reviewed.skill_name.cc966060cbcc","skill.sake_sake_watashi.preserve_japanese_title",("cf-34712a82cbc24dd0",),"Sakura Chiyono O's repeated self-encouragement to bloom; natural Vietnamese self-address without adding the not-yet-bud proposition of the Chinese bridge."),
    Title("传递到梦想前方吧！",(),"夢の先へ、届け！","Vươn Tới Bên Kia Giấc Mơ!",("110351","910351"),"103502","audit.finding.skill-yume-no-saki-e-todoke","reviewed.skill_name.13a1e040925d","skill.yume_no_saki_e_todoke.preserve_japanese_title",("cf-38b275f2fb92c854",),"Winning Ticket's imperative wish to reach the far side of dreams, retain the aspirational destination rather than literal deliver. Ordinary Global Ticket to Your Dreams! is not an official brand."),
    Title("惊叹的饕餮盛宴！",(),"あっぱれ大盤振る舞い！","Tưng Bừng Chiêu Đãi!",("110681","910681"),"106802","audit.finding.skill-kitasan-black-appare-obanburumai","reviewed.skill_name.c930943039c4","skill.kitasan_black.new_year.appare_obanburumai.preserve_japanese_title",("cf-704e653261dc3150",),"New Year Kitasan generosity and festive lavish hospitality, not Chinese gluttony or food obsession."),
    Title("捕捉目标！正义执行！",(),"対象捕捉！正義遂行！","Khóa Mục Tiêu! Thực Thi Chính Nghĩa!",("101271","901271"),"112701","audit.finding.skill-fenomeno-target-capture-justice","reviewed.skill_name.ea9a412e7c85","skill.fenomeno.target_capture_justice.preserve_japanese_title",("cf-547f1a03893d2440",),"Fenomeno's police-style target acquisition and imperative justice execution; assertive two-stage voice, preserve exclamation marks."),
    Title("世代变革者",("世代改变者",),"時代を変える者","Người Đổi Thay Thời Đại",("210352",),"21035","audit.finding.skill-jidai-wo-kaeru-mono","reviewed.skill_name.688289705755","skill.jidai_wo_kaeru_mono.preserve_japanese_title",("cf-59246d563b15dad8",),"時代 means era/time, not generation; ordinary Skill 210352 and exact factor aliases. Gold Skill 210351 新たな伝説を築く者 is distinct and untouched."),
    Title("灿然阔步",(),"爛然闊歩","Sải Bước Huy Hoàng",("110571","910571"),"105702","audit.finding.skill-ranzen-kappo","reviewed.skill_name.df479751559c","skill.ranzen_kappo.preserve_japanese_title",("cf-84bac56a7f559d24",),"New Year Mr. C.B.: resplendent and bold stride, commercial-game Vietnamese title based on exact JP, not old Chinese calque."),
)
BY_SOURCE={row.source:row for row in TITLES}


def localized_title(source):return BY_SOURCE[source].vi


def apply_owner_policy(source,rule,decision):
    """Migrate the existing legacy rule/decision, retaining stable IDs."""
    row=BY_SOURCE[source]
    assert rule['id']==row.community and decision['decision_id']==row.decision
    assert decision['source_zh_cn']==row.source
    assert rule.get('preferred') in (row.jp,row.vi) and decision.get('target_vi') in (row.jp,row.vi)
    aliases=row.sources+[row.jp] if row.jp in rule.get('source_aliases',[]) else row.sources
    forbidden=list(dict.fromkeys([*(rule.get('forbidden') or []),row.jp]))
    assert not any(f.casefold() in row.vi.casefold() for f in forbidden),row.source
    rule=dict(rule,source_aliases=aliases,preferred=row.vi,accepted=[row.vi],compact=[],forbidden=forbidden,require_accepted=True,basis=row.basis,**row.scope)
    decision=dict(decision,target_vi=row.vi,ja=[row.jp],note=row.basis,**row.scope)
    if row.aliases:decision['zh_cn_aliases']=list(row.aliases)
    return rule,decision
