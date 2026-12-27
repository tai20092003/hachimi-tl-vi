from pathlib import Path
from collections import Counter
import hashlib
import json
import re

from hachimi_tl_vi.numeric_unit_identity import numeric_token_counts
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags

ROOT = Path(__file__).resolve().parents[1]


def _mismatch(guard, source, target, **ctx):
    native = "numeric_token_mismatch" in guard.validate(source, target, **ctx)
    semantic = "numeric_token_mismatch" in semantic_guard_flags(source, target, **ctx)
    assert native == semantic, (source, target, ctx)
    return native


def test_shared_extractor_is_verbatim_native_numeric_rule():
    previous_native = re.compile(r"(?<![A-Za-z0-9_{])\d+(?:\.\d+)?%?")
    samples = ["最多60个","剩余200m","领头4马身以内","消耗10.5%","Lv5 A1 {0} 2",
               "第５次","năm5","ID03 3","16位，至少8位","1・1 15%","3.5","{value2} 12"]
    for sample in samples:
        assert numeric_token_counts(sample) == Counter(previous_native.findall(sample))
    assert numeric_token_counts("最多60个") == Counter(["60"])
    assert numeric_token_counts("Lv5 A1 {0} 2") == Counter(["2"])


def test_cjk_adjacent_gameplay_values_never_disappear_or_change():
    guard = TranslationQualityGuard(ROOT / "glossary")
    for s,t,bad in [
        ("最多60个","Tối đa 60 mục","Tối đa mục"),
        ("剩余200m","Còn 200m","Còn 20m"),
        ("领头4马身以内","Trong vòng 4 thân ngựa sau người dẫn đầu","Trong vòng 5 thân ngựa"),
        ("消耗10.5%","Tiêu hao 10.5%","Tiêu hao 10.5"),
    ]:
        assert not _mismatch(guard,s,t)
        assert _mismatch(guard,s,bad)
        assert _mismatch(guard,s,t+" 7")


def test_all_31_previously_missed_actual_mismatches_are_strict_or_exact_lucky_titles():
    guard = TranslationQualityGuard(ROOT / "glossary")
    manifest = json.loads((ROOT / "tests/fixtures/verified_numeric_missed_mismatches.json").read_bytes())
    rows = manifest["rows"]
    assert manifest["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(rows)==len({r["uid"] for r in rows})==31
    old = re.compile(r"(?<![\w{])\d+(?:\.\d+)?%?")
    newly_verified=0
    for r in rows:
        s,t=r["source_text"],r["current_text"]
        assert hashlib.sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert hashlib.sha256(t.encode()).hexdigest()==r["current_fingerprint"]
        assert Counter(old.findall(s))==Counter(old.findall(t))
        ctx=dict(source_path=r["source_path"],json_path=r["json_path"])
        if (r["source_path"]=="text_data_dict.json"
            and r["json_path"] in [["147","2015601"],["147","2015602"],["147","2015603"]]
            and s=="幸运7号" and t=="Lucky Seven"):
            newly_verified+=1
            assert not _mismatch(guard,s,t,**ctx)
            assert _mismatch(guard,s,t,source_path="text_data_dict.json",json_path=["147","999"])
        else:
            assert _mismatch(guard,s,t,**ctx)
    assert newly_verified==3


def test_existing_unit_scopes_and_three_lucky_seven_sparks_are_preserved():
    guard = TranslationQualityGuard(ROOT / "glossary")
    cases=[
        ("从约15亿年前说你好","Nói lời chào từ khoảng 1,5 tỷ năm trước","Nói lời chào từ khoảng 15 tỷ năm trước",["181","501007703"]),
        ("输出1000万%！！","Công suất 10.000.000%!!","Công suất 1.000.000%!!",["47","106601111"]),
        ("能获得「十万马力」技能折扣的因子","Spark giúp giảm chi phí học Skill 「100.000 mã lực」","Spark giúp giảm chi phí học Skill 「1.000.000 mã lực」",["172","2014101"]),
    ]
    for source,target,wrong,path in cases:
        ctx=dict(source_path="text_data_dict.json",json_path=path)
        assert not _mismatch(guard,source,target,**ctx)
        assert _mismatch(guard,source,wrong,**ctx)
        assert _mismatch(guard,source,target+" 7",**ctx)
    s="能获得「幸运7号」技能折扣的因子";t="Spark giúp giảm chi phí học Skill 「Lucky Seven」"
    for key in ("2015601","2015602","2015603"):
        ctx=dict(source_path="text_data_dict.json",json_path=["172",key])
        assert not _mismatch(guard,s,t,**ctx)
        assert _mismatch(guard,s,t+" 7",**ctx)
        assert _mismatch(guard,s,t.replace("Seven","Saver"),**ctx)
    assert _mismatch(guard,s,t,source_path="text_data_dict.json",json_path=["172","2015611"])
    assert _mismatch(guard,"幸运7号","Lucky Seven",source_path="text_data_dict.json",json_path=["47","999"])
