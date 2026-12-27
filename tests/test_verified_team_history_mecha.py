from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_team_history_mecha import MECHA,THRESHOLD,RULES
from scripts.canonical_findings import active_findings
ROOT=Path(__file__).resolve().parents[1]


def test_actual_global_team_history_and_record_bonus_exact_ui():
    g=TranslationQualityGuard(ROOT/'glossary')
    for key,s,t,bad in (('TeamBuilding400100','队伍轨迹','Team History','Team Status'),('TeamBuilding408045','队伍轨迹 名册加成','Team History Record Bonus','Team Status - Roster Bonus')):
        ctx=dict(source_path='localize_dict.json',json_path=[key],key=key)
        assert not g.validate(s,t,**ctx),(key,g.validate(s,t,**ctx))
        assert g.validate(s,bad,**ctx)
    ctx=dict(source_path='localize_dict.json',json_path=['TeamBuilding408045'],key='TeamBuilding408045')
    assert g.validate('队伍轨迹 名册加成','Team History',**ctx)


def test_actual_mecha_status_and_remaining_threshold_not_race_distance():
    g=TranslationQualityGuard(ROOT/'glossary')
    for key,s,t,bad in (('SingleModeScenarioMecha194009','反应可靠',MECHA,'Phản ứng đáng tin'),('SingleModeScenarioMecha194077','距反应可靠',THRESHOLD,'Phản ứng cự ly đáng tin cậy')):
        ctx=dict(source_path='localize_dict.json',json_path=[key],key=key)
        assert not g.validate(s,t,**ctx),(key,g.validate(s,t,**ctx))
        assert g.validate(s,bad,**ctx)
    s='UGE中，根据<color=#ff9900>研究进度</color>，结果将发生变化。\\n在「反应可靠」状态下进行UGE，将获得<color=#ff9900>「S评价」</color>，\\n赛马娘将获得显著的成长。\\n而且，评价越高，获得的<color=#ff9900>机械EN</color>就越多，\\n向着获得<color=#ff9900>「S评价」</color>去努力吧！'
    t='Trong UGE, kết quả thay đổi theo <color=#ff9900>tiến độ nghiên cứu</color>.\\nKhi thực hiện UGE ở trạng thái 「Tiến triển vững chắc」, sẽ đạt <color=#ff9900>「Đánh giá S」</color>,\\nMã Nương sẽ tăng trưởng đáng kể.\\nNgoài ra, đánh giá càng cao thì nhận càng nhiều <color=#ff9900>Mecha EN</color>,\\nHãy cố gắng để đạt <color=#ff9900>「Đánh giá S」</color> nhé!'
    ctx=dict(source_path='text_data_dict.json',json_path=['63','264'])
    assert not g.validate(s,t,**ctx),g.validate(s,t,**ctx)
    assert g.validate(s,t.replace(MECHA,'Phản ứng đáng tin'),**ctx)


def test_two_system_findings_resolved_while_unverified_highest_ramen_tier_stays_open():
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());active={r['finding_id'] for r in active_findings(ledger)}
    assert 'cf-b36d40eeba1e350c' not in active and 'cf-6723bdf7d915f74d' not in active
    # This hardener must not manufacture a resolution for the unrelated
    # Ramen highest tier; future independently proven closure is allowed.
    assert all('超盛况' not in row[2] for row in RULES)
