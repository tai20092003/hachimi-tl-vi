"""Exact source-proven prose alias masks for pinned game descriptions.

Only the exact category/key, complete source SHA and listed term ID permit
masking one verified span. All actual strategy/stat/distance mentions and
all other fields remain strict.
"""
from __future__ import annotations

import hashlib
from typing import Any

_VERIFIED_ITEM_ALIAS_SPANS = {
    # Biko promise reunion: literal strength from the promised reunion, not a named stat.
    ('143', '27'): ('47c22e6cb4c63e5208a69759c73f35fdea63e4dbb0a9429abfd09cc052de3385', '获得力量', ('stat.power', 'common.stat.power')),
    ('143', '28'): ('4c06bebc99b20479725fc82fd1cbebf962a7ffcc4022eea754053a1095f2d23a', '获得力量', ('stat.power', 'common.stat.power')),
    ('143', '29'): ('fd47fca4546a6e45946bd7f2c5da38846feb83b6f7d3d12525180d3531f852c5', '获得力量', ('stat.power', 'common.stat.power')),
    ('143', '30'): ('ccea8e6d2cee80b14bce291e659975a0f5eee547cc27cc8e02ee897b75ce18db', '获得力量', ('stat.power', 'common.stat.power')),
    # Additional verified whole-source locators, no broad exemption.
    ('92', '41063002'): ('336bb0c7883160d344ecb71ecc2a57d662bc3b2063bb9432f608730a85330c97', '眼差し', ('common.style.late_surger',)),
    ('205', '706'): ('2d2f75d754d3643a39bb78dca0485ebb49f75414eab5c30c954263f57ff2fc8c', '底牌', ('reviewed.skill_name.46ce9dcd16db',)),
    ('232', '318'): ('1bbcc8e6fe8e3e21945d31fce066604509ed472f584b3d39e9bd3054b3a91eae', '获得吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('232', '546'): ('1bbcc8e6fe8e3e21945d31fce066604509ed472f584b3d39e9bd3054b3a91eae', '获得吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('69', '9273'): ('291d75f4da118e49c8f411eafa29f79723e9e42efe29d4d678a247de1d078d96', '莫名其妙', ('character.no_reason', 'character.identity.1096')),
    ('69', '9274'): ('f1a70c692506c0cce538b6e1af5bc4d2fed52b1fb3aa61f6a138e4d453c60d9e', '莫名其妙', ('character.no_reason', 'character.identity.1096')),
    ('24', '268'): ('c72fb2f60c6a84823d89f6d9b5163346e77b9b7cf3743bde12c242b5801f59ff', '全新力量', ('stat.power', 'common.stat.power')),
    ('24', '149'): ('03cefb82b68e68b7b3c284187ec39bd4f0f448ec2eb148539c4b579defc94112', '超越极限的力量的彩虹色\\n力量宝石', ('stat.power', 'common.stat.power', 'currency.jewel')),
    ('24', '150'): ('6a6b80925beb39d5ce4e09cbfb97ed1c78ef62418897579dba369c1e6032cfd0', '超越极限的力量的金色\\n力量宝石', ('stat.power', 'common.stat.power', 'currency.jewel')),
    ('63', '269'): ('badfe31c8cc44d1f520cbb7f6b078dc8d23525843f9c1b5eb983c5fcbbd3af01', '特别力量', ('stat.power', 'common.stat.power')),
    ('63', '272'): ('badfe31c8cc44d1f520cbb7f6b078dc8d23525843f9c1b5eb983c5fcbbd3af01', '特别力量', ('stat.power', 'common.stat.power')),
    ('65', '100212'): ('fa39a0d78dfceab17d38e718c42fc4c465fecc2624a394b6c76ad697d913829a', '友情的力量', ('stat.power', 'common.stat.power')),
    ('69', '166'): ('3ef84999e452cbf6a78b943d88dd330f81892916b39f047f7c3e7833a34c3939', '最短距离', ('distance.sprint', 'common.distance.sprint')),
    ('69', '9071'): ('c55bbd05dc5bbd6c251fd3d2f59700c8fe3bfadfe462468ffabd1ac96f23d384', '内心动摇', ('reviewed.skill_name.3346bd209f49',)),
    ('69', '9087'): ('bf45461b460883b936955fb1b0b42d078e7c919811bd57c7a5057c067fe997e5', '盖印章', ('reviewed.system_label.6ccd7ac70ee8',)),
    ('181', '501074115'): ('0d2a2a0c2ea18442308f583ab059579e55b27235f2f48494a2709668bb586774', '追赶前方那阵风', ('common.style.end_closer', 'style.oikomi')),
    ('181', '501074403'): ('0d2a2a0c2ea18442308f583ab059579e55b27235f2f48494a2709668bb586774', '追赶前方那阵风', ('common.style.end_closer', 'style.oikomi')),

    # Additional exact source-role receipts; local proof only.
    ('271', '106701'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('271', '106702'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('271', '106703'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('272', '106701'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('272', '106702'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('272', '106703'): ('1ba7b5b3ee1dc5231caa301fd1f7002953b59b3b6afd3f64355ef1efbf2dd1a9', '宝石雕刻师', ('currency.jewel',)),
    ('204', '1347'): ('af40a7dd878eac76ca1160f3108b1eb0935c98123e8326251a437d7cdd6351a2', '差し入れ', ('common.style.late_surger',)),
    ('204', '1350'): ('af40a7dd878eac76ca1160f3108b1eb0935c98123e8326251a437d7cdd6351a2', '差し入れ', ('common.style.late_surger',)),
    ('204', '1353'): ('af40a7dd878eac76ca1160f3108b1eb0935c98123e8326251a437d7cdd6351a2', '差し入れ', ('common.style.late_surger',)),
    ('205', '1303'): ('aae67c01daef4cde315d44d8b5447f206f8b290e12c76df79cc1df5ac510d145', '最短距離', ('distance.sprint', 'common.distance.sprint')),
    ('205', '1305'): ('aae67c01daef4cde315d44d8b5447f206f8b290e12c76df79cc1df5ac510d145', '最短距離', ('distance.sprint', 'common.distance.sprint')),
    ('185', '1118'): ('35ce6d7b3b3d65e530b095234a61ed729f1a8f8913db70891077ada12deb542b', '先行一步', ('style.senko', 'common.style.pace_chaser')),
    ('205', '584'): ('2d2f75d754d3643a39bb78dca0485ebb49f75414eab5c30c954263f57ff2fc8c', '底牌', ('reviewed.skill_name.46ce9dcd16db',)),
    ('191', '305'): ('592f1e57c70a56c871de86f8316e52d2ae42eef50b7b86a9a2f027f73d6fc089', '化作力量', ('stat.power', 'common.stat.power')),
    ('191', '363'): ('122ccc13b97fba0567e9abe8f929d6a68888411d44e66c4ff1672544029cf231', '爱』是力量', ('stat.power', 'common.stat.power')),
    ('24', '319'): ('fd7ae3f458419d12a6f7a9ea3f39630a7e5fe0469ebd0ce2f9a03db5457e3480', '全新力量', ('stat.power', 'common.stat.power')),
    ('181', '501060801'): ('47973a3c3e1632f330d91ca41589182d239c88c0323bb3068fede6ba7fe68dcc', '草地棒球', ('surface.turf', 'common.surface.turf')),
    ('181', '501093514'): ('f9d85f44e0f2a3d32234f2e0a612f835327c7102fa4f1efed8cdc70dee740787', '日差し', ('common.style.late_surger',)),
    ('181', '501077706'): ('9ba3d984574398c8c720b057600399754c363e9efb161b9c3a36a375e48190bc', '成为力量', ('stat.power', 'common.stat.power')),
    ('181', '501059209'): ('79476a43cb1ccb7e8d481401450939ea70f67fa3ca6dda3daee65120a31f27ee', '府中赛马娘S', ('world.umamusume', 'common.world.umamusume')),
    ('181', '501059320'): ('229e84b46ca272ee44a86171e47c7adf42bbf9499f5fea14d45050552ee10f80', '府中赛马娘S', ('world.umamusume', 'common.world.umamusume')),
    ('181', '501059417'): ('79476a43cb1ccb7e8d481401450939ea70f67fa3ca6dda3daee65120a31f27ee', '府中赛马娘S', ('world.umamusume', 'common.world.umamusume')),
    ('181', '501059434'): ('229e84b46ca272ee44a86171e47c7adf42bbf9499f5fea14d45050552ee10f80', '府中赛马娘S', ('world.umamusume', 'common.world.umamusume')),
    ('181', '501082203'): ('4c7cab23ef1b9c8304d2c44d12f3b102ddb82fdbc198cc96c708961c7d6bab93', '府中ウマ娘S', ('world.umamusume', 'common.world.umamusume')),
    ('32', '4010'): ('6b1c3cefa0fabdf626761950e4fdd8b0157d13c814e79a3f950945223de59f1f', '红宝石锦标', ('currency.jewel',)),
    ('33', '4010'): ('6b1c3cefa0fabdf626761950e4fdd8b0157d13c814e79a3f950945223de59f1f', '红宝石锦标', ('currency.jewel',)),
    ('32', '4113'): ('0f1de239fb380228eb5222c80114821feb2041920753d6e0fdb63daf261c5108', '十二月锦标', ('race.february_stakes',)),
    ('33', '4113'): ('0f1de239fb380228eb5222c80114821feb2041920753d6e0fdb63daf261c5108', '十二月锦标', ('race.february_stakes',)),
    ('32', '4118'): ('248dbe80b1b420166d10640825b394bb5f11794ea8ed9e38097609eda71b6b7e', '北九州短距离锦标', ('distance.sprint', 'common.distance.sprint')),
    ('33', '4118'): ('248dbe80b1b420166d10640825b394bb5f11794ea8ed9e38097609eda71b6b7e', '北九州短距离锦标', ('distance.sprint', 'common.distance.sprint')),
    ('75', '30311'): ('87f2212cec3ca7f4683eaff987a425ff391aa5b9c5214c05ae03e858e5458f0d', '宛若指引', ('reviewed.support_unique_effect_name.fd3c5a7ae8df',)),
    ('76', '30286'): ('9c6a9476fcd966ccccec2323379350e118ac98fe603c3b138fba45197333d259', '吉兆', ('character.symboli_kris_s', 'character.identity.1083')),
    ('88', '20029'): ('d10366e08d15b45436066ce3da46cc173271fc4d3e03d2ee0492f350e57cb171', '成为宝石', ('currency.jewel',)),

    ('205', '235'): ('a1941a5e4e6a11a945f40d68a3c7f417b1333b35d6ae9de893eafe6c21f6057a', '自己的力量', ('stat.power', 'common.stat.power')),
    ('184', '1118'): ('1415fc7039f6685293b00ae8c401721957d38d4a7624aa68309fc7b06e77c10a', '先行开始', ('style.senko', 'common.style.pace_chaser')),
    ('205', '418'): ('a1941a5e4e6a11a945f40d68a3c7f417b1333b35d6ae9de893eafe6c21f6057a', '自己的力量', ('stat.power', 'common.stat.power')),
    ('205', '52'): ('a1941a5e4e6a11a945f40d68a3c7f417b1333b35d6ae9de893eafe6c21f6057a', '自己的力量', ('stat.power', 'common.stat.power')),

    # Narrow reviewed narrative/event title compound contexts.
    ('181', '801096002'): ('da4f3a57139316bf3020929fb60071d1e4c4eaebc1d1dc5427a205e65d6c2245', '躲避球比赛', ('race.generic',)),
    ('181', '830294001'): ('cfe09791b9a12b4394534a6b4b21dd71a45a53672b9a5cc34391f2e1b56dd916', '力量', ('stat.power', 'common.stat.power')),
    ('181', '830022001'): ('d60e8080dfd5797c671c2708c2a9cc0132ed0de80bd0b5f67682fdcbfe36627f', '力量', ('stat.power', 'common.stat.power')),
    ('181', '820065002'): ('86545b0d6e8ce9d3b8fd8c4e34010b739d26279f0989db0674f1eebef2e8d8e8', '蒲公英里', ('common.distance.mile', 'distance.mile')),
    ('181', '830214002'): ('1763ca8fdaa52bc660a19fdfb81d60f0956c7637847b5551f0895da43711ed67', '眼差し', ('common.style.late_surger',)),
    ('181', '400000113'): ('7054fcad23bab75c11ce2b7ded3fc61dc7ad2906b8bf5ea8e332bcead4f2f0ef', '差し入れ', ('common.style.late_surger',)),
    ('181', '400002121'): ('326e8833104c7fe42a758144acdc4acd58bcdfcf8f2cd1f82e0523c672c4cd62', '差し入れ', ('common.style.late_surger',)),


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
}


# Separate file namespace: exact voice roles must not bleed into text_data keys.
_VERIFIED_CHARACTER_SYSTEM_ALIAS_SPANS = {
    ('1022', '91002'): ('c4fdc9a779e23006fb7942021514eefc1193e7a99e2b3b7eb2f2ce5b26136599', '宝石箱', ('currency.jewel', 'common.currency.jewel')),
    ('1039', '90017'): ('145b6f5059c51f59d8a5e464df6bf675d14203f70b8112865d0fe814da520772', 'ひと差し舞', ('common.style.late_surger',)),
    ('1042', '10012'): ('857b5dedf33bcb99fc33e73105643aedebbc7e1aa64afd875cefa1b0a6a033f9', '这颗宝石', ('currency.jewel', 'common.currency.jewel')),
    ('1042', '10026'): ('1ad360181a960a71c7c61f7fa28945d0605e71f2a1ade5d043694b5fd5cc9bde', '差し色', ('common.style.late_surger',)),
    **{(cid, '12'): ('0cfce02d59976c4a687f79d00d7894df0b5a6c879fbee1d653e3f267a88ff06d',
                    'ウマ娘、プリティーダービー！', ('world.umamusume','common.world.umamusume'))
       for cid in ('1054','1063','1080','1082','1094','1102','1108','1116','1120','1124')},
    ('1069','91004'): ('e0093514e0709c32c150948d0f5ad83775ac5f1391093b63ce73ca92600f1823',
                      '宝石箱', ('currency.jewel','common.currency.jewel')),
    ('1080','91006'): ('bcb10499339a247d1db44f3dc2346703cd4ca67e0e7e2c34e5128de499e28b46',
                      '冷却ファン', ('reviewed.skill_name.6cac16b39789',)),
    ('1112','91015'): ('382238c7337795613090a4294d68f5af86f7f3ed851ca9514d7531308fd9445a',
                      '丑毛衣比赛', ('race.generic',)),
}

# Independently double-read prose occurrences in the last open entries of the current wave.
# Key: (source file, *json path). One record may hold several exact spans, each with its own
# rule ids; every span must occur exactly once in the fingerprinted source.
_VERIFIED_PROSE_ALIAS_SPANS = {
    ("character_system_text_dict.json", "1025", "91004"): (
        "bf1dc7fa8cbcd81010c6c334875fe84a4e1460641bd220703827c8c17937306f",
        (("飞尘", ("reviewed.skill_name.d042985f1d0c",)),),
    ),
    ("character_system_text_dict.json", "1044", "10000"): (
        "468a1df3837ae96753ae80da60fc1c600c7fc6f26b829612cd5b263602ef6fc6",
        (("真是莫名其妙", ("character.identity.1096", "character.no_reason",)),),
    ),
    ("character_system_text_dict.json", "1045", "91216"): (
        "fac8ffdd6c62fe010f4fecf5e03f917c72a63a36c25d06d9823d2f8c03ced8f1",
        (("差し足", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1045", "91224"): (
        "801d31f0c6195439f2ed3e95891878ebe1e6c3e37f5daf3dc8b99151a29d8411",
        (("日差し", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1048", "40004"): (
        "c9c5e969aa83e6c0969f8543bce7e4b101d242c9b1a663232bd04ca7793f6cb8",
        (("追踪者们", ("reviewed.skill_name.40cce25e1bad",)),),
    ),
    ("character_system_text_dict.json", "1052", "91027"): (
        "2132077b7f95dbbcf694010d7e3a474aed32e2f707db1c5f39059b3bf0ec3d95",
        (("长距离接力赛", ("common.distance.long", "distance.long",)),),
    ),
    ("character_system_text_dict.json", "1054", "92005"): (
        "cc21a598f27ef2c674a230ab97e535baae6c67a3f9cda72d18373418b4919fb8",
        (("悪を差し", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1056", "140004"): (
        "06da5fbab402fa534c97a1420e9e22a5d8b0450ba5555c38a465d2be32e5c07b",
        (("这是吉兆", ("character.identity.1083", "character.symboli_kris_s",)),),
    ),
    ("character_system_text_dict.json", "1056", "140007"): (
        "06da5fbab402fa534c97a1420e9e22a5d8b0450ba5555c38a465d2be32e5c07b",
        (("这是吉兆", ("character.identity.1083", "character.symboli_kris_s",)),),
    ),
    ("character_system_text_dict.json", "1058", "91016"): (
        "aa343a7fdabf783cfca3101a53d1210e68e588a0b506c6276d6822b2a6591bfa",
        (("宝石商人", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1065", "91001"): (
        "0ba95814fc835c76c5095f79b8a68c27fb4041c577c9651ce46dfd3ca65ea2f4",
        (("红宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1067", "81000"): (
        "61fcc19807cd4c57ad6980fbedcc7544d75efda3e55b7c7ae4a92050e2c03445",
        (("とても硬い宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1067", "92005"): (
        "b563f7b4c3a0fe3b6af6f0894907907523f7bff0a637a670af717649730d7c3d",
        (("喜欢的宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1068", "91023"): (
        "b3a91fc38981feb9ffe98cf65d1674e79627da00d1242e99d7db6839e386c7a9",
        (("明天的吉兆", ("character.identity.1083", "character.symboli_kris_s",)),),
    ),
    ("character_system_text_dict.json", "1068", "91229"): (
        "f9734cc204399bc04d2aa15cc804437ccde7b0bd7ebaffabbff31bf9b6404a64",
        (("宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1069", "10003"): (
        "b6b490db27ff311c043c913df902485aec1d0f856253b0d719d31fd1eeabc632",
        (("梦见了吉兆", ("character.identity.1083", "character.symboli_kris_s",)), ("做梦三吉兆", ("character.identity.1083", "character.symboli_kris_s",)),),
    ),
    ("character_system_text_dict.json", "1074", "90011"): (
        "abb02a14805b8f321b88883a47023ec3f7917cebfc253fcd5cfc49519a805caa",
        (("直して差し上げます", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1074", "91025"): (
        "91cfb844f98354b710a9f5db84c4eccfd1745e1e601cbd0b56c876d58b0aa452",
        (("日差し", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1078", "91019"): (
        "6d3944dbeacc90594032ec2a715d18a188dfe2d85344242e4db32e73103bf22c",
        (("红宝石同学", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1082", "10004"): (
        "5e102a524381ddda15827b55481bb09f89e8a54c7405fecd2276f89f62beb75d",
        (("宝石だって", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1084", "90004"): (
        "f70c72d91e50a586b101c85164eceb4e3b039587deef352d7842cfdad0e30b30",
        (("追赶上月亮", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("character_system_text_dict.json", "1085", "70015"): (
        "80058c4a3628584ae635f0196a49bbd428e91df75f5dc5beb797d0b9a3ae364f",
        (("红宝石加以点缀", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1085", "71015"): (
        "80058c4a3628584ae635f0196a49bbd428e91df75f5dc5beb797d0b9a3ae364f",
        (("红宝石加以点缀", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1085", "90017"): (
        "ba70ff4c8b2ec4f0fdf965300dc5a4379d309222f8b9d585f1d6ed86d6166c1e",
        (("红宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1086", "91002"): (
        "603441555b7993cc48cf748d1dc01f076596aa33af397f5cb2d4bed0d0492324",
        (("眼差し", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1087", "91003"): (
        "ff490e582ca1d3d6e6cd048e310b9d46b80f13b64ed675fecf95ea9c51293b66",
        (("被某人追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("character_system_text_dict.json", "1094", "90003"): (
        "f2f4cdef647dfe0a67bcb482b5eb807f1207aedf5a446b77f89e6aa6ee140454",
        (("センコーからの逃げ方", ("common.style.front_runner",)),),
    ),
    ("character_system_text_dict.json", "1105", "400003"): (
        "7d99a9951cdb269996cb06223a508d866ac715054f3b90d90eea0594475a67d1",
        (("差し入れ", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1107", "10009"): (
        "34520bec762e3e270bfd68f0ce95281cd911b044417766d1df071d922d04b775",
        (("色とりどりの宝石", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1107", "91009"): (
        "7310332f6688891c98cce97047d8b70c9b47c37b15de2a27ea0428f36c89341a",
        (("眠気もヒュンと逃げていく", ("common.style.front_runner",)),),
    ),
    ("character_system_text_dict.json", "1116", "140017"): (
        "8fa61c7a0ed8c6966990f9d7b3ccdbd33c15349ca7af10b79122b7a753ae7a54",
        (("逃げるのがお上手", ("common.style.front_runner",)),),
    ),
    ("character_system_text_dict.json", "1116", "90007"): (
        "d49c0684d44a63f28bdb915281788ec6d26fda1f07d07486ddec755dcc8d0627",
        (("日差しのもとへ", ("common.style.late_surger",)),),
    ),
    ("character_system_text_dict.json", "1135", "91002"): (
        "18aaa19b5eacf22a92f3709247c356ebaa89cec9c06bbaec3f38a05dfed739ba",
        (("追赶她", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("character_system_text_dict.json", "1143", "10013"): (
        "f2169fd1babc136383ca4e98b21e3fb4d846bd5afbcc47d4511d08f43bf3b74b",
        (("仿宝石的蛋糕", ("currency.jewel",)),),
    ),
    ("character_system_text_dict.json", "1143", "91003"): (
        "5964a51af13f077e4a06dc1b7f55a608987f436dfad3db30ecb5f424dffc6bcd",
        (("在宝石之中", ("currency.jewel",)),),
    ),
    ("hashed_dict.json", "14749468478487129461"): (
        "fc979342e4e2e8f0d31976adc7fb885c558d290c2f1c297c5c6049b7a2e33ca7",
        (("坚定信念", ("character.identity.1095",)),),
    ),
    ("hashed_dict.json", "15086619626629870060"): (
        "d332a3ec9662f2658f9e5b0a23958c68def95ff30a46e6fe741d573b3b9cd705",
        (("赛马娘 芦毛灰姑娘", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("hashed_dict.json", "16239526686326689647"): (
        "d4feea7613ceadbb93b135991e3096fee082efa91ba468107de9c36e99a46d0d",
        (("莫名其妙", ("character.identity.1096", "character.no_reason",)),),
    ),
    ("race_jikkyo_comment_dict.json", "2014"): (
        "900a0ec92e3750fd20478c8d68181e2038d1a25988e071b8aca0c9f36d62de86",
        (("第三冠", ("reviewed.system_label.1e2d530a6eb9",)), ("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3026"): (
        "7ff3be78e634b06504e5baa8a576df72f0f467e744710b90a0cfb7a6bd0153bd",
        (("宝石般闪耀", ("currency.jewel",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3056"): (
        "1b9d5fb3e9cb7689ee52e590fc8bf27b1ee3e8f8e462431c944b98a3daad5825",
        (("强烈的信念", ("character.identity.1095",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3076"): (
        "7445401c3d1e8d55b533997e839d8ed8146f87fe5511916d4fa2d343cba37fce",
        (("那出色的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3078"): (
        "343103ec28a5e6b5d537f61e8fb79bf68fbae8f5e63ea777093ff0f6e3a59c62",
        (("天真烂漫的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3091"): (
        "2586a65a9b525585e9ab845c81a4e2c8148d43af0697fe4751a0cd271b0bc38a",
        (("最强跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3100"): (
        "1eda0bcbb29b00897dac15b8a1fe78b1e527f2e71c5e205be59d6ad019306d5a",
        (("精彩跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3102"): (
        "fd8308d05ce6d388b26f994f7ab5cd43def23a98717807cfe16a4246c2ed52a8",
        (("超常跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3103"): (
        "95cbe10ed5fbeea3ed0d2718a4884ae752a3183463fdd61c0acef9f96a79865f",
        (("奇迹般的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3104"): (
        "cafd9b029e207949be1727fb85ff149b454b96c8bf447a5af9f795517821a557",
        (("速度与力量的最强跑法", ("common.stat.power", "common.style", "stat.power", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3105"): (
        "f465f8664a1758a815b015685b90bee6c3fb7808f6212d84f725ca51fb9b3b1d",
        (("气势昂扬的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3107"): (
        "d5be8a74a0e426ed9bc6283dc3c43d7e0b16759e4a62ff2ace6a688c219be9c3",
        (("触及灵魂的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3108"): (
        "3587b59ea2e8349e55f770be5083cab3a446aef250b732435abe15f921ed6089",
        (("令人印象深刻的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3109"): (
        "2b7e69b3473dd33f8fb5943654bab0496c7ed7ab2d8f2346643f3c47ae7e6b6f",
        (("饱含自己信念以及理运的跑法", ("character.identity.1095", "common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3111"): (
        "e6224242da527d1a9858badb5dc698099ed22a63730486468a0357ce7c62a741",
        (("坚忍不拔的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3112"): (
        "37199bb1b0d55de0cd034ea100b5f97846f2ea16f7d4163e9fbc59b5a97ca96e",
        (("英雄之名的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3115"): (
        "be551b16a2ab8fd4abe2305c884ad9e956c86435d8050e406015f7ac05c7d110",
        (("自己的跑法与心意", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3116"): (
        "4d210a54303aa723b8f35e38d776ceefafd4ab03ee1168065e71d58555baa0d4",
        (("主角的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3120"): (
        "48c0c584c6b2b3d87a75304d92adaf9f10b0520a863ea6f7b5ffdcef25359611",
        (("无人能敌的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3122"): (
        "e3e16ec6f2b6763620eef2c169da678050d1f55e17c54678ada12367c6f8ff60",
        (("魅惑跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3136"): (
        "aa7c0213958e54bb1ed15989f12125b0a0366f9c7f5f9dd362815f5264b2738f",
        (("爱化作力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3138"): (
        "3738febd51e29ed4c2f4617a6e3840f6a785c995b68e6126e73e82c5b8f1702d",
        (("魅惑的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "3140"): (
        "12a4f666382f05d442078e02b1c89327598289b9a4b55dd0259fe87d20192d02",
        (("踏实与诚实跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_comment_dict.json", "4011"): (
        "080c2d03735740816f5170b9ca4ab5ac395fce6bca4fcd33112a9eff8febc20b",
        (("化作力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_comment_dict.json", "4013"): (
        "a8e91eef3d49017827505201a26b4bb9d6cc7422c08090622609a0a72a376fda",
        (("化作力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_comment_dict.json", "4029"): (
        "010b5e5dbbb0f27ad4061c86bb072dd3d8733eab76cf49cd8d28b0e35351441f",
        (("取胜的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_message_dict.json", "1047"): (
        "dcd02ea1b84adbf430b273974c144df4ecf48e5f9b6898c21c2c4da69264de91",
        (("积蓄着力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_message_dict.json", "117"): (
        "617fc09090eea480c6bd8aa6142d789bbb2aaeb539bd2c6a7290751518aeec6e",
        (("从后方追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "120"): (
        "8760ca3a10f8456e3c0906a3849800ec53ed725949e1ad062b1f4ea66537d1ea",
        (("从后方开始追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "1298"): (
        "205f2eeb08f29ee71922564f69f3fec191532459db3395b2cc0300d86dd79151",
        (("正在追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "1331"): (
        "197cdd6cb8df5c09683b145d83e8624a20a4542c41ca4894f615b9dc8a31aabd",
        (("激烈的追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "1335"): (
        "6bf4e8fab59543b94c3cecd1e781d50713e95a259275f274381d45f30e1adbc2",
        (("朝着领先行进", ("common.style.pace_chaser", "style.senko",)),),
    ),
    ("race_jikkyo_message_dict.json", "231"): (
        "32e2f5d9058fd39a977f9426091df69226fc932fa40e7c83a916201f7e32d06c",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "236"): (
        "74db2ed6f57737e6fc7b77aeae73317689f6b3669bdae2091448a243a49f290a",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "238"): (
        "e4272159a66c7f6febac9b95a6acd2ceb7821bbfd37b9e767d5750730df077ca",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "36"): (
        "40a4d54cc93c2d2d6f890710bacf638327b5792640c541666c6cbeddae4d1d19",
        (("化作力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_message_dict.json", "4127"): (
        "73ca67739f52297810880c6b6100fb56a08d8faa7f772a40c580d2a6ba93e2d1",
        (("未曾亮出过底牌", ("reviewed.skill_name.46ce9dcd16db",)),),
    ),
    ("race_jikkyo_message_dict.json", "4171"): (
        "f98996b18311d6dcebe7438e8f5d85c51cdf619790aad049924bc4c7f44c9e8d",
        (("一气呵成冲上来", ("skill.ikki_kasei",)), ("不同次元的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "4183"): (
        "9db14647707ccab60f5f3f0b041a86ee627ebe79279a47f2e7640ed4f10cfe73",
        (("正在追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "49"): (
        "5333e4aaf7844c8fe3c5858260b2c57bc8dbd2723163efe070deafa317b0ec5c",
        (("积蓄力量", ("common.stat.power", "stat.power",)),),
    ),
    ("race_jikkyo_message_dict.json", "5043"): (
        "75e2bb0037c0421a36e4cc7637140078fa426a5fce40b139d9071bd7a2aff16f",
        (("拿出了底牌", ("reviewed.skill_name.46ce9dcd16db",)),),
    ),
    ("race_jikkyo_message_dict.json", "5056"): (
        "63063641719887c736224d6eac2869406b5726d380d9139c2783c92a052be8b9",
        (("赌上了底牌", ("reviewed.skill_name.46ce9dcd16db",)),),
    ),
    ("race_jikkyo_message_dict.json", "5066"): (
        "85460357c148bd78c62a1a22654bc2d61204831a8f0c77bd3bef98352bab6882",
        (("拿出了底牌", ("reviewed.skill_name.46ce9dcd16db",)),),
    ),
    ("race_jikkyo_message_dict.json", "591"): (
        "bd67eca252f31d4f79fcf5d0ec729e5a863a59ec8f2fa55f5f3eb0f335b9dce0",
        (("正在追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6026"): (
        "45b50bddd2f65d83e4d9ff002b28c6e949e91b4db36ae513d05ec34152e94daa",
        (("从后方开始追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6076"): (
        "d7cd46830140fb4702ba0203ba00ccfe5ecf1cea4741241af653bc76fad339c0",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6081"): (
        "cec161832eb0aeeac3b80b0a7093ee0e35eafcab2a3243c88fb260393f44122b",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6083"): (
        "ca42e62594f0424400549965ed384349ab87ed66ea9fd04aa50890991c36f178",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6143"): (
        "96edf3854ad4a144d5e7216fa885eb6e74bc0a277a6eff5abafcbf27786bfb93",
        (("奋力追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6151"): (
        "bea49fa14f0fe92a099fe6ac5f59d14e5a0061e847bf179834bd35c5bb80b57a",
        (("拼命追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6298"): (
        "06d1964f67203d8afe4242f8888e80fbb7f2cf336125096ae6b7d5f655d687fb",
        (("追赶能力", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6352"): (
        "205f2eeb08f29ee71922564f69f3fec191532459db3395b2cc0300d86dd79151",
        (("正在追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "6446"): (
        "14e98f600c5c0bf1caef18f82f9cf718aa7f93c1ed59f1a6243458b48521bde9",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6447"): (
        "2e73bc24f92997ac836c43ecf879e712d70c76e898eaa04bd73721f018c15376",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6448"): (
        "ce032374f145d56bc2d49a987cea17382d202e698cb8671fbaa3d1de1a44afb6",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6449"): (
        "1aca95ac198164ea713f9181b2e044942160374b5e1f462a8294e8c5a9ec5215",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6450"): (
        "a032ec01d4112bf901008e374656335cae3bd63a0ee8ef4acb4aef9a02dc9425",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6457"): (
        "20d07d8466ec00adb1c2c93991f0a101c351f6362cb9fd6a3fe6c7244978658b",
        (("出色跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6460"): (
        "64498bde8322fd2d1b159b3569fe1d72b1433840a10f5fbc3d85f1fb242a425f",
        (("极佳跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6461"): (
        "bd068611e1a8eed078b138a30d07c955341053de294355f42f0171ecf020b979",
        (("压倒性的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6466"): (
        "a7da0d9abe78f07b08c8b650c8da4d05f093ff64e12b9890be991cd1864838be",
        (("最棒的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6468"): (
        "dd1848c5a76d5b723ea59c98c665b35eb3fb37f21c32ba3ec41fce360393c976",
        (("跑法和生活方式", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "6504"): (
        "09270caa138f482c0f7e0e0dd2a89606e031337155ca5f40a4e0ab0873d92396",
        (("精彩的跑法", ("common.style", "style.generic",)),),
    ),
    ("race_jikkyo_message_dict.json", "916"): (
        "e6e86b0b4120455cb2f720a1e1ef2e591e54904bb076dc529780abbf0d6e62bf",
        (("追赶能力", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "928"): (
        "b5fba9f367577421d70ec13ff0a1ba4fe9cf1865b8bbf894388b08cb0cd51fe9",
        (("奋力追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("race_jikkyo_message_dict.json", "976"): (
        "6e68378a3087f25db022fd9ac584502e2747bd4d9e9cdcc6571f3538154315e3",
        (("激烈的追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "181", "400010317"): (
        "86040b85f0dc9cc0d5d2061957c9734fb6e0a7cc00bada0e8ebbaad35a1b7bf8",
        (("照亮大家的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501002520"): (
        "189c8f3199d80c3902949ce5e432254dd463b2c7d79a49a0fddcb1aadbde109a",
        (("在背后追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "181", "501003516"): (
        "b04eef3535d4ce188651985f33f116a38016dee4b65dd84ba3115f183d97f7fd",
        (("力量的秘密", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501009307"): (
        "2d8bacb38c004ae67b9bade10daa12fa57b938f1d2236fd8afcbf2c02f9a0713",
        (("最初的宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501009409"): (
        "2d8bacb38c004ae67b9bade10daa12fa57b938f1d2236fd8afcbf2c02f9a0713",
        (("最初的宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501015515"): (
        "551465675961a6ff9d53c10442d8d1de7427c042f505792ebf1c6178f12d3ec9",
        (("意志的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501032513"): (
        "d7b94547da524590a881c3a254dad24dc6d46a9e86fa288b3410c7b5b47ef495",
        (("表现信念之物", ("character.identity.1095",)),),
    ),
    ("text_data_dict.json", "181", "501037517"): (
        "b6a1d8fa4d4d8d063bc82859e953d0c8fbe6d41cb21c1b7bd1834bde6a9d110a",
        (("黑色宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501060118"): (
        "0addc7b7366d8733078dd0a997b46e6c0a579fa83d2ba0b53867eb6cfabe101e",
        (("成为力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501063309"): (
        "62b1f8fd3fc2d77c46535defed6d1390047c4e7e3f149f988059c0489bcb351e",
        (("最長距離", ("common.distance.long",)),),
    ),
    ("text_data_dict.json", "181", "501085702"): (
        "fe7a1f401f395e22f925ac993ae2005f3e766297467d885b44d69c9e88e61cda",
        (("红宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501085703"): (
        "604f2537c27fc660f40e8ddd214972960a70ea7cf4f5bff7f5a6a01d6be4c18d",
        (("红宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501085704"): (
        "9c48eaa52d35b31f8e019c6e89d3f29ec18c4908b77ac99b7b6bdcca7e5fe2e8",
        (("红宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "181", "501110117"): (
        "1c0270531680ea28ea041c55120b5110d1972942fcc4b5c01880c0e4bd020060",
        (("展现你的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501118116"): (
        "16670240f394852363e5e618412b2df265a58f651ec98dd6d9fb393b3dfba6fa",
        (("“现在”的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501118304"): (
        "6a68bca8b28f89f058b26b07d08e3c2f23d2a0dc8952e94f8c84e6bb168d824c",
        (("因孤高而获得的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "181", "501121310"): (
        "7562f534162db709bccb3068d257b4fc486ebb3692dc83b6cc3bab10bbdeb323",
        (("信念に屈して", ("character.identity.1095",)),),
    ),
    ("text_data_dict.json", "181", "830222002"): (
        "ea88fe0ee71f0d46ec1b3fa5408768754355a94698ef56e026c3a4add3b8672f",
        (("プライドと根性", ("common.stat.guts",)),),
    ),
    ("text_data_dict.json", "191", "81"): (
        "4278a73edc13eae80b32cfe2cee118c3c5887915f8fbe1611b060ceb1ea1bcf3",
        (("期待与干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "202", "11202"): (
        "107535337bc2cbe3004915bd7cc6fe993cd7615936d973e466f5577c7dd62f91",
        (("鼓起干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "204", "1308"): (
        "5e18e29c2964d6c5f79d54d9fdb871c3fb0d3890c8e30b57efa71c67ec73d07d",
        (("どんな追い込みを", ("common.style.end_closer",)),),
    ),
    ("text_data_dict.json", "204", "1311"): (
        "5e18e29c2964d6c5f79d54d9fdb871c3fb0d3890c8e30b57efa71c67ec73d07d",
        (("どんな追い込みを", ("common.style.end_closer",)),),
    ),
    ("text_data_dict.json", "204", "1314"): (
        "5e18e29c2964d6c5f79d54d9fdb871c3fb0d3890c8e30b57efa71c67ec73d07d",
        (("どんな追い込みを", ("common.style.end_closer",)),),
    ),
    ("text_data_dict.json", "204", "607"): (
        "66e197fc547bfe798b59d4a9457987b0f83005936499b41686211cdb5dd35c78",
        (("充满干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "205", "593"): (
        "3c8000d64f7ebe6cfc0c8093cdd4c9a7ddb46e79342b45742928cb4b623d2d86",
        (("自信与干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "205", "715"): (
        "3c8000d64f7ebe6cfc0c8093cdd4c9a7ddb46e79342b45742928cb4b623d2d86",
        (("自信与干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "216", "20011"): (
        "d24018344d7a0b2c9fde5311e3f96bdff99bc3e1a2c56b12aa23b0faadead5d4",
        (("梦幻的跑法", ("common.style", "style.generic",)),),
    ),
    ("text_data_dict.json", "228", "1"): (
        "2632d5bf7a662f65b47fa2cdccee317c4d3938e5c9fdecbc7d2cc983e034d819",
        (("充满力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "228", "247"): (
        "60fcb5bd49d7bd712245717a967b40ad67fce2ce9b29760d5ed8bbf342be508f",
        (("化遗憾为力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "228", "417"): (
        "3acf3eff89393652dab56b4f8eef7c11f90b9fb088aadbb22e721c706e296589",
        (("涌出力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "231", "1579"): (
        "0ba384e7ce5364cf74b543b16a9d949d46a5fa1da68d2f24e65e7f6733489ea1",
        (("圣女的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "231", "933"): (
        "d9786811ca614da14ed2d6115953acaa4265b6795fca5f0f792a3f99092a7c85",
        (("你的跑法很可爱", ("common.style", "style.generic",)),),
    ),
    ("text_data_dict.json", "231", "936"): (
        "d9786811ca614da14ed2d6115953acaa4265b6795fca5f0f792a3f99092a7c85",
        (("你的跑法很可爱", ("common.style", "style.generic",)),),
    ),
    ("text_data_dict.json", "232", "1257"): (
        "b4b73be1c5a947f35f4599711d858bc5b86106edb5a82f0390a583e45c8eea7e",
        (("力量就涌上来", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1260"): (
        "b4b73be1c5a947f35f4599711d858bc5b86106edb5a82f0390a583e45c8eea7e",
        (("力量就涌上来", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1263"): (
        "b699fdf8b5763f18042904a5b643536f37be7a73e22971ae47d5bf8ff282b6f8",
        (("主君身边的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1265"): (
        "b699fdf8b5763f18042904a5b643536f37be7a73e22971ae47d5bf8ff282b6f8",
        (("主君身边的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1310"): (
        "2e53d2c427b75c47108629b651bdbea1516257f271343daf4f915e076528e0e5",
        (("给了我力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1312"): (
        "2e53d2c427b75c47108629b651bdbea1516257f271343daf4f915e076528e0e5",
        (("给了我力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "136"): (
        "0b4405180b8d0b2234f1c4ae3f7438cad9a0421f927191c05d2eba4e5593780b",
        (("祭典的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "152"): (
        "51106a65bdbdf7a4feead303eb7291f96edd37a95e165c8de53d2edab47dd6af",
        (("化为力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "1579"): (
        "7c3860ce0c6f9910a12fa07e43037b360b971385ff7dbd38f33dbbe426e688d7",
        (("带来神圣光芒的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "349"): (
        "6edd2f188c6b24f516c203809bab4f4335d8a33433dd7950add96d1e876b62e1",
        (("把干劲也一起", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "232", "577"): (
        "6edd2f188c6b24f516c203809bab4f4335d8a33433dd7950add96d1e876b62e1",
        (("把干劲也一起", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "232", "645"): (
        "7be33cfa97a922e3bc448105a6a87273e8d9374a708e96a50cb0a4a5e3459b75",
        (("大贤者的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "759"): (
        "626f145d18b82919f9c6e858902cb46491bc558b82ed2b010935a957896ddbf8",
        (("储蓄力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "797"): (
        "7be33cfa97a922e3bc448105a6a87273e8d9374a708e96a50cb0a4a5e3459b75",
        (("力量加持", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "232", "911"): (
        "626f145d18b82919f9c6e858902cb46491bc558b82ed2b010935a957896ddbf8",
        (("储蓄力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "26", "20002"): (
        "c318d2d5b21a2f2c6a318b95dbe638eedd7c90ac7d51825fd656d3b088095644",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "26", "20004"): (
        "a69fe1f4f124168f47ca478801a3987fc3371aa32e37ff01644fef78c7b8440b",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "26", "20006"): (
        "c20cda835d66670c421c19e6e2bd1dcec2be6e2c985e8025cb0dcd2638e6a086",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "26", "20008"): (
        "fa62d3810922d2bf26dc2ca9e6ca171f6cba5535a37dfab813903825ed566c5f",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "26", "20010"): (
        "9d5347184aa7ad92cd1329f70b804e0d167e8675f2860806824b60fcd7077850",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "26", "20012"): (
        "398efc9983d114f29807b171ba0808a022337b68f735735fd344cc4ccc3f4c1e",
        (("赛马娘奖池", ("common.world.umamusume", "world.umamusume",)),),
    ),
    ("text_data_dict.json", "260", "1072"): (
        "112baa6ee57ecaa3b067eb856cb6f232e207edba1888d98c1b4d1a4d2edfb706",
        (("先行一礼", ("common.style.pace_chaser", "style.senko",)),),
    ),
    ("text_data_dict.json", "29", "411801"): (
        "248dbe80b1b420166d10640825b394bb5f11794ea8ed9e38097609eda71b6b7e",
        (("北九州短距离锦标", ("common.distance.sprint", "distance.sprint",)),),
    ),
    ("text_data_dict.json", "290", "11070203"): (
        "36ce91df234a95d5d774cc254ef40a82bfedad7e1db4f4cd47841373306f830c",
        (("大领放", ("common.style.front_runner",)),),
    ),
    ("text_data_dict.json", "290", "11160108"): (
        "da7fba8de2a5cdc010943772b3a3a3f286bfbadda17c852964b1110782fe7117",
        (("“力量”的跑法", ("common.stat.power", "common.style", "stat.power", "style.generic",)),),
    ),
    ("text_data_dict.json", "3", "22"): (
        "37990cd6c9f6bffce23c6620f0490f8e427212ce6193e47677bdbd3d48fe4959",
        (("预测印章", ("reviewed.system_label.6ccd7ac70ee8",)), ("印章按照", ("reviewed.system_label.6ccd7ac70ee8",)),),
    ),
    ("text_data_dict.json", "3", "41"): (
        "691f68643cf126cb8dffb47f216a14872d01dc084bf3a8fe9fa667473eb11616",
        (("三个印章", ("reviewed.system_label.6ccd7ac70ee8",)),),
    ),
    ("text_data_dict.json", "315", "1400031"): (
        "15b52d87a0219e0caa202fdadecc4a254ee820feaa421c2e4eca7f2f14a0d064",
        (("长距离移动", ("common.distance.long", "distance.long",)),),
    ),
    ("text_data_dict.json", "339", "53"): (
        "eedb7b69b2982e4ede4b98f58954ecb6e7fbb850a0cc1bd34769a585ad280a3e",
        (("体力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "464", "173"): (
        "924cbeab5e193720bcd0e3c86156947af2eeb3f5b00c9a28c49e371b4b53264b",
        (("全马力全开的干劲", ("common.state.mood", "state.mood", "state.motivation",)),),
    ),
    ("text_data_dict.json", "464", "293"): (
        "189d344732b78d316fe4d5c80f97efd67842736b0a9e23b6043fca87ab7a29bc",
        (("充满力量的甩汤", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "464", "297"): (
        "cbbcb92e9b228bfcb8b5bc137950545b46c9ef5e432fbe53a2723056e2738076",
        (("力量感", ("stat.power",)),),
    ),
    ("text_data_dict.json", "464", "309"): (
        "0ec1c18b807278609cf5280a4b4a830bdd5ada172124903f669a1e5c9151f8ce",
        (("充满力量的甩汤", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "464", "319"): (
        "1653cc8092b2384704f2ee914acdbf2e2fedd40ca4541f02936fa1d02949a12d",
        (("给了我力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "59", "8277"): (
        "16f4c557ed283c72184ac5f2477eebeca3486a41db8282b672c17d8569efd372",
        (("长距离跑者", ("common.distance.long", "distance.long",)),),
    ),
    ("text_data_dict.json", "59", "9100"): (
        "80f90705f6099e4bd89700e4825aecca213070ad2b47409c2c49ffa7bffd9acf",
        (("宝石之眼", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "59", "9137"): (
        "cd47f289d8e737c674f5f235e6a313449307f0c9547a2a0937714fa6684f25ac",
        (("黄金红宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "59", "9180"): (
        "c2ba3018d3fa61f77847dfd6bd837d9aac7a503bc0974a8e30da38b424f37e24",
        (("荣誉先驱", ("reviewed.skill_name.a280593f3925",)),),
    ),
    ("text_data_dict.json", "65", "100608"): (
        "ed3b9f793a09e57e18f509cc037b315e259078f034273db214d50701c7370417",
        (("比赛开始", ("race.generic",)),),
    ),
    ("text_data_dict.json", "69", "8004"): (
        "77b28a9f520b9397c2952ca96efcb3146e2de90dab625fd0ee43ae52f4f4f2dc",
        (("终盘追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "75", "30286"): (
        "9adba16eda945f18a1399598f7a6e756d9bdb319e50c35920293a8d3019d41df",
        (("吉兆招福", ("character.identity.1083", "character.symboli_kris_s",)),),
    ),
    ("text_data_dict.json", "76", "30236"): (
        "0b8668b704405c4c3268c2b3c1ee54e87c68e4df5625a61c4e386ebfd849e670",
        (("飞翔的强击", ("character.identity.1091", "character.vivlos",)),),
    ),
    ("text_data_dict.json", "88", "20046"): (
        "6ec8f1bdb5ebe9ff0a5ba66e76a57c41fe24c2474c343037f67d65a72951d666",
        (("掉落在草地上", ("surface.turf",)),),
    ),
    ("text_data_dict.json", "88", "20078"): (
        "679ecbd90907462e66c0f3efeeb63c877413f8962d1cff99b1358673ed4d5c11",
        (("スピリチュアルパワー", ("common.stat.power",)), ("逃げないよう", ("common.style.front_runner",)),),
    ),
    ("text_data_dict.json", "88", "20087"): (
        "ebfef732425aa984774ddad82e975497996e193aebe628dee118007e44a22f14",
        (("给人力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "20089"): (
        "46f0c4cfc4930a7063c3b0b1dadf18c9b32d4caceb9c2832fc44bef33763f8b4",
        (("你们的力量", ("common.stat.power", "stat.power",)), ("力量被夺走", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "20091"): (
        "d64fc561024b62c2c518f175cd38dda1acbd8cd08a7a671b22023bba01502b3b",
        (("奔跑的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30008"): (
        "fc7d9e89e36aa5bf4942441e2625048e3ca9fd39b470deb67562b3844f00aba2",
        (("发起追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "88", "30012"): (
        "57060a725d66ab9d0f18a6b04423c2cbe148cbba8f44e65fe4b8f2fc385f5dbf",
        (("热意追赶", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "88", "30027"): (
        "063f4ecc23e259d702bf920fda5f8bc5e17ff51938e10ae59b1f780bc400992e",
        (("充满力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30028"): (
        "7818f03754a7efb322fb03b6f58a7c6c7c056b753f35b31a74a99bbbd2f8e32d",
        (("耀眼宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "88", "30032"): (
        "28aabb7eda604b88f91e958e54b14dd80e9be3d36e94eb3f5a82405ebfd9d580",
        (("将力量凝聚", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30039"): (
        "1fdebf20326aa6749a7fb157de704c52022b8e4981f48702a361bbd12648a893",
        (("自己的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30065"): (
        "437b17c34ca2a4ed4e54f39d3d7cdcb539c65a7ae2a9c88dd259345634eec51d",
        (("你的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30084"): (
        "e6bd76b87f0b16cbf3f72ecbdfb5bb2d41472effbb651c5d87533a9a10329740",
        (("先行动", ("common.style.pace_chaser", "style.senko",)),),
    ),
    ("text_data_dict.json", "88", "30085"): (
        "2e08ab0e98c6406e943cb0076834ca086271950eca69f3dae91bc1d37b07bc57",
        (("充满力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30096"): (
        "aea6fe096407632e50de09834affbce0615191bcae941dcc5f5a8eb706007472",
        (("转化为力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30102"): (
        "35a177d4d5a83b48114e27fa79be0f4c23470f610a9ada95d1646cfaf46cd389",
        (("比赛开始", ("race.generic",)), ("比赛规则", ("race.generic",)),),
    ),
    ("text_data_dict.json", "88", "30109"): (
        "978bbae95155d4da93f4b0b194605e52747a55336d05e2d6a706d82757950002",
        (("崇拜对象的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30121"): (
        "2ecd69dab03602cf75bdaa5d06685d5214e86514b9fa324b0bc235e2901f5058",
        (("保存的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30139"): (
        "74d096aa0bd5e136e0b11cf843f29c2e0f5d5777155df5d2b29846ba3b30a416",
        (("小跑追赶着", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "88", "30143"): (
        "105a8e4727734b5fb25f44fdbc3c12c20a47a08cf6b516fb56a1473fb816ff53",
        (("自己的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30154"): (
        "0f2a9e7ac47e2867862b7c700ed44d26a65db73fca16c63232cea53308f91027",
        (("像宝石一样", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "88", "30160"): (
        "9e457c3e24e910f74dc742e3118d23336cb3178a65d1ba998e90fa37bda7f8d4",
        (("当代赛马娘的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30176"): (
        "e0b9b6e230cebdb9249fd958d529d1c5d4e77377c72b620a00fcdf26a64ee0d3",
        (("差し上げたい", ("common.style.late_surger",)),),
    ),
    ("text_data_dict.json", "88", "30177"): (
        "b89da89c63c649ee9240817bf106bcc3b74eca9e03c775edb0b96a5a2a0c6a9c",
        (("勝負根性", ("common.stat.guts",)),),
    ),
    ("text_data_dict.json", "88", "30179"): (
        "d84469ff6f1940fd6b42b65e4db72431167008fe372102a515e0eca200dd4d0d",
        (("日差し", ("common.style.late_surger",)),),
    ),
    ("text_data_dict.json", "88", "30188"): (
        "21472b3a7cff29cbeca33ff42a98d3481ea6a36a649d3a5a66f2c92d1cf6a47e",
        (("私のやる気", ("common.state.mood",)), ("パワーを与える", ("common.stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30199"): (
        "e76383ec6eba19205e57b10d7b601db660b15d39bd6b7533ebea3b7710da0db7",
        (("差し入れ", ("common.style.late_surger",)),),
    ),
    ("text_data_dict.json", "88", "30223"): (
        "433472474e0c459ba3c56f9d194426854f34cc8df74ea8e3b4d3be37377abfe8",
        (("差し出した", ("common.style.late_surger",)),),
    ),
    ("text_data_dict.json", "88", "30291"): (
        "ce0f0c57c4340972bdfc4408e79f479ad841373a7c413bf26e9bbfa29d2da430",
        (("斑斓的宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "88", "30302"): (
        "b9d772d0d0a49c6c06ef62837365f9a985ce65510253748d00617b6dbcb486ac",
        (("宝石一样的马娘", ("currency.jewel",)), ("拿起宝石", ("currency.jewel",)),),
    ),
    ("text_data_dict.json", "88", "30304"): (
        "5b1890f36723d29f8c8ff690e1317adb7729f764fdea341e673f5b0103908c48",
        (("被她追赶", ("common.style.end_closer", "style.oikomi",)), ("去追赶她", ("common.style.end_closer", "style.oikomi",)),),
    ),
    ("text_data_dict.json", "88", "30311"): (
        "2b2dfd36370994a1e67bae7ab51aed93b74f6c88bbb45a622c9b32a5964c06e8",
        (("自身的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "88", "30313"): (
        "7c83183cd85f39bb8a688e16f5a0f11b089a56612905e97a84ea098e255299b8",
        (("亮出底牌", ("reviewed.skill_name.46ce9dcd16db",)),),
    ),
    ("text_data_dict.json", "9", "1131"): (
        "4aaebb5a3569fdfcd85336f38ba345582b65a5b478d42fac0e7925eaa71dc5e2",
        (("10英里", ("common.distance.mile", "distance.mile",)),),
    ),
    ("text_data_dict.json", "92", "41040007"): (
        "4cc4d7e98990117851118c570a3e15a7ef08c8563aecf8dc75d6a1ab715281d5",
        (("我的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "92", "41053003"): (
        "3156dfb40d9844950988ddaefa0d73432c8da0bd524c4edd395fbfd1376553a1",
        (("梦想的力量", ("common.stat.power", "stat.power",)),),
    ),
    ("text_data_dict.json", "92", "41067004"): (
        "f535bdf20452464a7998689428f849fe2b20f3aaa235dfb01f51f8911add3e9f",
        (("与宝石的差距", ("currency.jewel",)),),
    ),
}


def verified_item_alias_spans(
    source: str, term_id: str, *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> tuple[str, ...]:
    path = tuple(map(str, json_path or []))
    prose = _VERIFIED_PROSE_ALIAS_SPANS.get((str(source_path), *path))
    if prose is not None and hashlib.sha256(source.encode("utf-8")).hexdigest() == prose[0]:
        spans = tuple(
            span for span, rule_ids in prose[1]
            if term_id in rule_ids and source.count(span) == 1
        )
        if spans:
            return spans
    if len(path) != 2:
        return ()
    if source_path == "text_data_dict.json":
        record = _VERIFIED_ITEM_ALIAS_SPANS.get(path)
    elif source_path == "character_system_text_dict.json":
        record = _VERIFIED_CHARACTER_SYSTEM_ALIAS_SPANS.get(path)
    else:
        return ()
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
