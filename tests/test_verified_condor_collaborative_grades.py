from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
from scripts.harden_verified_condor_collaborative_grades import (
    CONDOR_SOURCE, CONDOR_TARGET, GRADE_SOURCE, GRADE_BASE, GRADE_TITLE,
    GRADE_VARIANTS, SONG_SOURCE, SONG_TARGET, BELIEF_SOURCE, BELIEF_TARGET, harden,
)

ROOT = Path(__file__).resolve().parents[1]


def check(guard, source, target, path, category, key):
    ctx = dict(source_path=path, json_path=[category, key] if category else [key])
    gctx = dict(ctx)
    if path == 'localize_dict.json':
        gctx['key'] = key
    assert guard.validate(source, target, **gctx) == [], (category,key)
    assert semantic_guard_flags(source, target, **ctx) == [], (category,key)


def test_all_sixteen_pinned_collaborative_graded_race_contexts():
    g = TranslationQualityGuard(ROOT/'glossary')
    path = 'text_data_dict.json'
    for key,suffix,target in GRADE_VARIANTS:
        check(g,GRADE_SOURCE+suffix,target,path,'47',key)
    for i in range(1,4):
        check(g,'交流重赏○',GRADE_TITLE+'○',path,'147',f'202250{i}')
        check(g,'能获得「交流重赏○」技能折扣的因子',
              'Spark giúp giảm giá Skill 「'+GRADE_TITLE+'○」',path,'172',f'202250{i}')
    check(g,GRADE_SOURCE,GRADE_BASE,'localize_dict.json',None,'Race9511077')
    cases = [
        ('109802211','速度和力量提升\\n若是交流重赏则变为大幅提升＜沙土＞',
         'Tăng Speed và Power\\nNếu là '+GRADE_BASE.lower()+', hiệu quả tăng mạnh＜Dirt＞'),
        ('202251','擅长交流重赏比赛','Giỏi '+GRADE_BASE.lower()),
        ('202252','稍微擅长交流重赏比赛','Khá giỏi '+GRADE_BASE.lower()),
        ('202253','稍微不擅长交流重赏比赛','Hơi kém ở '+GRADE_BASE.lower()),
        ('202254','擅长交流重赏的比赛\\n速度和力量提升','Giỏi '+GRADE_BASE.lower()+'\\nTăng Speed và Power'),
    ]
    for key,source,target in cases:
        check(g,source,target,path,'48',key)
    assert g.validate('交流重赏○','Cuộc đua graded giao lưu○',source_path=path,json_path=['47','202252'])


def test_condor_title_in_ten_exact_contexts_preserves_separate_character_name():
    g = TranslationQualityGuard(ROOT/'glossary')
    path = 'text_data_dict.json'
    for key in ('110141','910141'):
        check(g,CONDOR_SOURCE,CONDOR_TARGET,path,'47',key)
    for i in range(1,4):
        check(g,CONDOR_SOURCE,CONDOR_TARGET,path,'147',f'1014020{i}')
        check(g,'速度上限和根性上限提升 ,\\n能获得「神鹰猛击波」技能折扣的因子',
              'Tăng giới hạn Speed và Guts ,\\nSpark giúp giảm giá Skill 「'+CONDOR_TARGET+'」',path,'172',f'1014020{i}')
    path = 'character_system_text_dict.json'
    check(g,'神鹰猛击波！！',CONDOR_TARGET+'!!',path,'1014','40003')
    source = '呼！神鹰的真本事，敬请欣赏！嚯……兀鹰劈！EI十字斩！último奥义！神鹰猛击波！'
    target = 'Hừ! Xin hãy chiêm ngưỡng thực lực của El Condor Pasa! Hây… Chém Kền Kền! EI Trảm Chữ Thập! Tuyệt Kỹ último! '+CONDOR_TARGET+'!'
    check(g,source,target,path,'1014','40004')
    assert 'character_name_required:1014' in g.validate(
        source,target.replace('El Condor Pasa','Condor'),source_path=path,json_path=['1014','40004'])
    assert 'character_name_required:1014' in g.validate(
        '神鹰','Đại bàng',source_path='text_data_dict.json',json_path=['170','1014'])


def test_three_verified_song_title_slots_do_not_require_race_style():
    g = TranslationQualityGuard(ROOT/'glossary')
    for c,k in [('16','1046'),('209','40009'),('210','1046')]:
        check(g,SONG_SOURCE,SONG_TARGET,'text_data_dict.json',c,k)
    assert 'community_required:common.style.front_runner' in g.validate(
         '逃げ','Chạy trước',source_path='text_data_dict.json',json_path=['5','1'])
    assert not harden(ROOT)


def test_seven_exact_conviction_titles_are_not_character_believe():
    g = TranslationQualityGuard(ROOT/'glossary')
    path = 'text_data_dict.json'
    check(g,BELIEF_SOURCE,BELIEF_TARGET,path,'47','203052')
    for i in range(1,4):
        check(g,BELIEF_SOURCE,'Niềm tin kiên định',path,'147',f'203050{i}')
        check(g,'能获得「信念坚定」技能折扣的因子',
              'Spark giúp giảm giá Skill 「'+BELIEF_TARGET+'」',path,'172',f'203050{i}')
    assert 'character_name_required:1095' in g.validate(
        '信念','Niềm tin',source_path=path,json_path=['170','1095'])
