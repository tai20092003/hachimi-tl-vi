from pathlib import Path
from scripts.harden_verified_voice_running_style_context import VOICE_CASES
from scripts.translation_review_common import community_term_matches,locked_term_matches,load_community_terms,load_locked_terms
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
ROOT=Path(__file__).resolve().parents[1]

def test_only_thirty_exact_pinned_voice_contexts_clear_the_style_term():
    c=load_community_terms(ROOT);l=load_locked_terms(ROOT)
    assert len(VOICE_CASES)==30
    for p,s in VOICE_CASES:
        ctx=dict(source_path="character_system_text_dict.json",json_path=p)
        ids={r["id"] for r in community_term_matches(None,s,"cách chạy",c,**ctx)}|{r["id"] for r in locked_term_matches(s,"cách chạy",l,**ctx)}
        assert not ids.intersection({"style.generic","common.style"})
        ids={r["id"] for r in community_term_matches(None,s+" 选择跑法","cách chạy",c,**ctx)}|{r["id"] for r in locked_term_matches(s+" 选择跑法","cách chạy",l,**ctx)}
        assert "common.style" in ids
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="character_system_text_dict.json",json_path=["1137","20029"])
    s="闭上眼，就会浮现出大量的\r\n画面……呵呵，\r\n今天该展现怎样的跑法呢。"
    t="Chỉ cần nhắm mắt, vô số\r\nkhung hình hiện lên… Hì hì,\r\nhôm nay nên thể hiện cách chạy thế nào nhỉ."
    assert not g.validate(s,t,**ctx)
    assert g.validate("选择跑法","Chọn cách chạy",**ctx)
    assert not g.validate("选择跑法","Chọn Style",**ctx)
    assert g.validate("跑法","Cách chạy",source_path="localize_dict.json",json_path=["Style"])
