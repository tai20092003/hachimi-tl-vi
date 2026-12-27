"""Narrow, source-proven numerical unit equivalences for game localization."""
from __future__ import annotations

import re
import hashlib
from collections import Counter
from decimal import Decimal
from typing import Any

from .verified_mission67_values import CATEGORY67_SINGLE_AMOUNT

# Share the original native extractor verbatim. Unicode \w incorrectly
# hides numbers adjacent to Han characters, e.g. 最多60个.
_NATIVE_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_{])\d+(?:\.\d+)?%?")


def numeric_token_counts(text: str) -> Counter[str]:
    return Counter(_NATIVE_NUMBER_RE.findall(text))


def is_existing_lucky_seven_spark_scope(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> bool:
    return (
        source == "能获得「幸运7号」技能折扣的因子"
        and source_path == "text_data_dict.json"
        and tuple(map(str, json_path or [])) in {
            ("172", "2015601"), ("172", "2015602"), ("172", "2015603")
        }
    )


def existing_lucky_seven_spark_numeric_view(
    source: str, target: str, *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> str:
    # Preserve exactly the three pre-existing native exceptions, not new titles.
    if is_existing_lucky_seven_spark_scope(source, source_path=source_path, json_path=json_path):
        return target.replace("「Lucky Seven」", "「7」", 1)
    return target


_TITLE = "从约15亿年前说你好"
_HISTORICAL_JRA_CLASSES = {
    "1000万下": "Hạng dưới 10 triệu yên",
    "1600万下": "Hạng dưới 16 triệu yên",
}


# Pinned e7776e4 category 190: exactly 433 fan-count and Team Trials
# cumulative-score entries using 万. Every full-source template and allowed
# amount below was independently enumerated from the user source queue.
_MISSION_THRESHOLDS = {
    "育成时粉丝数\\n累计获得{n}万人以上": {50,100,150,200},
    "在团队竞技场中\\n累计得分{n}万以上": {50,100,200,300},
    "育成粉丝数\\n累计获得{n}万人以上\t": {10},
    "在育成中粉丝数\\n累计获得{n}万人以上": {50,100,150,200},
    "团队竞技场得分\\n累计获得{n}万以上": {20,50,100,200,300},
    "在育成中累计获得\\n{n}万人以上的粉丝数": {50,100,150,200},
    "在团队竞技场中累计获得\\n{n}万以上的得分": {50,100,200,300},
    "在养成中累计获得\\n{n}万名以上的粉丝": {50,100,150,200},
    "在队伍竞技场中累计获得\\n{n}万以上的评分": {50,100,200,300},
    "在育成中累计获得\\n{n}万以上粉丝数": {50,100,150,200},
    "在团队竞技场中累计\\n获得{n}万以上分数": {50,100,200,300},
    "在育成中累计获得\\n{n}万以上的粉丝": {50,100,150,200},
    "【追加】粉丝数达到{n}万人以上\\n完成育成": {10},
    "育成粉丝数\\n累计获得{n}万人以上": {50,100,150,200},
}
_MISSION_VALUES = {template.format(n=amount): amount*10000 for template,amounts in _MISSION_THRESHOLDS.items() for amount in amounts}
_MISSION_UNIT_FACTORS = {"nghìn":1000,"ngàn":1000,"vạn":10000,"triệu":1000000,"tỷ":1000000000,"tỉ":1000000000}
_MISSION_AMOUNT = re.compile(r"(?<![0-9.,+\-])([0-9]+(?:[.,][0-9]{1,2})?)\s*(nghìn|ngàn|vạn|triệu|tỷ|tỉ)(?!\w)",re.IGNORECASE)
_MISSION_INTEGER = re.compile(r"(?<![0-9.,+\-])(?:[0-9]{1,3}(?P<sep>[., \u00a0\u202f])[0-9]{3}(?:(?P=sep)[0-9]{3})*|[0-9]+)(?![0-9.,])")


def verified_mission_threshold_value(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> int | None:
    path=tuple(map(str,json_path or []))
    if source_path!="text_data_dict.json" or len(path)!=2:return None
    if path[0]=="190":
        return _MISSION_VALUES.get(source)
    if path[0]=="67":
        record=CATEGORY67_SINGLE_AMOUNT.get(path[1])
        if record is not None and hashlib.sha256(source.encode("utf-8")).hexdigest()==record[0]:
            return record[1]
    return None


def _mission_target_matches_value(target: str, expected: int) -> bool:
    # Vietnamese native magnitude words and integer digit grouping are allowed,
    # never a different magnitude or an additional numeric expression. Reject
    # ambiguous 3-digit fractional units (2.000 triệu), signed or extra values.
    units=list(_MISSION_AMOUNT.finditer(target))
    if units:
        if len(units)!=1:return False
        match=units[0]
        value=Decimal(match.group(1).replace(",", "."))*_MISSION_UNIT_FACTORS[match.group(2).casefold()]
    else:
        integers=list(_MISSION_INTEGER.finditer(target))
        if len(integers)!=1:return False
        match=integers[0]
        value=int(re.sub(r"[^0-9]","",match.group(0)))
    # A plain grouped integer may not be followed by a magnitude word
    # (2.000.000 triệu is not two million); also reject doubled units.
    if re.match(r"\s*(nghìn|ngàn|vạn|triệu|tỷ|tỉ)(?!\w)",target[match.end():],re.IGNORECASE):return False
    if re.search(r"[+\-]\s*$",target[:match.start()]):return False
    if re.search(r"\d",target[:match.start()]+target[match.end():]):return False
    return value==expected


# Exact e7776e4 standalone named Skill IDs. The previously reviewed titles
# intentionally localize Japanese number words / unit magnitude into digits.
# Never accept this equivalence for another source, key or a different target.
_VERIFIED_NUMERIC_SKILL_TITLES = {
    "201561": ("豪运7号", "Super Lucky Seven"),
    "201562": ("幸运7号", "Lucky Seven"),
    "201411": ("百万马力", "1.000.000 mã lực"),
    "201412": ("十万马力", "100.000 mã lực"),
    "103502111": ("千万马力！！！", "10.000.000 mã lực!!!"),
    "105003111": ("零延迟", "Độ trễ bằng 0"),
    "106601111": ("输出1000万%！！", "Công suất 10.000.000%!!"),
}


# Publisher's Global brand LOVE☆4EVER uses 4 as "for", not a quantity.
# Exact pinned full-name/title pair only; no new digit in other strings.
_VERIFIED_NUMERIC_COSTUME_TITLES = {
    ("4", "104601"): ("[绝对☆LOVE]醒目飞鹰", "[LOVE☆4EVER] Smart Falcon"),
    ("5", "104601"): ("[绝对☆LOVE]", "[LOVE☆4EVER]"),
}


# Exact white 201412 Spark/factor title family only; the gold 201411
# and unrelated category65 source with 百万马力 must not share this scope.
_HORSEPOWER_FACTOR_KEYS = {"2014101", "2014102", "2014103"}

_LUCKY_SEVEN_FACTOR_KEYS = {"2015601", "2015602", "2015603"}


def _verified_horsepower_spark_scope(source: str, source_path: str | None, json_path: list[Any] | None) -> bool:
    path = tuple(map(str, json_path or []))
    return (source_path == "text_data_dict.json" and len(path) == 2
        and path[0] == "172" and path[1] in _HORSEPOWER_FACTOR_KEYS
        and source == "能获得「十万马力」技能折扣的因子")


def _verified_horsepower_spark_target(target: str) -> bool:
    # Only the verified quoted Skill number may introduce digits; reject
    # incorrect magnitude, a second title, or any additional numeric token.
    matches = list(re.finditer(r"「([^」]*)」", target))
    if len(matches) != 1 or matches[0].group(1).strip().casefold() != "100.000 mã lực":
        return False
    match=matches[0]
    return not re.search(r"\d", target[:match.start()] + target[match.end():])


def _verified_skill_title_target(source: str, source_path: str | None, json_path: list[Any] | None) -> str | None:
    path = tuple(map(str, json_path or []))
    if source_path != "text_data_dict.json" or len(path) != 2:
        return None
    if path[0] == "147" and path[1] in _HORSEPOWER_FACTOR_KEYS and source == "十万马力":
        return "100.000 mã lực"
    if path[0] == "147" and path[1] in _LUCKY_SEVEN_FACTOR_KEYS and source == "幸运7号":
        return "Lucky Seven"
    costume = _VERIFIED_NUMERIC_COSTUME_TITLES.get(path)
    if costume is not None and source == costume[0]:
        return costume[1]
    if path[0] != "47":
        return None
    row = _VERIFIED_NUMERIC_SKILL_TITLES.get(path[1])
    return row[1] if row is not None and source == row[0] else None


def is_verified_unit_scope(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> bool:
    return _verified_skill_title_target(source, source_path, json_path) is not None or _verified_horsepower_spark_scope(source, source_path, json_path) or verified_mission_threshold_value(source, source_path=source_path, json_path=json_path) is not None or (
        source_path == "localize_dict.json" and source in _HISTORICAL_JRA_CLASSES
    ) or (
        source == _TITLE and source_path == "text_data_dict.json"
        and tuple(map(str, json_path or [])) == ("181", "501007703")
    )


def verified_unit_equivalence(
    source: str, target: str, *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> bool:
    """Accept only the declared semantic magnitude, not arbitrary digit loss.

    亿 = 100,000,000; the pinned 15亿 years are 1.5 billion years.
    万 = 10,000; the verified historical JRA class amounts are yen.
    """
    title_target = _verified_skill_title_target(source, source_path, json_path)
    if title_target is not None:
        return target.strip().casefold() == title_target.casefold()
    if _verified_horsepower_spark_scope(source, source_path, json_path):
        return _verified_horsepower_spark_target(target)
    mission_value=verified_mission_threshold_value(source, source_path=source_path, json_path=json_path)
    if mission_value is not None:
        return _mission_target_matches_value(target, mission_value)
    if source_path == "localize_dict.json" and source in _HISTORICAL_JRA_CLASSES:
        return target.strip().casefold() == _HISTORICAL_JRA_CLASSES[source].casefold()
    if source != _TITLE or source_path != "text_data_dict.json":
        return False
    if tuple(map(str, json_path or [])) != ("181", "501007703"):
        return False
    # Accept a Vietnamese decimal comma (or decimal point) for this one field.
    # Removing the verified expression must leave *no* additional digit tokens.
    matches = list(re.finditer(r"(?<![\d.,])1[,.]5\s+t[ỷỉ]\s+năm\b", target, re.IGNORECASE))
    if len(matches) != 1:
        return False
    match = matches[0]
    return not re.search(r"\d", target[:match.start()] + target[match.end():])
