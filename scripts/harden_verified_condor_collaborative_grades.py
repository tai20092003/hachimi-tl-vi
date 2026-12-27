from __future__ import annotations

"""Exact Condor unique title plus the JRA/NAR crossover graded-race family."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDOR_SOURCE = "神鹰猛击波"
CONDOR_TARGET = "Sóng Mãnh Kích Condor"
CONDOR_KEYS = [["47", "110141"], ["47", "910141"]] + [
    [cat, f"1014020{i}"] for cat in ("147", "172") for i in range(1, 4)
] + [["1014", "40003"], ["1014", "40004"]]
GRADE_BASE = "Cuộc đua graded liên hệ thống"
GRADE_TITLE = "Đua Graded Liên Hệ Thống"
SONG_SOURCE = "逃げ切りっ！Fallin' Love"
SONG_TARGET = "Nigekiri! Fallin' Love"
BELIEF_SOURCE = "信念坚定"
BELIEF_TARGET = "Niềm Tin Kiên Định"
BELIEF_KEYS = [["47","203052"]] + [[cat, f"203050{i}"] for cat in ("147","172") for i in range(1,4)]
GRADE_SOURCE = "交流重赏"
GRADE_KEYS = [["Race9511077"]] + [["48", key] for key in ("109802211", "202251", "202252", "202253", "202254")]
GRADE_VARIANTS = [
    ("202251", "◎", GRADE_TITLE + "◎"),
    ("202252", "○", GRADE_TITLE + "○"),
    ("202253", "×", GRADE_TITLE + "×"),
    ("202254", "之鬼", "Bậc Thầy Đua Graded Liên Hệ Thống"),
]
GRADE_BASIS = (
    "NAR explains that graded dirt races are shared across local and central racing systems "
    "https://www.keiba.go.jp/dirtgraderace/whatisdirtgraderace.html; JRA confirms the "
    "collaborative graded race calendar https://www.jra.go.jp/keiba/program/2026/pdf/bangumi/kouryu.pdf. "
    "Exact Umamusume Japanese Skill IDs 202251–54 are 交流重賞◎/○/× and 交流重賞の鬼. "
    "Keep repo's player-facing graded terminology but distinguish JRA–NAR cross-system racing "
    "from ordinary informal giao lưu. Exact 16 pinned source occurrences, title/factor/description/UI scopes."
)
CONDOR_BASIS = (
    "Cygames expressly lists コンドル猛撃波 as unique and inherited skill title "
    "https://umamusume.jp/news/detail?id=3413; exact Skill ID 110141 "
    "https://umamusu.wiki/Game:Skills/110141. Condor is the bird-themed named attack, "
    "not the complete character name El Condor Pasa. Preserve character recognition outside "
    "that title, including the separate speaker reference in activation 1014/40004."
)


def _upsert(rows, row, key):
    existing = next((r for r in rows if r.get(key) == row[key]), None)
    if existing is None:
        rows.append(row)
    else:
        existing.update(row)


def _mask(row, source=CONDOR_SOURCE):
    row["exclude_alias_occurrences_within"] = list(dict.fromkeys([
        *(row.get("exclude_alias_occurrences_within") or []), source]))


def harden(root: Path = ROOT):
    names = ("term_registry", "ui_community_terms", "terminology_reviews", "characters")
    paths = {name: root / "glossary" / f"{name}.json" for name in names}
    data = {name: json.loads(path.read_bytes()) for name, path in paths.items()}
    before = json.dumps(data, ensure_ascii=False, sort_keys=True)
    terms = data["term_registry"]["terms"]
    community = data["ui_community_terms"]["terms"]
    decisions = data["terminology_reviews"]["decisions"]

    def lock(id, source, jp, target, keys, basis, *, category="skill_name", paths=("text_data_dict.json",), exact=True):
        scope = dict(source_paths=list(paths), json_path_prefixes=keys,
                     match_mode="exact" if exact else "contains", invalidation_scope="item")
        _upsert(community, dict(id=id, category=category, source_aliases=[source], preferred=target,
                               compact=[], accepted=[target], forbidden=[], require_accepted=True,
                               basis=basis, **scope), "id")
        _upsert(decisions, dict(decision_id="audit.finding." + id, source_zh_cn=source,
                               ja=[jp], action="lock", target_vi=target, kind=category,
                               category=category, note=basis, **scope), "decision_id")

    if not any(d.get("source_zh_cn") == CONDOR_SOURCE and d.get("action") == "defer" for d in decisions):
        raise ValueError("missing historical Condor defer")
    condor = next(t for t in terms if t.get("id") == "character.el_condor_pasa")
    _mask(condor)
    decision = next(d for d in decisions if d.get("decision_id") == condor["review"]["decision_id"])
    decision["exclude_alias_occurrences_within"] = list(condor["exclude_alias_occurrences_within"])
    _mask(data["characters"]["characters"]["1014"])
    lock("skill.condor_mougekiha", CONDOR_SOURCE, "コンドル猛撃波", CONDOR_TARGET,
         CONDOR_KEYS, CONDOR_BASIS, paths=("text_data_dict.json","character_system_text_dict.json"), exact=False)

    # The exact base Skill is a conviction, not Believe's proper name.
    # Existing factor names already use the faithful Vietnamese phrase.
    if not any(d.get("source_zh_cn") == BELIEF_SOURCE and d.get("action") == "defer" for d in decisions):
        raise ValueError("missing historical conviction Skill defer")
    _mask(data["characters"]["characters"]["1095"], BELIEF_SOURCE)
    lock("skill.unwavering_conviction.203052", BELIEF_SOURCE, "揺るがぬ信念", BELIEF_TARGET,
         BELIEF_KEYS,
         "Exact Skill 203052 https://umamusu.wiki/Game:Skills/203052; Cygames confirms 揺るがぬ信念 "
         "https://umamusume.jp/news/detail?id=3413. Existing three factor names use Niềm tin kiên định; "
         "retain that natural Vietnamese title and scope mask to all seven pinned Skill/factor keys. "
         "The generic conviction noun does not identify the character Believe.", exact=False)

    # Publisher's track metadata only (no audio/lyrics) verifies the title:
    # https://umamusume.lantis.jp/discography/ミニアルバム/
    # All three pinned occurrences are music-title slots (16/1046,
    # 209/40009, 210/1046), not a selected Front Runner strategy.
    song = next(t for t in terms if t.get("id") == "reviewed.proper_name.1087da1706a2")
    if song.get("target_vi") != SONG_TARGET:
        raise ValueError("unexpected reviewed song name")
    style = next(t for t in community if t.get("id") == "common.style.front_runner")
    style["exclude_alias_occurrences_within"] = list(dict.fromkeys([
        *(style.get("exclude_alias_occurrences_within") or []), SONG_SOURCE]))

    lock("race.collaborative_graded", GRADE_SOURCE, "交流重賞", GRADE_BASE,
         GRADE_KEYS, GRADE_BASIS, category="race_grade", paths=("localize_dict.json","text_data_dict.json"), exact=False)
    for key, suffix, target in GRADE_VARIANTS:
        source = GRADE_SOURCE + suffix
        if not any(d.get("source_zh_cn") == source and d.get("action") == "defer" for d in decisions):
            raise ValueError(f"missing historical grade defer {key}")
        keys = [["47", key]]
        if suffix == "○":
            keys.extend([[cat, f"202250{i}"] for cat in ("147","172") for i in range(1,4)])
        jp = "交流重賞" + ("の鬼" if suffix == "之鬼" else suffix)
        lock(f"skill.collaborative_graded.{key}", source, jp, target, keys,
             GRADE_BASIS + f" Numeric Skill reference https://umamusu.wiki/Game:Skills/{key}.",
             exact=suffix != "○")

    if before == json.dumps(data, ensure_ascii=False, sort_keys=True):
        return False
    for name, path in paths.items():
        path.write_text(json.dumps(data[name], ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
    return True


if __name__ == "__main__":
    print("verified_condor_collaborative_grades_changed=" + str(harden()).lower())
