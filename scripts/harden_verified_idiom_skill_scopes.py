from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def scope(keys,mode):
    return dict(source_paths=['text_data_dict.json'],json_path_prefixes=keys,match_mode=mode,invalidation_scope='item')

RULES=(
    # Pinned e7776e4: 48 occurrences of 堂堂正正 (正々堂々), only this one named Skill.
    ('skill.203421','parallel.ctx-67f8551f77807292-v1.term-0027.15','Đường đường chính chính','堂堂正正',scope([['47','203421']],'exact')),
    # 35 occurrences of 精进 (精進), 7 actual named title/factor keys.
    ('reviewed.skill_name.2d7d3e7cf994','parallel.ctx-67f8551f77807292-v1.term-0071.17','Rèn luyện không ngừng','精进',scope([['47','203612']]+[[c,'203610'+str(i)] for c in ('147','172') for i in range(1,4)],'contains')),
    # 23 occurrences of 至高无上 (至上であれ), 8 named title/factor keys.
    ('reviewed.skill_name.129dce8a1fe3','audit.finding.skill-supreme-be','Hãy Là Tối Thượng','至高无上',scope([['47','100851'],['47','900851']]+[[c,'1085010'+str(i)] for c in ('147','172') for i in range(1,4)],'contains')),
)

def harden(root:Path=ROOT):
    changed=False
    for name,rows,key,idx in (('term_registry','terms','id',0),('terminology_reviews','decisions','decision_id',1)):
        p=root/'glossary'/(name+'.json');data=json.loads(p.read_bytes());before=json.dumps(data,ensure_ascii=False,sort_keys=True)
        for rule in RULES:
            row=next(r for r in data[rows] if r.get(key)==rule[idx])
            if row.get('target_vi')!=rule[2]:raise ValueError('unexpected idiom canonical target')
            row.update(rule[4])
        if before!=json.dumps(data,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n');changed=True
    return changed

if __name__=='__main__':print('verified_idiom_skill_scopes_changed='+str(harden()).lower())
