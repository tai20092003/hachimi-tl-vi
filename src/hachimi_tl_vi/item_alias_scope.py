"""Exact source-proven prose alias masks for pinned game descriptions.

Only the exact category/key, complete source SHA and listed term ID permit
masking one verified span. All actual strategy/stat/distance mentions and
all other fields remain strict.
"""
from __future__ import annotations

import hashlib
from typing import Any

_VERIFIED_ITEM_ALIAS_SPANS = {
    ('48', '10071'): ('c4f47551096c00a4eab46568f70391d450f2cdec61f285379fe4021cd894bb7b', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '10091'): ('5159bc7c73dc7243415e3f78030362cfd7827c05ebc38e8b7781df2f7736d226', '成为第一的力量', ('stat.power', 'common.stat.power')),
    ('48', '100071'): ('c4f47551096c00a4eab46568f70391d450f2cdec61f285379fe4021cd894bb7b', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '100091'): ('dc6a8a9846bfb297774ed0a6d0b0fbcda5d2f4493ac18f142f6cd8a7990e86b4', '成为第一的力量', ('stat.power', 'common.stat.power')),
    ('48', '100741'): ('263abe1eba4689a14a074bf3456aecfca854dade66b6db7ce09c8ab5f1cf0952', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '100871'): ('25fbc0bfc7ff19d133c51eec68e328644501ab264ff738149844ce58df806e3e', '跑法让粉丝心中留下深刻印象', ('style.generic', 'common.style')),
    ('48', '110121'): ('9a2cd2db2ab70fff25e7fee70ba77db4b866d940913ead9ab896dc4f267cc51d', '完成三次追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '110191'): ('d56cbb73a99415dd0369a9e1a12f3870e9a74e07db931262846d2828477aa73f', '萌之力量', ('stat.power', 'common.stat.power')),
    ('48', '110371'): ('793d1efdcc27465604a19053ec87af15cf39fedf4075eb044563d4093feb248f', '荣耀化作力量', ('stat.power', 'common.stat.power')),
    ('48', '110571'): ('0f4fe012430f333ef8551c3db43bb4eb6787aea52bcad66748d845c7b4f96097', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '120131'): ('3e8e16183864083b89fb98218bdd94652cffbef9a727fe95288271a0d8598218', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '202471'): ('274c8f29bc0e08fc53b3271c6fc9b29269ba9790a3ac5ff4770f57780ac34c23', '进行追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '202472'): ('b8546e2c8bc1b1f9941fb5eb76760ed78ab0d00aef9eb36a6449627585d555e0', '进行追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '900071'): ('08bd5d6276a049f31f4dbe70425fa1e4dc6e613a3b4a3fc614e2f6ca1ad43c8f', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '900091'): ('ee204f18900c491fb2edf71eab6a5d2e68ca34ef0f9af7a8134c25990347cbca', '成为第一的力量', ('stat.power', 'common.stat.power')),
    ('48', '900401'): ('4138d9b60f4eb52614403bae84c340b69b8964bfaab0564afc44bc9e0df5c092', '加速追赶前方', ('style.oikomi', 'common.style.end_closer')),
    ('48', '900741'): ('10e84ea9a30d9f069f7ab96abe40b0f2093b52410dfbd49362d16f2c8e4fc5bf', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '910121'): ('89cf3c87670c7ce02e4a0a3e95aedbabe847d74455793afc474fdc9893438669', '完成三次追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '910371'): ('a0bb5a5bde94c37cc7c521375f036a7f1db1d3bcff30e59a7f85bf9b87f5f0f9', '荣耀化作力量', ('stat.power', 'common.stat.power')),
    ('48', '910571'): ('2dc464ce9a9f99df6b4189ef80ad48c191adfd9976664d38fdaa74359a8a3a4f', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '920131'): ('49bbd20fc0e9ef4651942f045a835aff09dfae18870f42691f51038b63ca2ca9', '长距离冲刺', ('distance.long', 'common.distance.long')),
    ('48', '101003211'): ('9552079716310fb4278bfebe98406ebf994d78bc92096645a56ed5b0a6ca736a', '提早位于领放', ('style.nige', 'common.style.front_runner')),
    ('48', '107202211'): ('b4470a9807c34d888de9ded2465fa0412d35b950e5bdf77d135ca3c9283fb8f0', '进行追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '108802111'): ('bd4f83dc1b14badcbb8b09938400528df8458f890e70949f3e2ce72e37cbe200', '进行追赶', ('style.oikomi', 'common.style.end_closer')),
    ('48', '113301211'): ('3155e7c71df3cd61e19c45236bc558987e079224bff9adb06d9ac663c0c440f3', '进行追赶', ('style.oikomi', 'common.style.end_closer')),
    ('143', '14'): ('40ed1d40f67d8e893e3a72ad38979bbfe8c7198c4ad80b97196ae08cf46e1e78', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('143', '15'): ('1fec347e91f5d8fb17f060a31e1bb1dbff2e7b99e6e0d6ef5866bf8adf579121', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('143', '16'): ('f57411bbb6f14a0cbc3706ad83dace14ac71e190ca435c499138b5c9502d5c93', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('143', '17'): ('1328f47ef30f3089a90d9c1ed04ff759e3b0408a85891bfef4e3bd89608856fb', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('143', '18'): ('db7afb64a52c9dbcb779af8041c080cfc2265323d0c058c44c6ff5ca87245c1d', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('143', '22'): ('3904790e8a2ab159f80e8d57e97323ab101b756899ac193c5cdd45854aae780c', '能够与粉丝再会，获得力量', ('stat.power', 'common.stat.power')),
    ('48', '200521'): ('9e83b2c14bf734b3d865660158ad02f24ffdf17c990d41d15638a64762aa3494', '领跑过头', ('style.nige', 'common.style.front_runner')),
    ('48', '200981'): ('85abe706d6164ffe9b2db52528225795e25f55a363d27c7c0e620bfef2d6279e', '大幅度领跑', ('style.nige', 'common.style.front_runner')),
    ('48', '200982'): ('217a3adea08e68ae3d0a8f36575609ce5016543d71508d64a26f2a01bce5f4d0', '大幅度领跑', ('style.nige', 'common.style.front_runner')),
    ('48', '202061'): ('e24339c3e9b15239501b5132f0c6302be81862ba8800df3592c3cca802ee185a', '背负期待的强烈感情转变为力量', ('stat.power', 'common.stat.power')),
    ('48', '202181'): ('08068922a60a54c8ad8f10361c06db36f915ba53c4d866ae14f9d44658831fe0', '气势所压倒', ('reviewed.skill_name.587b8bd67ae6',)),
    ('48', '210041'): ('7845745af34e66f3496e5798fc20636ff7bb5e8082cf05d35224c07d6e0424a4', '为脚部注入力量', ('stat.power', 'common.stat.power')),
    ('48', '210042'): ('a771ce1837fa8fb6b3326c4f2a61fd592cf4dd3df6e903ab50c180e4dd8a6d8f', '为脚部注入力量', ('stat.power', 'common.stat.power')),
    ('48', '300021'): ('f5e688099e81845bf8da72b403f55b1a0d26b5eb541e4ccefd922e806e78361d', '原先的跑法', ('style.generic', 'common.style')),
    ('48', '300091'): ('38095beabdae8748731cbcb2410c40ccdfb3859d394868eab9daf3a214a24ae3', '独属于自己的跑法', ('style.generic', 'common.style')),
    ('163', '1007'): ('e15a26ee2ed0584df4cb27f59703d710a3915fa243f1ffe06fd849830dcda36c', '草地中', ('surface.turf', 'common.surface.turf')),
    ('163', '1010'): ('aa2187dbc6ecfe06f92fdd2cc6dd664cf10a52eaa873314044f33252a80a62fd', '力量感', ('stat.power', 'common.stat.power')),
    ('484', '2'): ('fc2be97313de296eaa5985168ada22f1f8537992e99d4fd740ee271400b3e446', '充满力量', ('stat.power', 'common.stat.power')),
    ('4', '105602'): ('991f25df15b800b137d278e9074713fb28b005cecb94975222133fe066c4f66b', '吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('5', '105602'): ('dbc094f6f2588535cbce95813d818a2cbdd914163fe3a756db4732cd4d32d98c', '吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('63', '357'): ('ceacc0af68a2ea016dec56a348f870d676437adc6e47876e696a928f1600163e', '殿堂级赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('63', '359'): ('7285ac8da19ff85684d988e821e43b3a5c4a73e67eec071b8c52e249c8cbee24', '殿堂级赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10010'): ('6c364f855f5be78a98b70b577b2bba193d5490fd3f96a7177822afdf4618f78e', 'ウマ娘プリティ\\nーダービー', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10013'): ('e3ef84330b23e798370982c489537fd03d8aa3766f9baf20532ad5ea757457d1', 'ウマ娘プリティ\\nーダービー', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10082'): ('3375dd07e98d4648acb35e2ed25dfefa09b76e2c7b7e88bd7f393b360cebbb11', 'BOSS×赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10086'): ('f26f3d10a68c2f031f652fb807e80f0b8d852717eb45d583398782fb8d88b8fa', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10087'): ('97b2075bffb39b40b0a6ba6680c94b1c3c680f8947b9dabf561dd98a78a1ed3f', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10088'): ('f9da5f325b97121cebd9337b5d049068abe7e7f158d4f9b588aee98e231de76e', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10089'): ('60181a5a483bade0b7651e6673b3cd88e673e78351364bf17db1e569856160f4', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10090'): ('f048abd5ff6f68547b6da2bc6d72149503210f30cd11d18bffaf0780f2057682', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10091'): ('d1f731829648163eb1ef5e9f0371eb7ef5ff18f5c91b8d3e3900278cc67b1750', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10092'): ('f54252e89122a7d2ce3a5b2adc694c5688c71d80fff26f926ac056f3706c3514', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10093'): ('c2157e9652f1f6ba8595d7eceb273f247cb59187bcad9cd621e6677ac9590af6', '赛马娘 芦娘灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10094'): ('2ce75e12c053f1f10a24c8829c24247f9644a511ba055caaf7ba49f016ffd64d', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('64', '10099'): ('7fa6d409b7a37261b83e87c45276cb1f6057464163a197d04872bc050c62fa16', "COCO'S×赛马娘", ('world.umamusume', 'common.world.umamusume')),
    ('64', '10103'): ('77de1ddcf45c7de707e7708d94e63a281784e063c785c0575ee476bda7b7a6e5', '赛马娘 芦毛灰姑娘', ('world.umamusume', 'common.world.umamusume')),
    ('150', '30286'): ('5c9bdf7b8b02846d3093a2e1bd31b8b7b86b12f0750b922e2f023c2f2ede0274', '吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('67', '1002179'): ('a5a967448d521fb3bb04c1f24af88180f4ac46d27dcb179878b11a0e835c82ec', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002180'): ('2265e8000f3ad055ca44ef3680bd5171cb3a54b3e9fd8101e05a9f38dc7b2460', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002181'): ('ccf2f47dd8a7be554dc058f350e7823d33c1f4512f5328c3de55532a7581ce38', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002182'): ('883595c1b12e95f1982085d5edc10ddb0d910a387cab56a3d5345da21a7d1b79', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002183'): ('a240b7c7aa4a7181c1dabd5d9804b30a068b69da52c1783af806fdab3eca2097', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002184'): ('ae5e4b8950fa8afaf3cb06c6e7beac1f751abc01510ef2b525033f8d3b9d1e1f', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002185'): ('94be746ac896a615f18b766615b33be797ca3bf93ad6e33955093b8a99ab3e8a', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002186'): ('b28db5fc6fd1196aae39cbc8b2c242a116d363f06663888df46554c94fbab54f', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002187'): ('27a5b36a06aa1b0c37e6c85cc486d3c891f72e22465f4adea62bc48980ee9c5b', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002188'): ('3a69c3e2025e6a507d3f819c9a40e059702bfde5097146a2554bc26aa5b6741d', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '1002189'): ('94eb642bd25066a76be4bca534ca0eca177e43e5e2c524ad064e8fd7ede86c89', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200216'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200218'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200220'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200222'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200224'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200226'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200228'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200230'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200232'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200234'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
    ('67', '2200236'): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', ('world.umamusume', 'common.world.umamusume')),
}


def verified_item_alias_spans(
    source: str, term_id: str, *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> tuple[str, ...]:
    path = tuple(map(str, json_path or []))
    if source_path != "text_data_dict.json" or len(path) != 2:
        return ()
    record = _VERIFIED_ITEM_ALIAS_SPANS.get(path)
    if record is None:
        return ()
    fingerprint, span, allowed_rule_ids = record
    if term_id not in allowed_rule_ids:
        return ()
    if hashlib.sha256(source.encode("utf-8")).hexdigest() != fingerprint:
        return ()
    if source.count(span) != 1:
        return ()
    return (span,)
