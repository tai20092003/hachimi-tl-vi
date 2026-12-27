"""Migrate exactly 13 prior Japanese-script Skill locks after owner approval.

Run first in the reviewed replay, before any terminology compiler. The
legacy hardeners now emit the same policy, and all existing locked IDs are
preserved. No localized data or source files are edited.
"""
from __future__ import annotations
import json
from pathlib import Path
try:
    from scripts.owner_jp_skill_titles import TITLES, apply_owner_policy
except ModuleNotFoundError:
    from owner_jp_skill_titles import TITLES, apply_owner_policy

ROOT=Path(__file__).resolve().parents[1]


def harden(root:Path=ROOT):
    names=('canonical_findings','term_registry','terminology_reviews','ui_community_terms')
    paths={n:root/'glossary'/f'{n}.json' for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    findings=data['canonical_findings']['findings'];registry=data['term_registry']['terms'];decisions=data['terminology_reviews']['decisions'];community=data['ui_community_terms']['terms']
    for row in TITLES:
        term=next(r for r in registry if r.get('id')==row.registry)
        dec=next(r for r in decisions if r.get('decision_id')==row.decision)
        assert term.get('locked') and term.get('review',{}).get('decision_id')==row.decision
        assert term.get('target_vi') in (row.jp,row.vi) and term.get('zh_cn',[])[0]==row.source and set(term['zh_cn'])<=set(row.sources)
        assert dec.get('action')=='lock' and dec.get('target_vi') in (row.jp,row.vi)
        rule=next((r for r in community if r.get('id')==row.community),None)
        if rule is None:
            assert row.source=='花开世界'
            rule=dict(id=row.community,category='skill_name',source_aliases=[row.source],preferred=row.jp,compact=[],accepted=[row.jp],forbidden=[],require_accepted=True)
            community.append(rule)
        rr,dd=apply_owner_policy(row.source,rule,dec)
        rule.update(rr);dec.update(dd)
        term.update(dict(target_vi=row.vi,zh_cn=row.sources,ja=[row.jp],note=row.basis,**row.scope))
        for fid in row.findings:
            f=next(r for r in findings if r.get('finding_id')==fid)
            assert f.get('source_zh_cn') in row.sources and f.get('source_paths')==['text_data_dict.json'],fid
            evidence=f.get('evidence') or []
            assert evidence and all(e.get('source_path')=='text_data_dict.json' and e.get('json_path') in row.keys and any(a in e.get('source_text','') for a in row.sources) for e in evidence),fid
            f['json_path_prefixes']=list(dict.fromkeys(tuple(e['json_path']) for e in evidence))
            f['json_path_prefixes']=[list(k) for k in f['json_path_prefixes']]
            f['suggested_targets_vi']=list(dict.fromkeys([*(f.get('suggested_targets_vi') or []),row.vi]))
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True


if __name__=='__main__':print('verified_owner_jp_skill_titles_changed='+str(harden()).lower())
