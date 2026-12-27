from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

TIARA_SCOPE=dict(source_paths=['text_data_dict.json','character_system_text_dict.json'],json_path_prefixes=[['163','1109'],['88','10114'],['181','501109116'],['181','501109404'],['1109','20037'],['1109','70001'],['1109','92002']],match_mode='contains',invalidation_scope='item')
TIARA='Mã Nương tuyến Tiara'
# Cygames glossary explicitly defines the race route, not a crowned winner.
TIARA_BASIS='Cygames JP story glossary https://umamusume.jp/contents/game/mainstory/part2/ defines ティアラウマ娘 as those targeting the Tiara-route races, distinct from winners of the three titles. Exact 7 relevant e7776e4 profile/event/voice records; preserve Vietnamese Mã Nương and existing Triple Tiara terminology. Do not capture the 71 三后冠赛马娘 or one 双后冠赛马娘 race-commentary records.'
GAUGE_SCOPE=dict(source_paths=['localize_dict.json','text_data_dict.json'],json_path_prefixes=[['SingleModeScenarioRamen619'+f'{k:03d}'] for k in (76,77,78,97,98,114)]+[['63','365']],match_mode='contains',invalidation_scope='item')
GAUGE='Thanh bí quyết'
GAUGE_BASIS='Cygames official scenario mechanics https://umamusume.jp/contents/game/scenario/toresenken/ identifies 習得ゲージ as the meter accumulated to acquire Ramen Tips (ラーメンのコツ). This compact Vietnamese UI term describes its actual role without claiming an official Global label. All seven pinned e7776e4 occurrences verified, including tutorial.'
BUD_SCOPE=dict(source_paths=['text_data_dict.json'],json_path_prefixes=[['142','24']],match_mode='exact',invalidation_scope='item')
BUD='Flower Bud Awaiting Spring'
BUD_BASIS='Existing reviewed exact lock already verifies Sakura Laurel condition 春待つ蕾. JP character event data https://gametora.com/ja/umamusume/characters/107601-sakura-laurel independently confirms the named condition and recovery in her early Career. Only one pinned e7776e4 source occurrence, 142/24. Preserve established English localization, explicitly not official Global; later unresolved defer superseded by concrete JP identity proof.'

def upsert(rows,row,key):
    old=next((r for r in rows if r.get(key)==row[key]),None)
    if old is None:rows.append(row)
    else:old.update(row)

def harden(root:Path=ROOT):
    names=('canonical_findings','ui_community_terms','terminology_reviews','term_registry');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for fid,source,target,scope,term_id,decision_id,ja,basis,category in (
      ('cf-4913f1001e36d78b','后冠赛马娘',TIARA,TIARA_SCOPE,'world.tiara_umamusume','audit.finding.tiara-umamusume-verified','ティアラウマ娘',TIARA_BASIS,'system'),
      ('cf-b42d17e3249f4950','习得槽',GAUGE,GAUGE_SCOPE,'scenario.ramen.acquisition_gauge','audit.finding.ramen-acquisition-gauge-verified','習得ゲージ',GAUGE_BASIS,'system'),
      ('cf-bbd5eb705be28b90','待春之蕾',BUD,BUD_SCOPE,'condition.sakura_laurel.spring_bud_awaiting_spring','audit.finding.condition-sakura-laurel-spring-bud-verified-context','春待つ蕾',BUD_BASIS,'condition'),
    ):
        row=next((r for r in data['canonical_findings']['findings'] if r.get('finding_id')==fid and r.get('source_zh_cn')==source),None)
        if row is None:raise ValueError('missing finding '+fid)
        evidence=row.get('evidence') or []
        if not evidence or not all(e.get('source_path') in scope['source_paths'] and e.get('json_path') in scope['json_path_prefixes'] and source in e.get('source_text','') for e in evidence):raise ValueError('unverified context '+fid)
        row['json_path_prefixes']=[list(k) for k in dict.fromkeys(tuple(e['json_path']) for e in evidence)];row['suggested_targets_vi']=list(dict.fromkeys([*(row.get('suggested_targets_vi') or []),target]))
        upsert(data['ui_community_terms']['terms'],dict(id=term_id,category=category,source_aliases=[source],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),'id')
        upsert(data['terminology_reviews']['decisions'],dict(decision_id=decision_id,source_zh_cn=source,ja=[ja],action='lock',target_vi=target,kind='condition' if category=='condition' else 'system_label',category=category,note=basis,**scope),'decision_id')
    old=next(r for r in data['term_registry']['terms'] if r.get('id')=='reviewed.condition.18a0a899db68')
    old_dec=next(r for r in data['terminology_reviews']['decisions'] if r.get('decision_id')==old['review']['decision_id'])
    if old['target_vi']!=BUD or old_dec['target_vi']!=BUD:raise ValueError('unexpected prior approved Condition target')
    for r in (old,old_dec):r.update(BUD_SCOPE)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_tiara_ramen_condition_changed='+str(harden()).lower())
