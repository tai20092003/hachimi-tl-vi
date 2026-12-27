"""Verified display restrictions in exact pinned Skill descriptions.

These ASCII angle-bracket gameplay labels are visible text, not Unity/TMP
markup. Scope translation to all 75 source-proven keys and complete SHAs.
All other runtime tags remain literal.
"""
from __future__ import annotations

import hashlib
from typing import Any

_VERIFIED_TAG_TRANSLATIONS = {
    '<中距离/长距离>': '<Medium/Long>',
    '<中距离>': '<Medium>',
    '<作战·先行>': '<Style·Pace Chaser>',
    '<作战·后追>': '<Style·End Closer>',
    '<作战·居中>': '<Style·Late Surger>',
    '<作战·追赶>': '<Style·End Closer>',
    '<作战·领放>': '<Style·Front Runner>',
    '<先行/居中>': '<Pace Chaser/Late Surger>',
    '<先行·中距离>': '<Pace Chaser·Medium>',
    '<先行·英里>': '<Pace Chaser·Mile>',
    '<先行·长距离>': '<Pace Chaser·Long>',
    '<后追·中距离>': '<End Closer·Medium>',
    '<居中/后追>': '<Late Surger/End Closer>',
    '<居中·中距离>': '<Late Surger·Medium>',
    '<居中·长距离>': '<Late Surger·Long>',
    '<泥地>': '<Dirt>',
    '<英里/中距离>': '<Mile/Medium>',
    '<英里/长距离>': '<Mile/Long>',
    '<英里>': '<Mile>',
    '<追赶·草地>': '<End Closer·Turf>',
    '<追赶·长距离>': '<End Closer·Long>',
    '<长距离>': '<Long>',
    '<领放/先行>': '<Front Runner/Pace Chaser>',
    '<领放·英里>': '<Front Runner·Mile>',
}

# Exact source keys and SHA-256 from e7776e4e pin.
_VERIFIED_SOURCE = {
    '101351': ('a8d6924bfeb1e2ae3174c176b819dc356545f0804375c4da18fbb3f88f52c82d', '<居中/后追>'),
    '101371': ('9dd543a68dd6c7c1fb87cc4b4136741f2376d3b4722891bbf82fe20cdf01ccc9', '<中距离/长距离>'),
    '110491': ('1be24c0523e3d2c199eacf16231dd0e2800f8032b2ca35a843ff99544eeacad2', '<中距离/长距离>'),
    '111241': ('ec7f8dfd0b6384edab6ce10c748ff116ba574b2ca937671bafd85265511b8199', '<作战·先行>'),
    '120101': ('19ab610618b216c230dc11f53ca1ae3acb2923ba0c02fd4624b56365ef25ab60', '<作战·先行>'),
    '202611': ('f6773cb618dda8c94efde641ca9dc13ed96d576d56f6aa3ed902c70a4d2c553e', '<作战·居中>'),
    '202891': ('822e0b3ba861ed40ba57abfd697fdfb4f5b5ff16af63591f16f6c6915d9112ef', '<作战·后追>'),
    '203231': ('b06601f230cf85bc59b1feb433e80d3354082b4caa1fe2a85d77e1ef95a30365', '<作战·先行>'),
    '203701': ('3ee160d94d7e7018e2c7411acb87552ed76a436d439d3ab3c2396438fa49d09a', '<先行·长距离>'),
    '204012': ('a1e19ab3d22d79e1b2906e4167eafb07de6ba517c92972e0bc4622bff39181d3', '<作战·先行>'),
    '204021': ('84e47bf3f7ee73d9db6ca6c4edfe7216ebede0a45403c6309dbf68914168bda8', '<居中·长距离>'),
    '204022': ('1a23e1b676515a0594ef9cee3abb11a049fcd21bc7294c9ae854e5a8f8bf0ad0', '<居中·长距离>'),
    '204031': ('eeb38faf5176b83fbc2db10e93e25da1f3e7b4050a93b6e5436db4e9bfd32ffe', '<中距离>'),
    '204032': ('635699ed88d2ff693d74803140d391c5f727bec7f3732f018b4ac1be3a50a37d', '<中距离>'),
    '204041': ('d2835a220b73d1d081d5963dd331cf63ad62d86e4f7d6a503f672f03d8329b8e', '<中距离>'),
    '204042': ('0ccf24d72923ccbc160f9c0c9ca915e6804ade70b0c0e21030c6bb8f67c3d312', '<中距离>'),
    '204061': ('890ea0dc526baced5d803e5906b0967201d917ed441f1d78dc2f94d521fb5a25', '<后追·中距离>'),
    '204062': ('71610d3b1d5c1496005c2876c9bd5239eaf4f7c83b4ff31bdaecbc594245e8a9', '<后追·中距离>'),
    '204081': ('5aaad9ce683577645d28bb1195bcb10e8ecf23f2e7ce4c6b27f4a8a0db745ad7', '<作战·先行>'),
    '204082': ('6d7a9f740543ca198896b0ebccdf04c61dbd4d3ebe6824b30788edb6398c0040', '<作战·先行>'),
    '204092': ('8c539ef776e3e4a8f396fb5551e6c9f8556eed5cee04725854c50cd8815f1b76', '<作战·领放>'),
    '204101': ('7d8a20b77a2381a9f26d2655c097b0dd7ab45dcce47e5cf6ebd5eec1b06721a9', '<泥地>'),
    '204102': ('09fe903fbd62b1f96795bed5fd48c0e908f6f57c99b0ceef17645ef825ed3433', '<泥地>'),
    '204111': ('c3b286dffd6cc8c4a2be1ff07b0ccc2a483efd7ac6aa52432c1776d332835c7c', '<先行/居中>'),
    '204112': ('8281a50fec3684724bc8567853dcbf2157e5c04dfbee4cd4de40bf653ec354f1', '<先行/居中>'),
    '204131': ('dd4942fa4ac606c710337139926e26b1c8e5703b78f5647828425f8b7e6a1830', '<作战·居中>'),
    '204132': ('2d136eade149ca5ec7956c2b014a286fe1c3e24f5bc1c0c93e6de959ded9af5c', '<作战·居中>'),
    '204141': ('47e71d9d964b7af77b70f0de8b94543895679ac74acde6085e2c976fcb890f10', '<中距离/长距离>'),
    '204142': ('42032140ee119acbdc27fe5a4a1f9d4e021dcb279cc0982f315f0c9b16c6edb3', '<中距离/长距离>'),
    '204151': ('fb14d11651a100d281eec97fb3a53f23dcc3478c32d9cf1d570def2ee845b480', '<作战·先行>'),
    '204152': ('3f189d0cdda495e41824f71980ae6bf79603a1476089a0c6511e71e19d7259eb', '<作战·先行>'),
    '204161': ('adce3a2eb382ae665e805cb2d6444e7caa1a706ec6f6e7434aa81a7cd12f23ce', '<领放/先行>'),
    '204162': ('2c2668e9023d17ddcf054b01205031b4ad568d56a713c43de606917dc2959388', '<领放/先行>'),
    '204172': ('2f47e67cca5b5eedfceea16dbd1d6929c89e0ccaa70070e262651e086328a62a', '<英里>'),
    '204202': ('5d29242e159c0af4cc0d4342fa0606de9454fa7f83e14ddd53337436c9a87fe7', '<中距离/长距离>'),
    '901351': ('f01d2fe88835e23e56ccfc4487e705bf297a4dae1a22336c639903a5ff0359af', '<居中/后追>'),
    '901371': ('e8c098352ce9265096443d8300e6064f9e3402f3b2da8802fd9c1b95d8251b65', '<中距离/长距离>'),
    '910491': ('e8ba5863fd35e023801f9391c40794bf9683fe7a6feb0e29e2e0bb0cf04daba0', '<中距离/长距离>'),
    '911241': ('ef782201963709871bdc166ccc4ab3bd807062a6baf6c47a513cf4c71e1ac992', '<作战·先行>'),
    '920101': ('994468e1328e049b3b5e43d7a422fef1e3bf5ff2058816eda5f77344989fd35a', '<作战·先行>'),
    '91101351': ('c6504e5d43abf9aaa1ccc15d89c919e36c8a368fe5cc7a14d283fe763bafee99', '<居中/后追>'),
    '100402121': ('104d7f2ad664dcd3e8edd9a8b8220d01c42045d27fc569745f95c2ce1ee90223', '<领放·英里>'),
    '100603111': ('93894c990dee56940a29cbf6fd12a133d781019fa2dbf75166d4e864c35e47d9', '<英里/长距离>'),
    '100603211': ('5886358b480e4c3a01980f8f972efc080b5b4091681eb48a0d71109a39ed512f', '<先行·长距离>'),
    '100603221': ('e7c7f88a896049d292ffd333ec236fbe5b700de68ebd9115f3dc786852610170', '<先行·英里>'),
    '101003111': ('124d6efaf9bf7e3e8419a30fb6b18fa731b7a280f7113c6f5f3e47aaeb854ca4', '<作战·先行>'),
    '101003211': ('9552079716310fb4278bfebe98406ebf994d78bc92096645a56ed5b0a6ca736a', '<先行·英里>'),
    '101701121': ('b6de530b996e11251fe6f1353cdbcf03a8975a70f311040dced84c85346bf42e', '<长距离>'),
    '101802221': ('f61ac5058aac35dacfcd99dec1fcc00e7d4ed6cd32127734cdc8bb4f8a520e44', '<英里>'),
    '104902111': ('0f4133fcd37fa857499e68419db25869060d747ccbe40f87459cdc86d8abbdd6', '<作战·居中>'),
    '104902211': ('c322cafca620f3bb089ea924c6b3dd95465ef1dd83c8f20e79a9a84cedaef725', '<中距离/长距离>'),
    '105602121': ('7645e8c9940e8e70f50a45d35d8caed1952bcf0d6a31b96d205da3064cece9fa', '<长距离>'),
    '106302111': ('b9f2833b0ed2a123ee929184de40cdccfdf92b5614a84abc4767bef975d9a951', '<英里/中距离>'),
    '106302211': ('f9dd51ce14e9185ba3d887b4d73836c7819bb73d901115c4af11e5e9e405aa00', '<作战·先行>'),
    '107602111': ('7a936f201cfa56f0b766547198fb996dd85a62b327daaaf5928af65dcbfec6ea', '<中距离/长距离>'),
    '107602211': ('8290b695b3260c85adad25a1f271f82990d639b6da5547c22766cd7210ba8c05', '<居中·长距离>'),
    '109301121': ('4b89945bfa003048b800aecba37424641b6103191459877ce56eea11dfae1023', '<先行·英里>'),
    '110002111': ('9ea90eac09fc5ebc4ab1793f192223284b888dd6faf3d9474bc1a9fd17692456', '<泥地>'),
    '110002211': ('33ee74b11523c6112d9989328c85d5e5416dd577c5c24ba10f36efa53d7c1968', '<先行/居中>'),
    '110202111': ('29ae21476571643db8fb03c3d817aaf2cdf4b39fb3e1e5a05dfcef458488f6a1', '<中距离>'),
    '110202211': ('b608732485c006f01b1b533705941a273e786a34e97aef5f78b559e4809eacbc', '<作战·先行>'),
    '110301111': ('6ae46f71b2cfc22148bad115ea737272e72ca4ffe7019f29933c90c5d4d96f1f', '<先行·中距离>'),
    '110301211': ('3c4166285841bf7a661c41fb7cda68edea6ad6f35745750f4a7d6868b8399372', '<作战·先行>'),
    '110901121': ('e568ffcdcdf45363900ad90a1ba18a31dc653cf6f13e4e907f7c993044705531', '<先行·英里>'),
    '111401111': ('a30bcfcac77039773fa4cc6b4f391324cc216d21893db2cd2b17e058b87bb60e', '<作战·追赶>'),
    '111401211': ('1181cb384aa61efd7c8acf7c50ba8e8771ac4e59237ce8a29ee5d2dc43d31f70', '<追赶·草地>'),
    '111902111': ('78db8e9016bc580531cc3a135f63e27c2e6b210228a7e188745653d58127ffa3', '<追赶·长距离>'),
    '111902211': ('b15c5c2cdeff64f1a9b094df3fb3c7e618a999eb7bdf0781a6289d28906dc35a', '<追赶·长距离>'),
    '112402111': ('13e7dd96e9416a5c777ff91529269ee31f76633ae81272600e0e1de3488bb4c8', '<英里/中距离>'),
    '112402211': ('44240c2a069dfba8a01b469c6621021da76dc4d3770d8381300249355eb39881', '<作战·先行>'),
    '113501111': ('45070bc8211efed4c0c4ee7c4202859951652eb366269d0de074b5a691cde0f1', '<作战·居中>'),
    '113501211': ('82f3234a49254c983cb065e9d2107ab717eb9e97b1d17398d0997b3e54a226a6', '<居中·中距离>'),
    '113501221': ('aa634d94a9d15c53ef173b2bf3af4a91aa675937939d6bb994ef3524a7d81e10', '<居中·长距离>'),
    '113701111': ('6a09a227a91da27dc6cd61104494b7446a6e9b2aed1e5dee466eb028720e06fb', '<作战·领放>'),
    '113701211': ('52d80e0006362ebe00809efd70562442ffa3a91a57330b0b54443bfd2e3839a2', '<作战·领放>'),
}


def verified_skill_restriction_tag(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> tuple[str, str] | None:
    path = tuple(map(str, json_path or []))
    if source_path != "text_data_dict.json" or len(path) != 2 or path[0] != "48":
        return None
    record = _VERIFIED_SOURCE.get(path[1])
    if record is None:
        return None
    fingerprint, source_tag = record
    if hashlib.sha256(source.encode("utf-8")).hexdigest() != fingerprint:
        return None
    if source.count(source_tag) != 1:
        return None
    return source_tag, _VERIFIED_TAG_TRANSLATIONS[source_tag]
