from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# In-game Global screenshot text verified directly, hosted on uma.guide:
# https://uma.guide/img/guides/article/dreamrecord.webp (Team History Updated)
# https://uma.guide/img/guides/article/dreamwin.webp (Team History Record Bonus)
TEAM_BASIS='Exact Global in-game UI screenshots https://uma.guide/img/guides/article/dreamrecord.webp and https://uma.guide/img/guides/article/dreamwin.webp in https://uma.guide/guides/dream-team establish Team History and Team History Record Bonus. This overrides older fan EN Team Status/Roster wording. Only the two exact pinned e7776e4 localize keys, not generic roster.'
# Cygames official status screenshot verified visually: 確かな手応え.
MECHA_BASIS='Cygames JP scenario https://umamusume.jp/contents/game/scenario/mechaumamusume/ and primary screenshot https://images.microcms-assets.io/assets/973fc097984b400db8729642ddff5938/40ffc72248434c2db5f3ea2f5fb8f01f/5-1-1.png show research progress status 確かな手応え. Hands-on game evidence https://www.4gamer.net/games/414/G041434/20241008046/ confirms remaining Research Lv to reach S-evaluation. Exact pinned tutorial 63/264 independently says 反应可靠 guarantees S evaluation in UGE; exact localize keys 194009 (status) and 194077 (remaining to threshold). Natural Vietnamese localization, not claim official Global label or literal machine reaction/race distance.'
MECHA='Tiến triển vững chắc'
THRESHOLD='Còn tới mốc Tiến triển vững chắc'

def scope(paths,keys,mode):return dict(source_paths=paths,json_path_prefixes=keys,match_mode=mode,invalidation_scope='item')

RULES=(
 ('team_building.team_history','audit.finding.team-history-verified','队伍轨迹','Team History',scope(['localize_dict.json'],[['TeamBuilding400100'],['TeamBuilding408045']],'contains'),TEAM_BASIS),
 ('team_building.team_history_record_bonus','audit.finding.team-history-record-bonus-verified','队伍轨迹 名册加成','Team History Record Bonus',scope(['localize_dict.json'],[['TeamBuilding408045']],'exact'),TEAM_BASIS),
 ('scenario.mecha.research_progress_s','audit.finding.mecha-research-progress-s-verified','反应可靠',MECHA,scope(['localize_dict.json','text_data_dict.json'],[['SingleModeScenarioMecha194009'],['63','264']],'contains'),MECHA_BASIS),
 ('scenario.mecha.research_progress_s_threshold','audit.finding.mecha-research-progress-s-threshold-verified','距反应可靠',THRESHOLD,scope(['localize_dict.json'],[['SingleModeScenarioMecha194077']],'exact'),MECHA_BASIS),
)

def upsert(rows,row,key):
    old=next((r for r in rows if r.get(key)==row[key]),None)
    if old is None:rows.append(row)
    else:old.update(row)

def harden(root:Path=ROOT):
    names=('canonical_findings','ui_community_terms','terminology_reviews');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for fid,rule,expected_key in (('cf-b36d40eeba1e350c',RULES[0],'TeamBuilding408045'),('cf-6723bdf7d915f74d',RULES[3],'SingleModeScenarioMecha194077')):
        _,_,source,target,rulescope,basis=rule
        row=next((r for r in data['canonical_findings']['findings'] if r.get('finding_id')==fid and r.get('source_zh_cn')==source),None)
        if row is None:raise ValueError('missing verified finding '+fid)
        evidence=row.get('evidence') or []
        if not evidence or not all(e.get('source_path')=='localize_dict.json' and e.get('json_path')==[expected_key] and source in e.get('source_text','') for e in evidence):raise ValueError('unverified evidence '+fid)
        row['json_path_prefixes']=[[expected_key]];row['suggested_targets_vi']=list(dict.fromkeys([*(row.get('suggested_targets_vi') or []),target]))
    for tid,did,source,target,rulescope,basis in RULES:
        upsert(data['ui_community_terms']['terms'],dict(id=tid,category='system',source_aliases=[source],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**rulescope),'id')
        upsert(data['terminology_reviews']['decisions'],dict(decision_id=did,source_zh_cn=source,action='lock',target_vi=target,kind='system_label',category='system',note=basis,**rulescope),'decision_id')
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for name,p in paths.items():p.write_text(json.dumps(data[name],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_team_history_mecha_changed='+str(harden()).lower())
