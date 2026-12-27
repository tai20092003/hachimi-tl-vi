from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# All thirty current pinned character-system utterances were manually inspected:
# they refer narratively to how a character runs, never a selected UI category
# label. Keep the thirty exact source strings as evidence/masks, not a broad
# exception for 跑法 or character-system dialogue. A separate Style mention is
# still checked, as is every other source phrase and the gameplay UI.
VOICE_CASES=[
    (['1008', '20030'], '状态还不错，\r\n照平时的跑法应该就能轻松取胜。'),
    (['1009', '20024'], '无可挑剔的绝佳状态！\r\n好好看着吧，我最棒的跑法！'),
    (['1009', '20034'], '我可不能说泄气话啊。\r\n我只会贯彻我的跑法。\r\n仅此而已。'),
    (['1011', '20032'], '虽然状态多少有些糟糕，\r\n但也应该有着与之相应的跑法。\r\n抱着“背水一战”般的觉悟，我出发了。'),
    (['1013', '70009'], '让你看看我独具一格的跑法。'),
    (['1013', '71009'], '让你看看我独具一格的跑法。'),
    (['1013', '92015'], '为了接近理想的跑法，\r\n今天也要请你多多指教了。'),
    (['1014', '91007'], '这是全世界都会赞赏的服装……！\r\n再来就只需要配上能取胜的跑法Death！'),
    (['1015', '400006'], '哈──哈哈哈！\r\n看啊，我这个霸王的华丽跑法！\r\n尽管崇拜我吧！'),
    (['1018', '70019'], '展现我「女帝」的跑法！！'),
    (['1018', '71019'], '展现我「女帝」的跑法！！'),
    (['1024', '20025'], '现在的Maya感觉用\r\n任何跑法都能跑第一哦！\r\n好期待赶快开始啊～☆'),
    (['1024', '2034'], 'Maya觉得现在用任何跑法都能跑第一！\r\n好期待赶快开始哦～☆'),
    (['1026', '20037'], '无论可能性有多低，\n都用努力全部覆盖…\n这就是美浦波旁的跑法。'),
    (['1035', '20028'], '状态感觉很好哦！\r\n感觉可以全力用自己的跑法去跑呢！'),
    (['1053', '91003'], '小栗前辈的跑法既自律又耿直……\r\n我想成为她的劲敌，\r\n堂堂正正地与她对决！！'),
    (['1057', '20030'], '今天的跑法\r\n只有今天才跑得出来。\r\n所以可别错过啰。'),
    (['1057', '92005'], '赛道上有许多凹凸不平之处。\r\n我想它至今为止\r\n一定承受过各种跑法吧。'),
    (['1057', '92006'], '就像我有属于自己的跑法一样，\r\n我也想看看那些\r\n只有你才能做到的事情呢。'),
    (['1059', '20030'], '不用你担心，我没事的。\r\n就像平时训练时的那样，\r\n我按照我的跑法来比赛就好了。'),
    (['1061', '81000'], '让你见识一下压倒性的跑法！'),
    (['1062', '30007'], '得好好记住今天的跑法才行！'),
    (['1066', '20007'], '要上啰要上啰～！\r\n大家快被涡轮的跑法吓到吧～！'),
    (['1068', '91024'], '自从入学以后，我的跑法和想法\r\n都改变了不少……但我和小钻\r\n是好朋友这件事，永远不会改变！'),
    (['1083', '20028'], '我必定──会靠这种跑法，\r\n掀起革命。'),
    (['1083', '2033'], '我必定──会靠这种跑法，\r\n掀起革命。'),
    (['1104', '20023'], '心情绝佳！\r\n出发吧，我要让所有人见识到\r\n将赢得今天比赛的王牌跑法！'),
    (['1119', '20004'], '小匠的跑法还是如此凌厉、\r\n却又如此美丽…。呵呵;\r\n我也不能落后呢。'),
    (['1137', '20029'], '闭上眼，就会浮现出大量的\r\n画面……呵呵，\r\n今天该展现怎样的跑法呢。'),
    (['1143', '20003'], '稍微跑了一下，感觉腿脚\n比平时更轻…。今天，我想试试\n各种不同的跑法。'),
]
def harden(root:Path=ROOT):
    changed=False
    for name,term_id in (("term_registry.json","style.generic"),("ui_community_terms.json","common.style")):
        p=root/"glossary"/name;data=json.loads(p.read_bytes());before=json.dumps(data,ensure_ascii=False,sort_keys=True)
        term=next(r for r in data["terms"] if r.get("id")==term_id)
        term["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(term.get("exclude_alias_occurrences_within") or []),*(s for _,s in VOICE_CASES)]))
        if before!=json.dumps(data,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n");changed=True
    return changed

if __name__=="__main__":print("verified_voice_running_style_changed="+str(harden()).lower())
