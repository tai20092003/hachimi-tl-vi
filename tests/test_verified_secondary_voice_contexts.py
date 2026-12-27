from pathlib import Path
import json,copy
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_secondary_voice_contexts import SKILLS,BRIGHT_KEYS
from scripts.review_finding_resolution import refresh_review_resolutions
ROOT=Path(__file__).resolve().parents[1]


def test_actual_ordinary_voice_and_profile_compounds_do_not_force_mechanical_terms():
    g=TranslationQualityGuard(ROOT/'glossary')
    pairs=(
 ('1015','40004','宝船出航吧！啊啊！我这个太阳一飞冲天！\r\n新年快乐────！','Thuyền báu ra khơi nào! Ôi! Ta, mặt trời này, lao vút lên trời!\r\nChúc mừng năm mới────!'),
 ('1015','81001','很厉害嘛，\r\n但这只是序曲而已。\r\n接下来才是重头戏！','Khá lắm,\r\nnhưng đây mới chỉ là khúc dạo đầu.\r\nTiếp theo mới là màn chính!'),
 ('1015','91026','当我进行新春公演的练习时，\r\n落叶也沙沙土为我鼓掌喔！\r\n似乎是等不及新年的到来了呢……！','Lúc ta luyện tập cho buổi biểu diễn đầu xuân,\r\nlá rụng cũng xào xạc vỗ tay cho ta đấy!\r\nHình như chúng không chờ nổi năm mới đến nhỉ…!'),
 ('1020','90018','光明同学推荐我穿白色的紧身裤啊～\r\n……那可是相当认真的眼神呐。','Bạn Bright khuyên tôi mặc quần bó trắng đấy～\r\n… Ánh mắt bạn ấy nghiêm túc thật nhỉ.'),
 ('1020','91012','天气变得越来越温暖了～\r\n好想要一直躺在草地上哦——\r\n……最好是一辈子。','Trời càng lúc càng ấm rồi～\r\nChỉ muốn nằm mãi trên bãi cỏ thôi——\r\n… Tốt nhất là cả đời.'),
 ('1042','90010','ンッン～、朝からラッキーね！\r\nこのパールスマイルを目にしたら、\r\n眠気なんて一瞬で吹き飛ぶでしょ？','Ưm ưm～, sáng ra may mắn nhỉ!\r\nChỉ cần thấy nụ cười Pearl này,\r\ncơn buồn ngủ chẳng phải bay hết tức thì sao?'),
 ('1042','91001','多伯邀请我参加目白家茶会。\r\n我手边刚好有些\r\n光明应该会喜欢的茶叶呢♪','Dober mời em dự tiệc trà nhà Mejiro.\r\nEm vừa hay có một ít\r\ntrà mà Bright chắc sẽ thích♪'),
 ('1042','91004','Pappy因为工作get了世上的各种\r\n宝石……但一定没有任何一种宝石\r\n能赢过Mammy跟我吧♪','Pappy nhờ công việc mà có đủ loại\r\nđá quý trên thế giới… nhưng chắc chắn chẳng viên đá quý nào\r\nsánh được với Mammy và em đâu nhỉ♪'),
 ('1042','92007','我就是最高级的花珠珍珠……！\r\n由你亲手打磨完成的最顶级宝石。\r\n呵呵……你要让我更加闪耀喔……？','Em chính là viên ngọc trai Hanadama thượng hạng…!\r\nViên đá quý cao cấp nhất do anh tự tay mài giũa.\r\nHì hì… sẽ làm em tỏa sáng hơn nữa chứ…?'),
 ('1014','90009','……日本的暖桌很危險Death。\r\n进去之后面就出不来了，\r\n就像是跟流沙土狱在搏斗一样……！','… Bàn sưởi kotatsu của Nhật nguy hiểm lắm Death.\r\nChui vào rồi là không chui ra được,\r\ncứ như đang vật lộn với cái bẫy cát lún ấy…!'),
 ('1014','91002','昨天播出的摔跤比赛，\r\n训练员有看吗！？\r\n最后的空中必杀……真是bueno！','Trận đấu vật phát sóng hôm qua,\r\nTrainer có xem không vậy!?\r\nĐòn tất sát trên không cuối cùng… thật là bueno!'),
    )
    for char,key,s,t in pairs:
        ctx=dict(source_path='character_system_text_dict.json',json_path=[char,key])
        assert not g.validate(s,t,**ctx),(char,key,g.validate(s,t,**ctx))
    ctx=dict(source_path='text_data_dict.json',json_path=['144','1021'])
    assert not g.validate('吐槽如闪电一般\\n展现出毅力的大阪少女','Cà khịa nhanh như chớp\\nCô gái Osaka đầy nghị lực',**ctx)


def test_all_15_named_title_factor_keys_and_identifiable_short_names_remain_strict():
    g=TranslationQualityGuard(ROOT/'glossary');n=0
    for _,_,target,alias,scope in SKILLS:
        for path in scope['json_path_prefixes']:
            s=alias if path[0]!='172' else ('可获得「{}」技能灵感的因子' if alias=='序曲' else '能获得「{}」技能折扣的因子').format(alias)
            t=target if path[0]!='172' else ('Spark giúp nhận Skill Hint 「{}」' if alias=='序曲' else 'Spark giúp giảm giá Skill 「{}」').format(target)
            bad='Tên khác' if path[0]!='172' else t.replace(target,'Tên khác')
            ctx=dict(source_path='text_data_dict.json',json_path=path)
            assert not g.validate(s,t,**ctx),(path,g.validate(s,t,**ctx))
            assert g.validate(s,bad,**ctx);n+=1
    assert n==15 and len(BRIGHT_KEYS)==20
    ctx=dict(source_path='character_system_text_dict.json',json_path=['1020','90018'])
    assert g.validate('光明同学','Bạn Ánh sáng',**ctx)
    assert not g.validate('光明同学','Bạn Bright',**ctx)
    assert not g.validate('光明的未来','Tương lai tươi sáng',source_path='text_data_dict.json',json_path=['128','1138'])


def test_mechanical_source_terms_not_weakened_and_separate_compounds_still_required():
    g=TranslationQualityGuard(ROOT/'glossary');ctx=dict(source_path='localize_dict.json',json_path=['Test'])
    for src,bad,target in (('草地','Bãi cỏ','Turf'),('宝石','Đá quý','Jewel'),('マイル','Dặm','Mile'),('沙土','Cát','Dirt'),('比赛','Thi đấu','Cuộc đua'),('毅力','Nghị lực','Guts')):
        assert g.validate(src,bad,**ctx);assert not g.validate(src,target,**ctx)
    for src,bad,target in (('躺在草地上 草地','Nằm trên bãi cỏ','Nằm trên bãi cỏ, Turf'),('最顶级宝石 宝石','Viên đá quý cao cấp','Viên đá quý cao cấp, Jewel'),('パールスマイル マイル','Nụ cười Pearl','Nụ cười Pearl, Mile'),('流沙土狱 沙土','Bẫy cát lún','Bẫy cát lún, Dirt'),('摔跤比赛 比赛','Trận đấu vật','Trận đấu vật, Cuộc đua')):
        assert g.validate(src,bad,**ctx);assert not g.validate(src,target,**ctx)


def test_historical_light_alias_resolutions_require_verified_context_and_actual_character_guard():
    ids={'cf-02b3d25641433cfb','cf-ad89ae9385ba924e','cf-d39cfe606d4c854c','cf-dc9ef1bd0ee0af6d','cf-fa3b4a8c89c84ce6'}
    d=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());rows=[copy.deepcopy(r) for r in d['findings'] if r['finding_id'] in ids]
    assert len(rows)==5
    now=refresh_review_resolutions(ROOT,{'schema_version':1,'findings':rows});assert all(r['canonical_resolution']['layer']=='context_guard' for r in now['findings'])
    new=copy.deepcopy(rows[0]);new['evidence'].append({'source_path':'text_data_dict.json','json_path':['47','203642'],'source_text':'光明','current_text':'Ánh sáng'})
    result=refresh_review_resolutions(ROOT,{'schema_version':1,'findings':[new]});assert result['findings'][0]['canonical_resolution'] is None
