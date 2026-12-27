from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def scope(keys,mode='contains'):
    return dict(source_paths=['text_data_dict.json'],json_path_prefixes=keys,match_mode=mode,invalidation_scope='item')

# Entire e7776e4 inventory checked: 光明 142 (7 named Skill 203642), 序曲
# 11 (7 named Skill 203922), 一飞冲天！ 2 (one exact Skill 103502211).
SKILLS=(
 ('reviewed.skill_name.6b9641d2417b','parallel.ctx-67f8551f77807292-v1.term-0017.01','Ánh sáng','光明',scope([['47','203642']]+[[c,'203640'+str(i)] for c in ('147','172') for i in range(1,4)])),
 ('reviewed.skill_name.3df5903dbdcd','parallel.ctx-67f8551f77807292-v1.term-0036.05','Prelude','序曲',scope([['47','203922']]+[[c,'203920'+str(i)] for c in ('147','172') for i in range(1,4)])),
 ('skill.kitto_toberu','parallel.ctx-67f8551f77807292-v1.term-0008.19','Nhất định sẽ bay được!','一飞冲天！',scope([['47','103502211']],'exact')),
)
# Exact verified source compounds; not whole-row exemption. Wrestling occurs 3
# times; other compounds here once each in the pinned source.
MASKS={
 'term_registry':('terms','id',{'surface.turf':['躺在草地上'],'distance.mile':['パールスマイル'],'currency.jewel':['世上的各种\r\n宝石','任何一种宝石','最顶级宝石'],'race.generic':['摔跤比赛'],'stat.guts':['展现出毅力的大阪少女']}),
 'ui_community_terms':('terms','id',{'common.surface.dirt':['流沙土狱','沙沙土为我鼓掌'],'common.distance.mile':['パールスマイル'],'common.surface.turf.zhcn':['躺在草地上'],'common.stat.guts':['展现出毅力的大阪少女']}),
 'terminology_reviews':('decisions','decision_id',{'audit.finding.turf-surface-zhcn-context':['躺在草地上'],'parallel.ctx-67f8551f77807292-v1.term-0234.17':['世上的各种\r\n宝石','任何一种宝石','最顶级宝石']}),
}
BRIGHT_PATHS=['text_data_dict.json','character_system_text_dict.json','race_jikkyo_message_dict.json']
# Explicit person references, not all prose containing 光明 (light/bright).
BRIGHT_KEYS=[['1020','90018'],['1022','91019'],['1027','91021'],['1030','91219'],['1042','91001'],['1059','91029'],['1064','90001'],['1073','91011'],['181','501074514'],['181','501074702'],['181','501074703'],['181','501074704'],['259','1027'],['290','10270103'],['88','20052'],['88','20057'],['88','30087'],['88','30244'],['88','30308'],['4113']]
BRIGHT=dict(id='character.mejiro_bright.nickname_contexts',category='proper_name',source_aliases=['光明'],preferred='Mejiro Bright',compact=['Bright'],accepted=['Mejiro Bright','Bright'],forbidden=[],require_accepted=True,source_paths=BRIGHT_PATHS,json_path_prefixes=BRIGHT_KEYS,match_mode='contains',invalidation_scope='item',basis='Official Cygames Mejiro Bright identity https://umamusume.jp/character/mejirobright/; 20 exact pinned character/event/profile/commentary keys where shortened 光明 unequivocally names her (Mejiro family, Dober, speech and named events). Bright or full Mejiro Bright is accepted; generic light, unrelated people and Skill 203642 stay distinct.')

def harden(root:Path=ROOT):
    names=('term_registry','ui_community_terms','terminology_reviews');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for name,key,idkey,index in (('term_registry','terms','id',0),('terminology_reviews','decisions','decision_id',1)):
        for rule in SKILLS:
            row=next(r for r in data[name][key] if r.get(idkey)==rule[index]);
            if row['target_vi']!=rule[2]:raise ValueError('unexpected prior Skill title')
            row.update(rule[4])
    for n,(key,idkey,rules) in MASKS.items():
        for ident,values in rules.items():
            row=next(r for r in data[n][key] if r.get(idkey)==ident)
            row['exclude_alias_occurrences_within']=list(dict.fromkeys([*(row.get('exclude_alias_occurrences_within') or []),*values]))
    terms=data['ui_community_terms']['terms'];old=next((r for r in terms if r.get('id')==BRIGHT['id']),None)
    if old is None:terms.append(dict(BRIGHT))
    else:old.update(BRIGHT)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_secondary_voice_contexts_changed='+str(harden()).lower())
