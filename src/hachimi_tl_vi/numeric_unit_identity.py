"""Narrow, source-proven numerical unit equivalences for game localization."""
from __future__ import annotations

import re
import hashlib
from collections import Counter
from decimal import Decimal
from typing import Any

from .verified_mission67_values import CATEGORY67_SINGLE_AMOUNT
from .verified_mission66_values import CATEGORY66_SINGLE_AMOUNT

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


# Exact pinned single-amount hashed labels; no general suffix relaxation.
_VERIFIED_HASHED_SINGLE_AMOUNTS = {
    '256451356929979286': ('8c91643fe88c12d9d1f020531fdd4c543a3c443dee012fd67d666a5601c9fbd9', 1500000),
    '2595747813912394814': ('24e776d6d5d74c30a080256f19a09eff2652d2d506de8b1199be17ee750bb2f4', 100000000),
    '2780187828472423296': ('de77713b66a2b88d9d271d3658987ed50db58781f0f9fd7db9da26529a3d1f36', 200000),
    '2742481109549752851': ('2441a10efdbfe3e4230de25bbfc52d2ca6d55e6362df126f1829a60c83186557', 100000000),
    '2902552492985171363': ('e381c63c176ed3bbb846726ebc767c869a3ff0b4ada8fea8dc5aebd0367ae4fa', 100000000),
    '2903592187826416574': ('4787a188b5e5110d158ca4c60bf3d56dc40388d019678fcd12ca6bd9a3a32566', 100000000),
    '2908096568180181323': ('a2107d3077089be6229377092c69861e065b3bb2673bdb6fd974924dced0b50c', 100000000),
    '2909021343478351371': ('1f58f78284f57766004802d164a97d4cada2b64d54a6dd928dcf524ad5ed9221', 10000000),
    '2919983239326686522': ('e1e62c8819b5face3769ea702f3c3345b5bf6c82b72b0ba549c9082bb5890ef7', 10000000),
    '2930494645931945487': ('f2f568b3a60f6d6c888813eb13548970a8e3bd7ef1ccfbd068ab0d84a56b5b12', 50000000),
    '1007360296055097805': ('94b9f2a786801584eca1b51d116617400f6b2e9c9b0d7c6291583440cbf88bcd', 100000000),
    '10147395717604535348': ('3dcb5bcc953e59ac3fe43b9695941094d6f6f0dd6f84979806ad2a0b1bae1393', 50000000),
    '10246648874759623066': ('7daf0cf85262e6250b07f14943942a1bedd7d2816b4005d42638d4084022410d', 50000000),
    '10260917040162861599': ('666d8406aa5e29c7e3b0eb88587b87d0fc7116da241286bb893ccb15207397e3', 50000000),
    '10263120123450549353': ('ee8c0600fc46805c14da65d479e8ed7d4c0774408607106de3dd8f82d48fb26e', 320000),
    '10448851729012192223': ('ddb616112e2bfc60ca5e975ade9446e59cfe3b57d6dffd14f9e56eaecbb0249d', 10000000),
    '10494210037989848232': ('e8c9f1b1b6a4aa339ee58a4c50ccbea6a549f8d1a157f874fd7af394c208503c', 100000000),
    '10535928298571316864': ('409bb1da7907603b8948b207dfb164cda039437d6b3b382e09614dd1064c4938', 10000000),
    '10633589886562749347': ('79eb9c4ac1a62d24e4b9199dc65d1243caa31a20cb60f5b45eb0188f7d9f6c06', 50000000),
    '10740300759233963806': ('caa8ffb5edf3d0b94288159974768574f51d4012f1a3044ea3721040a1937e1f', 500000),
    '1078967113362713656': ('9bfbcc9e3ddd381806d8deecb523ffe18f77a3b2e2fff5ed8021610fc66c8802', 50000000),
    '10894258285608239603': ('c986de88a8785da5c437a41de5f7ba3c9e04a92915104c68d10e03f4201da577', 10000000),
    '10919074365904386229': ('0bb6dd50487cff2bf9d7f402f82c8fa4eda9d061b77f1d2da5e2caee0ace3d22', 10000000),
    '11041603184394866742': ('7d296dce78040b69263561028eb536fdbf3dc4e844e4667b9e45c1be3d25dbb5', 150000),
    '11067224485487117353': ('6fd7e998d71d138cfe5553ab830bffa628becaa4dd960396249ef749cb5a343e', 100000000),
    '11104007059929227644': ('92a88197145350139508d2ddf1e6add7f59373d95cee260b9645c5a15f33297d', 10000000),
    '11643874785480067844': ('7af967a494c33f94d648690c1d6628e0e0abca5496dbe5024c482d93cfb20cb8', 10000000),
    '11730562119978200974': ('1bb026e5bb708adb46adccb4055c72423c7c55f11fa858892510f57727fdf8a9', 50000000),
}

def verified_mission_threshold_value(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> int | None:
    path=tuple(map(str,json_path or []))
    if source_path=="hashed_dict.json" and len(path)==1:
        record=_VERIFIED_HASHED_SINGLE_AMOUNTS.get(path[0])
        if record is not None and hashlib.sha256(source.encode("utf-8")).hexdigest()==record[0]:
            return record[1]
        return None
    if source_path!="text_data_dict.json" or len(path)!=2:return None
    if path[0]=="190":
        return _MISSION_VALUES.get(source)
    if path[0]=="66":
        record=CATEGORY66_SINGLE_AMOUNT.get(path[1])
        if record is not None and hashlib.sha256(source.encode("utf-8")).hexdigest()==record[0]:
            return record[1]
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


# "Lv100次" is 100 level-ups ("raise vegetable levels 100 times in total"), not
# level 100. The native extractor skips digits glued to "Lv", so a correct target
# that says "100 lần" looked like an invented number.
_VERIFIED_LEVEL_UP_COUNTS = {"在农田中累计提升蔬菜Lv100次": "100"}


# Exact pinned prose that carries one 万/亿 amount. The amount must be written with
# its natural Vietnamese magnitude ("13,8 tỷ", "10 triệu"); every other number
# in the source has to stay as it is.
_VERIFIED_PROSE_AMOUNTS = {
    ("232", "1005"): ("希望能到达──「FTL」的境界。\\n因为我「想探索」138亿光年的彼端。", "13,8 tỷ"),
    ("232", "1008"): ("希望能到达──「FTL」的境界。\\n因为我「想探索」138亿光年的彼端。", "13,8 tỷ"),
    ("66", "730001"): ("在4.5周年纪念活动中，\\n频道订阅人数达到100万", "1 triệu"),
    ("66", "730002"): ("在4.5周年纪念活动中，\\n频道订阅人数达到1000万", "10 triệu"),
    ("66", "730003"): ("在4.5周年纪念活动中，\\n频道订阅人数达到1亿", "100 triệu"),
}


def _verified_prose_amount(source: str, source_path: str | None, json_path: list[Any] | None) -> str | None:
    if source_path != "text_data_dict.json":
        return None
    record = _VERIFIED_PROSE_AMOUNTS.get(tuple(map(str, json_path or [])))
    return record[1] if record is not None and record[0] == source else None


def _prose_amount_matches(source: str, target: str, amount: str) -> bool:
    found = list(re.finditer(rf"(?<![\d.,+\-]){re.escape(amount)}(?!\w)", target))
    if len(found) != 1:
        return False
    rest_source = re.sub(r"\d+[万亿]", "", source)
    rest_target = target[:found[0].start()] + target[found[0].end():]
    return numeric_token_counts(rest_source) == numeric_token_counts(rest_target)


def is_verified_unit_scope(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> bool:
    return _verified_skill_title_target(source, source_path, json_path) is not None or _verified_horsepower_spark_scope(source, source_path, json_path) or verified_mission_threshold_value(source, source_path=source_path, json_path=json_path) is not None or (
        source_path == "localize_dict.json" and source in _HISTORICAL_JRA_CLASSES
    ) or (
        source_path == "text_data_dict.json" and source in _VERIFIED_LEVEL_UP_COUNTS
    ) or _verified_prose_amount(source, source_path, json_path) is not None or (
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
    if source_path == "text_data_dict.json" and source in _VERIFIED_LEVEL_UP_COUNTS:
        return numeric_token_counts(target) == Counter([_VERIFIED_LEVEL_UP_COUNTS[source]]) and "lần" in target
    prose_amount = _verified_prose_amount(source, source_path, json_path)
    if prose_amount is not None:
        return _prose_amount_matches(source, target, prose_amount)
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
