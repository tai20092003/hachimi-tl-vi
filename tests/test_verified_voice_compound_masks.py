from pathlib import Path
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
ROOT=Path(__file__).resolve().parents[1]

def test_four_actual_sports_deadline_and_office_voices_keep_natural_language():
    g=TranslationQualityGuard(ROOT/'glossary')
    pairs=(
      (['1013','10002'],'下次要不要一起去看运动比赛？\r\n前提是你不介意\r\n看到我激动的模样就是了……','Lần sau có muốn cùng tôi đi xem thi đấu thể thao không?\r\nMiễn là Trainer không ngại\r\nnhìn thấy dáng vẻ phấn khích của tôi…'),
      (['1013','91004'],'昨天开电视的时候\r\n正好在转播体育赛事……！\r\n咳，没事，请当我什么都没说。','Hôm qua khi tôi bật TV,\r\nvừa hay đang phát sóng một trận thi đấu thể thao…!\r\nKhụ, không có gì, xin hãy coi như tôi chưa nói gì cả.'),
      (['1012','400006'],'時期的に追い込みかける子が増えて\r\nくるし、握りメシでもこさえるか。\r\n…さ、もうひと踏ん張りといこう！','Đến thời điểm này thì số đứa phải tăng tốc luyện tập\r\ncũng nhiều lên, tớ làm vài nắm cơm nhé.\r\n… Nào, cố thêm chút nữa thôi!'),
      (['1018','91009'],'在晨会开始前，要先准备好昨天的\r\n会议记录跟申请预算的签名印章……\r\n呼，今天也要努力工作。','Trước khi bắt đầu họp sáng, phải chuẩn bị\r\nbiên bản hôm qua và con dấu ký duyệt xin ngân sách…\r\nPhù, hôm nay cũng phải cố gắng làm việc.'),
    )
    for path,source,target in pairs:
        assert not g.validate(source,target,source_path='character_system_text_dict.json',json_path=path),(path,g.validate(source,target,source_path='character_system_text_dict.json',json_path=path))

def test_real_race_style_and_gacha_still_required_and_separate_occurrences_remain():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='localize_dict.json',json_path=['Test'])
    for src,bad,good in (('比赛','Thi đấu','Cuộc đua'),('追い込み','Bứt tốc','End Closer'),('印章','Con dấu','Stamp')):
        assert g.validate(src,bad,**ctx)
        assert not g.validate(src,good,**ctx)
    for src,bad,good in (('运动比赛 比赛','Thi đấu thể thao','Thi đấu thể thao và Cuộc đua'),('追い込みかける 追い込み','Dốc sức luyện tập','Dốc sức luyện tập và End Closer'),('签名印章 印章','Con dấu ký duyệt','Con dấu ký duyệt và Stamp')):
        assert g.validate(src,bad,**ctx)
        assert not g.validate(src,good,**ctx)
