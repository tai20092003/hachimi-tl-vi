from hashlib import sha256
from pathlib import Path

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.aggregate_parallel_results import structural_qa

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = "text_data_dict.json"
BIKO_CONDITIONS = [
    ("27", "困难", "短距离", "4", "khó khăn", "Sprint",
     "47c22e6cb4c63e5208a69759c73f35fdea63e4dbb0a9429abfd09cc052de3385"),
    ("28", "激战", "短距离", "7", "những trận chiến khốc liệt", "Sprint",
     "4c06bebc99b20479725fc82fd1cbebf962a7ffcc4022eea754053a1095f2d23a"),
    ("29", "困难", "英里", "4", "khó khăn", "Mile",
     "fd47fca4546a6e45946bd7f2c5da38846feb83b6f7d3d12525180d3531f852c5"),
    ("30", "激战", "英里", "7", "những trận chiến khốc liệt", "Mile",
     "ccea8e6d2cee80b14bce291e659975a0f5eee547cc27cc8e02ee897b75ce18db"),
]


def test_biko_exact_condition_reward_is_narrative_and_preserves_race_requirements():
    guard = TranslationQualityGuard(ROOT / "glossary")
    for key, difficulty, distance, wins, vi_difficulty, vi_distance, fingerprint in BIKO_CONDITIONS:
        path = ["143", key]
        source = (f"克服{difficulty}获得{distance}重赏比赛{wins}胜以上的话" + (chr(92) + "n")
                  + "能够与结下誓言的少女再会，获得力量")
        target = (f"Nếu vượt qua {vi_difficulty} và giành từ {wins} chiến thắng trở lên ở các cuộc đua graded "
                  f"{vi_distance}" + (chr(92) + "n")
                  + "Có thể gặp lại cô gái đã cùng lập lời thề và được tiếp thêm sức mạnh")
        assert sha256(source.encode("utf8")).hexdigest() == fingerprint
        assert structural_qa(source, target, source_path=SOURCE_PATH, json_path=path)["passed"]
        args = dict(key="143", source_path=SOURCE_PATH, json_path=path)
        assert not guard.validate(source, target, **args)
        assert "numeric_token_mismatch" in guard.validate(source, target.replace(wins, "5", 1), **args)
        assert "community_required:race.graded" in guard.validate(source, target.replace("graded ", ""), **args)
        for term in ("stat.power", "common.stat.power"):
            assert verified_item_alias_spans(source, term, source_path=SOURCE_PATH, json_path=path) == ("获得力量",)
            assert not verified_item_alias_spans(source + "。", term, source_path=SOURCE_PATH, json_path=path)
            assert not verified_item_alias_spans(source, term, source_path="localize_dict.json", json_path=path)
            assert not verified_item_alias_spans(source, term, source_path=SOURCE_PATH, json_path=["143", "0"])
