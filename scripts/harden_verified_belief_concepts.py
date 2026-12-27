from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# Entire 79-row pinned 信念 inventory inspected, distinguish the verified
# character Believe from the noun conviction. Each phrase below is directly
# evidenced in prose/voice/profile or skill description (not named identity).
BELIEF_PHRASES=(
 '绝不退让的信念','坚持信念','信念也很坚定','信念的力量、比任何东西都要强大','信念的强弱','这样的信念','我が信念','心中铭刻信念','心中的信念','我的信念、理想与梦想','怀揣着各自的信念','非常珍视的信念','决不放弃的信念','马娘们的信念所设','强烈信念化为力量','强烈的信念将绽放','带着信念前进','夢を、愛を、信念を','胸怀信念，前进','化信念为力量',
)
# In these exact concepts 力量 is resilience/conviction, not the Power stat.
POWER_PHRASES=('信念的力量、比任何东西都要强大','强烈信念化为力量','化信念为力量','展现出坚定不移的力量')


def harden(root:Path=ROOT):
    names=('characters','term_registry','ui_community_terms','terminology_reviews');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    r=data['characters']['characters']['1095']
    if r.get('canonical')!='Believe':raise ValueError('unexpected verified character identity')
    r['exclude_alias_occurrences_within']=list(dict.fromkeys([*(r.get('exclude_alias_occurrences_within') or []),*BELIEF_PHRASES]))
    for name,ident in (('term_registry','stat.power'),('ui_community_terms','common.stat.power')):
        row=next(r for r in data[name]['terms'] if r.get('id')==ident);row['exclude_alias_occurrences_within']=list(dict.fromkeys([*(row.get('exclude_alias_occurrences_within') or []),*POWER_PHRASES]))
    power=next(r for r in data['term_registry']['terms'] if r.get('id')=='stat.power')
    decision=next(r for r in data['terminology_reviews']['decisions'] if r.get('decision_id')=='parallel.ctx-67f8551f77807292-v1.term-0238.11')
    decision['exclude_alias_occurrences_within']=list(power['exclude_alias_occurrences_within'])
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_belief_concepts_changed='+str(harden()).lower())
