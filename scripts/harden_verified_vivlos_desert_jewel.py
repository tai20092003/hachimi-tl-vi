from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE='为甜点宝石而着迷';JP='デザートジュエルに魅せられ';TARGET='Mê Đắm Viên Ngọc Sa Mạc'
SCOPE=dict(source_paths=['text_data_dict.json'],json_path_prefixes=[['47','109102111']],match_mode='exact',invalidation_scope='item')
BASIS='Official Cygames skill list https://umamusume.jp/news/detail?id=3413 confirms デザートジュエルに魅せられ; exact JP-only evolution Skill 109102111 verified https://umamusu.wiki/Game:Skills/109102111. Both https://gametora.com/umamusume/characters/109102-vivlos and https://www.mihonostudios.com/database/skills/109102111 render Desert Jewel’s Allure (not official Global). Primary Cygames Vivlos profile https://umamusume.jp/character/vivlos/ confirms fascination with Dubai and its glamorous life, so desert is the evidenced motif, not dessert/currency as the lossy Chinese bridge implies. Exact single pinned e7776e4 title key only. Preserve old defer as historical evidence and supersede it with this specific JP-backed lock.'


def upsert(rows,row,key):
    prev=next((r for r in rows if r.get(key)==row[key]),None)
    if prev is None:rows.append(row)
    else:prev.update(row)

def harden(root:Path=ROOT):
    names=('term_registry','ui_community_terms','terminology_reviews');paths={n:root/'glossary'/(n+'.json') for n in names};d={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(d,ensure_ascii=False,sort_keys=True)
    decisions=d['terminology_reviews']['decisions']
    prior=next(r for r in decisions if r.get('decision_id')=='parallel.ctx-67f8551f77807292-v1.term-0012.11')
    if prior.get('source_zh_cn')!=SOURCE or prior.get('action')!='defer' or JP not in prior.get('note',''):raise ValueError('unexpected historical Vivlos defer')
    upsert(d['ui_community_terms']['terms'],dict(id='skill.vivlos.desert_jewel',category='skill_name',source_aliases=[SOURCE],preferred=TARGET,compact=[],accepted=[TARGET],forbidden=[],require_accepted=True,basis=BASIS,**SCOPE),'id')
    upsert(decisions,dict(decision_id='audit.finding.skill-vivlos-desert-jewel',source_zh_cn=SOURCE,ja=[JP],action='lock',target_vi=TARGET,kind='skill_name',category='skill_name',note=BASIS,**SCOPE),'decision_id')
    currency=next(r for r in d['term_registry']['terms'] if r.get('id')=='currency.jewel');currency['exclude_alias_occurrences_within']=list(dict.fromkeys([*(currency.get('exclude_alias_occurrences_within') or []),SOURCE]))
    cur_dec=next(r for r in decisions if r.get('decision_id')=='parallel.ctx-67f8551f77807292-v1.term-0234.17');cur_dec['exclude_alias_occurrences_within']=list(currency['exclude_alias_occurrences_within'])
    if before==json.dumps(d,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(d[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_vivlos_desert_jewel_changed='+str(harden()).lower())
