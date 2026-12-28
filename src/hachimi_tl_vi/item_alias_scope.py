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

def verified_item_alias_spans(
    source: str, term_id: str, *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> tuple[str, ...]:
    path = tuple(map(str, json_path or []))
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
