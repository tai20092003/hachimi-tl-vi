from __future__ import annotations

"""Three exact named titles with false generic race/style/Power matches."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = [
    ("203942", "激动人心的跑法", "シビれる走り", "Bước Chạy Mê Hoặc",
     ["战栗之奔"], [["47","203942"]] + [[c,f"203940{i}"] for c in ("147","172") for i in range(1,4)],
     "Publisher lists シビれる走り at https://umamusume.jp/news/detail?id=3413. "
     "Exact game ID https://umamusu.wiki/Game:Skills/203942. Pinned Spark and alternate factor title 战栗之奔 "
     "share the same Skill; the exhilarating run is the title's motif, not a selected Style."),
    ("300071", "呈现未知的比赛", "未知への走りを見せてくれ", "Cho Ta Thấy Bước Chạy Tới Miền Chưa Biết",
     [], [["47","300071"]],
     "Prior pinned curation already verifies 未知への走りを見せてくれ; exact game ID "
     "https://umamusu.wiki/Game:Skills/300071. The Japanese imperative asks to see the character's run "
     "toward what is unknown, not to show an unknown race. Preserve line-like title."),
    ("412051", "自秘汤涌出的力量", "秘湯より湧くチカラ", "Sức Mạnh Tuôn Trào Từ Suối Nóng Bí Ẩn",
     [], [["47","412051"]],
     "Cygames lists this scenario evolution title at https://umamusume.jp/news/detail?id=3413, "
     "exact game ID https://umamusu.wiki/Game:Skills/412051. Strength welling up from a hidden hot spring "
     "is a literary title, not a raw Power stat label."),
]


def _upsert(rows, row, key):
    prev = next((r for r in rows if r.get(key) == row[key]), None)
    if prev is None:
        rows.append(row)
    else:
        prev.update(row)


def _mask(row, source):
    row["exclude_alias_occurrences_within"] = list(dict.fromkeys([
        *(row.get("exclude_alias_occurrences_within") or []), source]))


def harden(root: Path = ROOT):
    names = ("term_registry", "ui_community_terms", "terminology_reviews")
    paths = {n:root/"glossary"/f"{n}.json" for n in names}
    data = {n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before = json.dumps(data, ensure_ascii=False, sort_keys=True)
    terms = data["term_registry"]["terms"]; community = data["ui_community_terms"]["terms"]
    decisions = data["terminology_reviews"]["decisions"]
    _mask(next(t for t in terms if t.get("id") == "race.generic"), "呈现未知的比赛")
    power = next(t for t in terms if t.get("id") == "stat.power")
    _mask(power, "自秘汤涌出的力量")
    decision = next(d for d in decisions if d.get("decision_id") == "parallel.ctx-67f8551f77807292-v1.term-0238.11")
    decision["exclude_alias_occurrences_within"] = list(power["exclude_alias_occurrences_within"])
    _mask(next(t for t in community if t.get("id") == "common.stat.power"), "自秘汤涌出的力量")
    _mask(next(t for t in community if t.get("id") == "common.style"), "激动人心的跑法")
    _mask(next(t for t in terms if t.get("id") == "style.generic"), "激动人心的跑法")

    for ident, source, jp, target, variants, keys, basis in ROWS:
        if not any(d.get("source_zh_cn") == source and d.get("action") == "defer" for d in decisions):
            raise ValueError(f"missing historical defer {ident}")
        scope = dict(source_paths=["text_data_dict.json"], json_path_prefixes=keys,
                     match_mode="contains" if variants else "exact", invalidation_scope="item")
        _upsert(community, dict(id=f"skill.named_scope.{ident}", category="skill_name",
                               source_aliases=[source,*variants], preferred=target, compact=[],
                               accepted=[target], forbidden=[], require_accepted=True, basis=basis, **scope), "id")
        _upsert(decisions, dict(decision_id=f"audit.finding.named-scope-{ident}",
                               source_zh_cn=source, zh_cn_aliases=variants, ja=[jp], action="lock",
                               target_vi=target, kind="skill_name", category="skill_name", note=basis, **scope),
                "decision_id")
    if before == json.dumps(data, ensure_ascii=False, sort_keys=True):
        return False
    for n,p in paths.items():
        p.write_text(json.dumps(data[n], ensure_ascii=False, indent=2)+"\n", encoding="utf8", newline="\n")
    return True


if __name__ == "__main__":
    print("verified_named_skill_scope_changed=" + str(harden()).lower())
