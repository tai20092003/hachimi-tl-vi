from __future__ import annotations
import json
from pathlib import Path
try:
    from scripts.harden_verified_variant_skill_titles import prefixes,upsert
except ModuleNotFoundError:
    from harden_verified_variant_skill_titles import prefixes,upsert
ROOT=Path(__file__).resolve().parents[1]

# e7776e4 confirmed 88 exact source keys: 2 skill title + 3 Spark title +
# 3 Spark description per ID. Cygames https://umamusume.jp/news/detail?id=3413
# confirms titles marked official; exact IDs and JP-only names corroborated
# by the cited game data. Never infer an official Global name from JP-only data.
# Each entry: finding IDs, desc/factor/title aliases, JP, VI, skill/factor IDs,
# exact two title keys, editorial rationale.
SKILLS=(
 (('cf-6e9ce1ab478d60de',),'照亮一切的是我的火焰','照亮我的是我的火炎','照亮一切的是我的火焰','照らすのはわたしの焔','Chính Ngọn Lửa Của Tôi Soi Sáng','100921','109201',('100921','900921'),'Official title emphasizes the speaker’s own flame as the source of illumination; avoid adding “everything” or reflexive object from divergent Chinese variants.'),
 (('cf-7997ce8ec3a6a1ee',),'闪亮跑道','闪亮跑道','闪亮跑道','Shining Runway','Shining Runway','100821','108201',('100821','900821'),'Official JP Latin title, preserve fashion catwalk / racing runway wordplay; https://umamusume.jp/character/northflight?name=northflight .'),
 (('cf-7d3dd98e9de7cfd9',),'唯吾霸道 横扫六合','唯吾霸道,横扫六合','唯吾霸道、横扫六合','我が覇道、阻むものなし','Đường Bá Nghiệp, Không Gì Ngăn Nổi','101151','111501',('101151','901151'),'Verified JP Skill https://umamusu.wiki/Game:Skills/101151 ; retain unimpeded personal path of conquest, not added Chinese sweep across six directions.'),
 (('cf-801821db64cd0875','cf-a2a014d80b61dd7d'),'理运开天龙飞翔','理运开天龙飞翔','理运开天龙飞翔','理運開かりて翔る','Khai Vận, Vút Bay','100981','109801',('100981','900981'),'Official JP opening fortune and soaring; Global title Luck Runs My Way. Copano Rickey’s Feng Shui motif https://umamusume.jp/character/copanorickey ; do not invent dragon or heavens.'),
 (('cf-81d72eee03d183ff',),'夕凪的疗愈记忆','夕凪的疗愈记忆','夕凪的疗愈记忆','夕凪のリトリート・メモリー','Ký Ức Thảnh Thơi Chiều Lặng Gió','120741','107403',('120741','920741'),'Exact JP Skill https://umamusu.wiki/Game:Skills/120741 ; preserve retreat memory and evening wind lull, matching Mejiro Bright’s calm pace https://umamusume.jp/character/mejirobright/ .'),
 (('cf-a579e49e778b2d68',),'飞吧☆泡泡贝壳','飞吧☆泡泡贝壳','飞吧☆泡泡贝壳','とびだせ☆ポッピングシェル','Bật Tung☆Vỏ Sò','110991','109902',('110991','910991'),'Official title with energetic popping-shell jump and star, playful audio-visual word choice without arbitrary Chinese bubble.'),
 (('cf-b816f2fd7ee7d488','cf-f9d70cdd9785e696'),'情不自禁的绯色百合','情不自禁的绯色百合','情不自禁的绯色百合','スカーレットリリィの高揚','Hưng Phấn Của Bách Hợp Đỏ','100971','109701',('100971','900971'),'Official Scarlet Lily elation; preserves flower and racing exhilaration, not Chinese romantic loss of control. https://umamusume.jp/character/stillinlove/ .'),
 (('cf-d848f62b56d43541',),'消融在爱中吧','消融在爱中吧','消融在爱中吧','愛と熔けよただ熔けよ','Tan Cùng Ái Tình, Cứ Tan Đi','100861','108601',('100861','900861'),'Official original Mejiro Ramonu title, repeated molten imperative, devoted racing imagery; distinct wedding variant. https://umamusume.jp/character/mejiroramonu/ .'),
 (('cf-e0a2fc58254707e4',),'至死不渝的爱','至死不渝的爱','至死不渝的爱','解けぬ結い目','解けぬ結い目','110861','108602',('110861','910861'),'Official wedding title, preserve existing reviewed exact JP lock and extend to the two title and three Spark-name IDs, not relocalize established lock.'),
 (('cf-e2203a4dbba6d694',),'璀璨华丽的箭线','熠熠华丽的箭线','璀璨华丽的箭线','煌めき華やぐアローライン','Arrow Line rực rỡ','110821','108202',('110821','910821'),'Exact JP Skill https://umamusu.wiki/Game:Skills/110821 ; preserve existing reviewed Arrow Line rực rỡ and exact radiant arrow-line/catwalk identity, distinct from original Shining Runway.'),
 (('cf-e3c355426a55e7f9',),'海风的赠礼','海风的赠礼','海风的赠礼','潮風のGeschenk','Món Quà Của Gió Biển','120371','103703',('120371','920371'),'Exact JP Skill https://umamusu.wiki/Game:Skills/120371 ; German Geschenk means gift; retain coastal breeze and gift image, no invented setting.'),
)

def harden(root:Path=ROOT):
    names=('canonical_findings','term_registry','terminology_reviews','ui_community_terms','source_bridge_terms');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    findings=data['canonical_findings']['findings'];terms=data['ui_community_terms']['terms'];decisions=data['terminology_reviews']['decisions']
    for fids,desc,fac,title,ja,target,skill,factor,keys,note in SKILLS:
        keys_scope=prefixes(factor,keys);aliases=list(dict.fromkeys([desc,fac,title]));rule_scope=dict(source_paths=['text_data_dict.json'],json_path_prefixes=keys_scope,match_mode='contains',invalidation_scope='item')
        for fid in fids:
            r=next((i for i in findings if i.get('finding_id')==fid and i.get('source_zh_cn') in aliases),None)
            if r is None:raise ValueError(f'missing verified finding {fid}')
            evidence=r.get('evidence') or []
            if not evidence or not all(e.get('source_path')=='text_data_dict.json' and e.get('json_path') in keys_scope and any(a in e.get('source_text','') for a in aliases) for e in evidence):raise ValueError(f'unverified title scope {fid}')
            r['json_path_prefixes']=[list(k) for k in dict.fromkeys(tuple(e['json_path']) for e in evidence)]
            r['suggested_targets_vi']=list(dict.fromkeys([*(r.get('suggested_targets_vi') or []),target]))
        basis=f'JP Skill {skill} {ja}. {note} Verified e7776e4 exact source variants and item keys only.'
        if skill=='110861':
            old=next(r for r in data['term_registry']['terms'] if r.get('id')=='reviewed.proper_name.70e0b5af92f1')
            dec=next(r for r in decisions if r.get('decision_id')==old['review']['decision_id'])
            community=next(r for r in terms if r.get('id')=='proper_name.mejiro_ramonu_tokenu_yuime.skill110861')
            if old['target_vi']!=target or dec['target_vi']!=target or community['preferred']!=target:raise ValueError('unexpected prior wedding title')
            for row in (old,dec,community):row.update(rule_scope)
        elif skill=='110821':
            old=next(r for r in data['term_registry']['terms'] if r.get('id')=='reviewed.skill_name.17a442882a26')
            dec=next(r for r in decisions if r.get('decision_id')==old['review']['decision_id'])
            community=next(r for r in terms if r.get('id')=='skill.north_flight.sparkling_arrow_line')
            if old['target_vi']!=target or dec['target_vi']!=target or community['preferred']!=target:raise ValueError('unexpected prior arrow line title')
            for row in (old,dec,community):row.update(rule_scope)
            old['zh_cn']=list(dict.fromkeys([*old['zh_cn'],*aliases]))
            community['source_aliases']=list(dict.fromkeys([*community['source_aliases'],*aliases]))
            dec['zh_cn_aliases']=list(dict.fromkeys([*(dec.get('zh_cn_aliases') or []),*(a for a in aliases if a!=dec['source_zh_cn'])]))
        else:
            upsert(terms,dict(id='skill.verified_variant.'+skill,category='skill_name',source_aliases=aliases,preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**rule_scope),'id')
            upsert(decisions,dict(decision_id='audit.finding.verified-variant-'+skill,source_zh_cn=desc,zh_cn_aliases=aliases[1:],action='lock',target_vi=target,kind='skill_name',category='skill_name',note=basis,**rule_scope),'decision_id')
    # The Scarlet Lily historical curation risk is generated, not editable
    # evidence. Archive its exact historical record with JP-backed resolution;
    # regenerate via build_source_bridge_risk_registry.py after compiling the lock.
    risk_id='curation.bridge.194d468aaef15a63'
    generated=json.loads((root/'glossary/source_bridge_risks.generated.json').read_bytes())
    old=next((r for r in generated['untrusted_sources'] if r.get('id')==risk_id),None)
    resolved=data['source_bridge_terms'].setdefault('resolved_sources',[])
    if old is not None:
        if old.get('zh_cn_exact')!=['情不自禁的绯色百合'] or old.get('mode')!='defer_until_canonical':raise ValueError('unexpected Scarlet Lily bridge risk')
        record=dict(old);record.update(resolution='canonical_verified',canonical_term_id='skill.verified_variant.100971',canonical_target='Hưng Phấn Của Bách Hợp Đỏ',source_path='text_data_dict.json',json_path_prefixes=prefixes('109701',('100971','900971')),resolution_note='Official JP スカーレットリリィの高揚 and exact IDs verified; retained old curation evidence. Generated registry must be rebuilt after compiling the lock.')
        upsert(resolved,record,'id')
    elif not any(r.get('id')==risk_id and r.get('canonical_target')=='Hưng Phấn Của Bách Hợp Đỏ' for r in resolved):raise ValueError('missing historical Scarlet Lily risk evidence')
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for name,p in paths.items():p.write_text(json.dumps(data[name],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_remaining_variant_titles_changed='+str(harden()).lower())
