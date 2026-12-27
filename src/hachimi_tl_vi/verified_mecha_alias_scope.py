"""Exact pinned named Mecha scenario/robot contexts; no generic Mã Nương relaxation."""
from __future__ import annotations

import hashlib
from typing import Any

_VERIFIED_MECHA_SPANS = {
    ('localize_dict.json', ('SingleModeScenarioMecha194045',)): ('ec29f3ac36a45ee38aa163ecca117fc2b9457de23a6b8b67f3aebf9a8128be8d', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('localize_dict.json', ('SingleModeScenarioMecha194057',)): ('22086f776934da6550e15c34f876d95068dfd51d36abfba9bd9e79d1fbd112a1', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('119', '9')): ('168a5ae66343442b63ab4bd39ee1ee47f4063d7cf4b4979b22e574540e008c61', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('120', '9')): ('03568a8ece876de23aa2714308de226c4289f3902cf6aa19bee1a7101bca37a3', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('130', '335')): ('532e09e8ca1cdaf16729fc31989c1717b0838e56be4c85480d52f6c904a07eea', '机械赛马娘明星', 1, ('world.umamusume', 'common.world.umamusume', 'world.umamusume.shorthand.text130', 'common.world.umamusume.training_shorthand')),
    ('text_data_dict.json', ('131', '331')): ('51057f7cfb8801896500aa2285c1a0420f26c0cfea77be1dcb986ee569b1e7d5', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('131', '332')): ('cb06616705eed7711613081153cf61a640715b541bcfd975d0d8bc91f8cdee45', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('131', '333')): ('ca1805cf238f74346708af400b2fd483e07e78fd22bb0a0ddd7994e2d23b9ade', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('131', '334')): ('035f6842d1a4293d3a02bd7079156ae1ff2c9b1ba6626f1d3dc24108cee694f8', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('131', '335')): ('4574938e03fb7a24e7a269591ffbe9ac2336ca79a0d1140986db16aa052d0b4d', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('131', '336')): ('9961d2cd4a00e97c5226191df80480e5b09fd419d3026898f9de1c1bb26abd54', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('14', '200801')): ('330f915590f39160862e1e80b54b302d0cbf2ebc47adf4125006c9649124a55e', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('14', '200803')): ('41e37f8e7e736dfcbb71071939e57586d830c5db456bad84c04a1844a84def25', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102101')): ('23486e00e625764995ce83e960d2672cce7c2ca1fa1c0d6fba444a12cbf16e95', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102102')): ('23486e00e625764995ce83e960d2672cce7c2ca1fa1c0d6fba444a12cbf16e95', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102103')): ('23486e00e625764995ce83e960d2672cce7c2ca1fa1c0d6fba444a12cbf16e95', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102201')): ('51a5df6a367188035b9469d1cab6e280fc47028dc74f66b8062ab246172ff69b', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102202')): ('51a5df6a367188035b9469d1cab6e280fc47028dc74f66b8062ab246172ff69b', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102203')): ('51a5df6a367188035b9469d1cab6e280fc47028dc74f66b8062ab246172ff69b', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102301')): ('852108db9dd687b27790b981b0577bd509a6f8670140ce93b116f3fe90c5851f', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102302')): ('852108db9dd687b27790b981b0577bd509a6f8670140ce93b116f3fe90c5851f', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102303')): ('852108db9dd687b27790b981b0577bd509a6f8670140ce93b116f3fe90c5851f', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102401')): ('1542ac8814e919f8a0cfa1c5d5a41dd8ac685380892bde68f2ff95d084a5894c', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102402')): ('1542ac8814e919f8a0cfa1c5d5a41dd8ac685380892bde68f2ff95d084a5894c', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102403')): ('1542ac8814e919f8a0cfa1c5d5a41dd8ac685380892bde68f2ff95d084a5894c', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102501')): ('5c9576caf7d0c77b139e96d22dca73d1467cbea807b17b8588e23ec7854e75f6', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102502')): ('5c9576caf7d0c77b139e96d22dca73d1467cbea807b17b8588e23ec7854e75f6', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('147', '3102503')): ('5c9576caf7d0c77b139e96d22dca73d1467cbea807b17b8588e23ec7854e75f6', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('15', '200801')): ('0139deb73336769a8fe7f30ad7fad01914d832c1117297c56a0167a6dd97d201', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('15', '200803')): ('73c5805b0fe5ef33afa87705b5c96dfaa957ed4015cf2feacc4a76cf568d57ee', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('181', '400009100')): ('642fe8b2d623b27974d988809ad1247104181a953c6348c52864cdaa77444ae7', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('187', '738')): ('767c36e94087fb564008e35ec62dbf8ca580a67291f8aaa718a1d3635a3878ac', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('237', '9')): ('b7fde23d60afa658140c0abe17666d42b3b62888bc303006d7fe90485dff8269', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('252', '1094')): ('ffc07b377468d10d748962e2df23ea222321fd322bfeb18c7af8e5110c0ca9fb', '机械赛马娘', 2, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('389', '9001')): ('1e9e7633cf54fcb877377920b8ed616bd7407839f59369bda2244ba8ca7091f0', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('453', '2008')): ('1d8080b2dd24814e4c18a802573d335f256473b1dca0323a56190137ce94f3ff', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('63', '258')): ('e8a14cbc14a7345e54a1e0336d5a704de9a1986f6de9c8bdcbaf1a4f4295f0ad', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('63', '260')): ('1be4abb9220756b552120a2f0065093886f50957fc3c9ce977d7c382260354eb', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('63', '262')): ('3719c37142cbaf3706d0a6f86c6760904d41a6cd64b17d9316aee609bfb2c2f6', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('65', '320008')): ('45ff652b8a3900a3465d3da87e9ad832d81ad57f9de3797c6ab911a3c5c76b2e', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('65', '509101')): ('e762f5253be51a9437cb3d22c2bdcb112589a16f8b9055e88f90e059c60c2838', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('66', '509101')): ('9568c054c8aeadfc796f7ae63e211d854441386ba14aa533c6234c6c7f1584ba', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002179')): ('a5a967448d521fb3bb04c1f24af88180f4ac46d27dcb179878b11a0e835c82ec', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002180')): ('2265e8000f3ad055ca44ef3680bd5171cb3a54b3e9fd8101e05a9f38dc7b2460', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002181')): ('ccf2f47dd8a7be554dc058f350e7823d33c1f4512f5328c3de55532a7581ce38', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002182')): ('883595c1b12e95f1982085d5edc10ddb0d910a387cab56a3d5345da21a7d1b79', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002183')): ('a240b7c7aa4a7181c1dabd5d9804b30a068b69da52c1783af806fdab3eca2097', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002184')): ('ae5e4b8950fa8afaf3cb06c6e7beac1f751abc01510ef2b525033f8d3b9d1e1f', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002185')): ('94be746ac896a615f18b766615b33be797ca3bf93ad6e33955093b8a99ab3e8a', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002186')): ('b28db5fc6fd1196aae39cbc8b2c242a116d363f06663888df46554c94fbab54f', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002187')): ('27a5b36a06aa1b0c37e6c85cc486d3c891f72e22465f4adea62bc48980ee9c5b', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002188')): ('3a69c3e2025e6a507d3f819c9a40e059702bfde5097146a2554bc26aa5b6741d', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '1002189')): ('94eb642bd25066a76be4bca534ca0eca177e43e5e2c524ad064e8fd7ede86c89', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200216')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200218')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200220')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200222')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200224')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200226')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200228')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200230')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200232')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200234')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('67', '2200236')): ('ab2a5945279cc8377756e840568d1f76625dfb9aaef4e11455948bb9d93bf831', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
    ('text_data_dict.json', ('70', '30163')): ('86e2940c673d9afa30488833d80b84648659065391d64f42381444c0fc48f366', '机械赛马娘', 1, ('world.umamusume', 'common.world.umamusume')),
}


def verified_mecha_alias_spans(
    source: str, term_id: str, *, source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> tuple[str, ...]:
    record = _VERIFIED_MECHA_SPANS.get((source_path, tuple(map(str, json_path or []))))
    if record is None:
        return ()
    fingerprint, span, count, ids = record
    if (term_id not in ids or hashlib.sha256(source.encode("utf-8")).hexdigest() != fingerprint
            or source.count(span) != count):
        return ()
    return (span, )
