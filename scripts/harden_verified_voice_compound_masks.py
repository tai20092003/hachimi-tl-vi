from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# Each compound occurs once in the pinned e7776e4 source, the verified
# character voices in keys 1013/10002, 1013/91004, 1012/400006, 1018/91009.
# Mask the occurrence rather than the whole source to retain other genuine
# race/style/Stamp references if a future line includes both concepts.
MASKS={
 'term_registry':('terms','id',{'race.generic':['运动比赛','体育赛事'],'style.oikomi':['追い込みかける'],'reviewed.system_label.6ccd7ac70ee8':['签名印章']}),
 'ui_community_terms':('terms','id',{'common.style.end_closer':['追い込みかける'],'system.gacha_stamp':['签名印章']}),
 'terminology_reviews':('decisions','decision_id',{'audit.finding.gacha-stamp':['签名印章']}),
}

def harden(root:Path=ROOT):
    changed=False
    for name,(key,idkey,rules) in MASKS.items():
        p=root/'glossary'/(name+'.json');data=json.loads(p.read_bytes());before=json.dumps(data,ensure_ascii=False,sort_keys=True)
        for ident,values in rules.items():
            row=next(r for r in data[key] if r.get(idkey)==ident)
            row['exclude_alias_occurrences_within']=list(dict.fromkeys([*(row.get('exclude_alias_occurrences_within') or []),*values]))
        if before!=json.dumps(data,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n');changed=True
    return changed

if __name__=='__main__':print('verified_voice_compound_masks_changed='+str(harden()).lower())
