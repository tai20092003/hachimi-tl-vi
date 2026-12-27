from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE='将先使用免费宝石\n按购买顺序使用付费宝石'


def harden(root:Path=ROOT):
    p=root/'glossary/source_bridge_terms.json';data=json.loads(p.read_bytes());before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    # Pinned e7776e4: precisely one localize source has both canonical
    # free/paid aliases, Shop0136 (consumption ordering). Require BOTH forms
    # via two exact complete-source rules; only this exact statement may
    # contain both. A future duplicate of the same complete source is equally
    # subject to both requirements. All other UI keeps inverse forbiddance.
    terms=data['terms']
    for kind in ('free','paid'):
        term=next(r for r in terms if r.get('id')=='currency.jewel.'+kind)
        if term.get('source_paths')!=['localize_dict.json'] or not term.get('accepted') or not term.get('forbidden'):
            raise ValueError('unexpected Jewel rule scope')
        term['exclude_source_exact']=list(dict.fromkeys([*(term.get('exclude_source_exact') or []),SOURCE]))
        scoped=dict(id='currency.jewel.'+kind+'.shop0136_coexistence',ja=term.get('ja',[]),zh_cn=[SOURCE],preferred=term['preferred'],accepted=term['accepted'],forbidden=[],require_accepted=True,source_paths=['localize_dict.json'],match_mode='exact',note='Verified exact Shop0136 source requires both free and paid Jewel identities. This same complete source must retain both terms, without cross-forbidding the other required concept.')
        prev=next((r for r in terms if r.get('id')==scoped['id']),None)
        if prev is None:terms.append(scoped)
        else:prev.update(scoped)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n');return True

if __name__=='__main__':print('verified_jewel_coexistence_changed='+str(harden()).lower())
