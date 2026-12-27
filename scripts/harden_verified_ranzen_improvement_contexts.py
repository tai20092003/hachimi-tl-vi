from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def scope(keys):return dict(source_paths=['text_data_dict.json'],json_path_prefixes=keys,match_mode='contains',invalidation_scope='item')
# All pinned occurrences: 8 Ranzen Kappo exact title/Spark records; 14
# 精益求精 occurrences, only 7 actual named Skill keys (203122).
RANZEN=scope([['47','110571'],['47','910571']]+[[c,'1057020'+str(i)] for c in ('147','172') for i in range(1,4)])
IMPROVE=scope([['47','203122']]+[[c,'203120'+str(i)] for c in ('147','172') for i in range(1,4)])


def harden(root:Path=ROOT):
    names=('canonical_findings','term_registry','ui_community_terms','terminology_reviews','characters');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for name,key,idkey,pairs in (
      ('term_registry','terms','id',( ('reviewed.skill_name.df479751559c','Sải Bước Huy Hoàng',RANZEN),('reviewed.skill_name.63dcf4c5b075','Vươn tới tầm cao mới',IMPROVE) )),
      ('terminology_reviews','decisions','decision_id',( ('audit.finding.skill-ranzen-kappo','Sải Bước Huy Hoàng',RANZEN),('parallel.ctx-67f8551f77807292-v1.term-0071.13','Vươn tới tầm cao mới',IMPROVE) )),
    ):
        for ident,target,rule_scope in pairs:
            row=next(r for r in data[name][key] if r.get(idkey)==ident)
            if row['target_vi']!=target:raise ValueError('unexpected prior Skill target')
            row.update(rule_scope)
    r=next(r for r in data['ui_community_terms']['terms'] if r.get('id')=='skill.ranzen_kappo.preserve_japanese_title')
    if r['preferred']!='Sải Bước Huy Hoàng':raise ValueError('unexpected prior title')
    r.update(RANZEN)
    row=next(r for r in data['canonical_findings']['findings'] if r.get('finding_id')=='cf-84bac56a7f559d24')
    ev=row.get('evidence') or []
    if not ev or not all(e.get('source_path')=='text_data_dict.json' and e.get('json_path') in RANZEN['json_path_prefixes'] and '灿然阔步' in e.get('source_text','') for e in ev):raise ValueError('unverified Ranzen finding')
    row['json_path_prefixes']=[list(k) for k in dict.fromkeys(tuple(e['json_path']) for e in ev)]
    # Each exact phrase occurs once in e7776e4; ordinary fan cheering and
    # profile resolve are not Power, polite give is not the running style,
    # personal conviction is not Believe. Other instances remain enforceable.
    masks=(
      ('term_registry','terms','id','stat.power',['也提供了力量','化逆境为力量']),
      ('ui_community_terms','terms','id','common.stat.power',['也提供了力量','化逆境为力量']),
      ('terminology_reviews','decisions','decision_id','parallel.ctx-67f8551f77807292-v1.term-0238.11',['也提供了力量','化逆境为力量']),
      ('term_registry','terms','id','style.sashi',['差し上げる']),
      ('ui_community_terms','terms','id','common.style.late_surger',['差し上げる']),
    )
    for name,key,idkey,ident,values in masks:
        r=next(r for r in data[name][key] if r.get(idkey)==ident)
        r['exclude_alias_occurrences_within']=list(dict.fromkeys([*(r.get('exclude_alias_occurrences_within') or []),*values]))
    power=next(r for r in data['term_registry']['terms'] if r.get('id')=='stat.power')
    power_dec=next(r for r in data['terminology_reviews']['decisions'] if r.get('decision_id')=='parallel.ctx-67f8551f77807292-v1.term-0238.11')
    power_dec['exclude_alias_occurrences_within']=list(power['exclude_alias_occurrences_within'])
    believe=data['characters']['characters']['1095'];believe['exclude_alias_occurrences_within']=list(dict.fromkeys([*(believe.get('exclude_alias_occurrences_within') or []),'贯彻自我正义的信念']))
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_ranzen_improvement_contexts_changed='+str(harden()).lower())
