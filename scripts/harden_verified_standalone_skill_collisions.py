from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# Reviewed names and exact JP skill identity already present. Pinned inventory
# proved these title-only compounds once each (except Believe title: 2 names +
# 3 exact Spark descriptions). Mask generic words only within these titles.
TITLE_MASKS={
 'stat.guts':['日本第一的超毅力'],
 'style.nige':['夏风领跑者'],
 'reviewed.skill_name.bf23b0f11fe8':['夏风领跑者'],
 'character.symboli_kris_s':['此乃吉兆！'],
 'reviewed.skill_name.3346bd209f49':['怦然心动'],
}
COMMUNITY_MASKS={'common.stat.guts':['日本第一的超毅力'],'common.style.front_runner':['夏风领跑者']}
# Three exact title-style examples conflict with older curation lock targets.
# Preserve the explicit existing style examples (same verified JP identity),
# including ○/× ordering, and retain old decision evidence in its note.
STYLE_RECONCILE=(
 ('reviewed.skill_name.5ed67c319922','弧线教授','Giáo sư đường cong','Giáo Sư Cung Tuyến'),
 ('reviewed.skill_name.5548558756b5','弯道回复×','Khúc cua hồi phục×','Hồi Phục Khúc Cua×'),
 ('reviewed.skill_name.2f95b62390e8','强攻策','Chiến thuật cường công','Cường Công Kế'),
)
EXACT_TITLES=(
 ('reviewed.skill_name.10590f0f7465','100103211','Ý chí thép số một Nhật Bản'),
 ('skill.102003211','102003211','Kẻ dẫn đầu gió hè'),
 ('skill.good_omen','105601111','Điềm lành đây!'),
 ('reviewed.skill_name.8009678dbfe7','203041','Trái tim rung động'),
 ('reviewed.skill_name.0387ed4ef82f','103502111','10.000.000 mã lực!!!'),
 ('reviewed.skill_name.30814d2113e5','105003111','Độ trễ bằng 0'),
 ('reviewed.skill_name.f2f126255a04','106601111','Công suất 10.000.000%!!'),
)

def harden(root:Path=ROOT):
    names=('term_registry','ui_community_terms','terminology_reviews','characters');paths={n:root/'glossary'/(n+'.json') for n in names};d={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(d,ensure_ascii=False,sort_keys=True);reg=d['term_registry']['terms'];community=d['ui_community_terms']['terms'];decisions=d['terminology_reviews']['decisions']
    def term(i):return next(r for r in reg if r.get('id')==i)
    def decision(row):return next(r for r in decisions if r.get('decision_id')==row['review']['decision_id'])
    def mask(row,values):row['exclude_alias_occurrences_within']=list(dict.fromkeys([*(row.get('exclude_alias_occurrences_within') or []),*values]))
    for ident,values in TITLE_MASKS.items():
        row=term(ident);mask(row,values)
        if row.get('review',{}).get('decision_id'):decision(row)['exclude_alias_occurrences_within']=list(row['exclude_alias_occurrences_within'])
    for ident,values in COMMUNITY_MASKS.items():mask(next(r for r in community if r.get('id')==ident),values)
    mask(d['characters']['characters']['1095'],['正因心怀信念'])
    mask(d['characters']['characters']['1083'],['此乃吉兆！'])
    # Each of these specific strings identifies only the single pinned title.
    for ident,key,target in EXACT_TITLES:
        row=term(ident);dec=decision(row)
        if row['target_vi']!=target or dec['target_vi']!=target:raise ValueError('unexpected reviewed title '+ident)
        scope=dict(source_paths=['text_data_dict.json'],json_path_prefixes=[['47',key]],match_mode='exact',invalidation_scope='item')
        row.update(scope);dec.update(scope)
    examples=json.loads((root/'glossary/skill_name_style.json').read_bytes())['canonical_examples']
    for ident,source,old,target in STYLE_RECONCILE:
        example=next(r for r in examples if r.get('source_zh_cn')==source)
        if example.get('target_vi')!=target:raise ValueError('unexpected established style title '+source)
        row=term(ident);dec=decision(row)
        for r in (row,dec):
            if r['target_vi'] not in (old,target):raise ValueError('unexpected prior title '+source)
            r['target_vi']=target
            note=f' Exact verified skill_name_style title takes precedence for this same JP identity; prior curation rendering was {old}.'
            if note.strip() not in r.get('note',''):r['note']=r.get('note','')+note
    # Old curation used the world term Uma Musume; present owner canon is Mã
    # Nương. The Skill is 日本一のウマ娘, while two other pinned occurrences
    # are self-description voice lines, not a named Skill. Align title to
    # established world policy and scope title lock only to exact key.
    row=term('reviewed.skill_name.29bd34cab80c');dec=decision(row)
    for r in (row,dec):
        if r['target_vi'] not in ('Uma Musume số một Nhật Bản','Mã Nương số một Nhật Bản'):raise ValueError('unexpected prior world title')
        r.update(target_vi='Mã Nương số một Nhật Bản',source_paths=['text_data_dict.json'],json_path_prefixes=[['47','202061']],match_mode='exact',invalidation_scope='item')
        note=' Verified JP 日本一のウマ娘; align the old Uma Musume rendering to current established Mã Nương terminology, with named-title scope only.'
        if note.strip() not in r.get('note',''):r['note']=r.get('note','')+note
    if before==json.dumps(d,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(d[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_standalone_skill_collisions_changed='+str(harden()).lower())
