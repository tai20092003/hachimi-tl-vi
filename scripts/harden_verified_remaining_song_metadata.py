from __future__ import annotations

# Catalog metadata only, from original publisher or record label. Never lyrics,
# audio, melody, recording, or instrumental material.
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# finding, exact pinned category16 key, source, publisher name, Latin identity,
# slug, primary catalog URL. Romanized proper names are not asserted official EN.
SONGS=(
 ('cf-7c8c0e941a72423e','1125','アコガレChallenge Dash!!','アコガレChallenge Dash!!','Akogare Challenge Dash!!','akogare-challenge-dash','https://umamusume.jp/goods/detail?id=aam6g05xv'),
 ('cf-9465edb0748c1dd8','1174','我们的归途','僕らの帰り道','Bokura no Kaerimichi','bokura-no-kaerimichi','https://umamusume.jp/goods/detail?id=q-o9rfznex'),
 ('cf-9828646d8e55cd20','1168','以下为，勅令','以下、勅命','Ika, Chokumei','ika-chokumei','https://umamusume.jp/goods/detail?id=accf2zn1bsm'),
 ('cf-a1df0bac7aab5d7e','1171','拂晓初华','黎明に咲く華','Reimei ni Saku Hana','reimei-ni-saku-hana','https://umamusume.jp/goods/detail/?id=2x16ohihb'),
 ('cf-aa3e7c60f1d417dd','1111','ゼッタイトナリ…！','ゼッタイトナリ…！','Zettai Tonari…!','zettai-tonari','https://umamusume.jp/goods/detail?id=crado0cor'),
 ('cf-b21aeae7f9373e5d','1181','特雷森拉面列传','トレセンラーメン列伝','Tracen Ramen Retsuden','tracen-ramen-retsuden','https://dmg.umamusume.jp/news/detail/?id=3263'),
 ('cf-b2bbd6e415f4c3d1','1118','▷▷▷▶ぶっとび かっとび 全開エンジン！','▷▷▷▶︎ぶっとび かっとび 全開エンジン！','▷▷▷▶ Buttobi Kattobi Zenkai Engine!','buttobi-kattobi-zenkai-engine','https://umamusume.lantis.jp/discography/winning-live-13/'),
 ('cf-d0c0313f2d6bcaa2','1094','O - ロライズ','O - ロライズ','O - Roraizu','o-roraizu','https://umamusume.jp/contents/music/detail?id=s9f9dret7ec8'),
 ('cf-d291abf88b1d6dc6','1103','悠々閑々','悠々閑々','Yuuyuu Kankan','yuuyuu-kankan','https://umamusume.jp/goods/detail?id=leidblib_s'),
 ('cf-e1185b4441b3cfdc','1071','ときめきスクランブル','ときめきスクランブル','Tokimeki Scramble','tokimeki-scramble','https://umamusume.jp/goods/detail?id=86ruvs4utvb'),
 ('cf-e766e23ca8cdc973','1104','手綱と絆','手綱と絆','Tazuna to Kizuna','tazuna-to-kizuna','https://umamusume.jp/goods/detail/?id=3mfjv4627'),
 ('cf-ec6f38c45cfc703a','1120','今日もウララかケセラセラ！','今日もウララかケセラセラ！','Kyou mo Uraraka Que Sera Sera!','kyou-mo-uraraka-que-sera-sera','https://umamusume.jp/goods/detail?id=m12cpyf0k2'),
 ('cf-fd88ae2ea3b1898e','1098','永遠の色彩','永遠の色彩','Eien no Shikisai','eien-no-shikisai','https://umamusume.jp/goods/detail?id=mf_h33roq'),
)

def upsert(rows,row,key):
    old=next((r for r in rows if r.get(key)==row[key]),None)
    if old is None:rows.append(row)
    else:old.update(row)

def harden(root:Path=ROOT):
    names=('canonical_findings','ui_community_terms','terminology_reviews');paths={n:root/'glossary'/(n+'.json') for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()};before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    for fid,key,zh,ja,target,slug,url in SONGS:
        r=next((r for r in data['canonical_findings']['findings'] if r.get('finding_id')==fid and r.get('source_zh_cn')==zh),None)
        if r is None:raise ValueError('missing verified catalog finding '+fid)
        evidence=r.get('evidence') or []
        if not evidence or not all(e.get('source_path')=='text_data_dict.json' and e.get('json_path')==['16',key] and e.get('source_text')==zh for e in evidence):raise ValueError('unverified catalog scope '+fid)
        scope=dict(source_paths=['text_data_dict.json'],json_path_prefixes=[['16',key]],match_mode='exact',invalidation_scope='item')
        r['json_path_prefixes']=[['16',key]];r['match_mode']='exact';r['suggested_targets_vi']=list(dict.fromkeys([*(r.get('suggested_targets_vi') or []),target]))
        basis=f'Official catalog title metadata {ja} at {url}; stable Latin romanization of title identity, not asserted official Global EN. Pinned e7776e4 exact category16/{key} only.'
        upsert(data['ui_community_terms']['terms'],dict(id='song.'+slug.replace('-','_'),category='song',source_aliases=[zh],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),'id')
        upsert(data['terminology_reviews']['decisions'],dict(decision_id='audit.finding.song-'+slug,source_zh_cn=zh,action='lock',target_vi=target,kind='proper_name',category='song',ja=[ja],note=basis,**scope),'decision_id')
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    return True

if __name__=='__main__':print('verified_remaining_song_metadata_changed='+str(harden()).lower())
