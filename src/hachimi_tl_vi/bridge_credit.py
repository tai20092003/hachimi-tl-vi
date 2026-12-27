"""Exact source-credit corrections backed by official Lantis/Cygames metadata.

The bridge contributor is still credited in SOURCE_ATTRIBUTION.md. The source
corpus, fingerprint and attribution are preserved. Only the appended non-game
credit is omitted in the localized in-game credit field.
"""
from __future__ import annotations

from typing import Any


# Each tuple is the complete pinned source and the reviewed credit translation.
# Matching a path or a translator name alone is NEVER sufficient.
VERIFIED_CREDITS: dict[str, tuple[str, str]] = {
    '1155': (
        '作词：佐藤遥 (Cygames)\\n作曲・編曲：長谷部翔 (Cygames)\\n译：yingyingyingqwq',
        'Lời: Haruka Sato (Cygames)\\nSáng tác・Phối khí: Sho Hasebe (Cygames)',
    ),
    '1156': (
        '作词：市橋卓也(Cygames)・佐藤遥(Cygames)\\n作曲・編曲：市橋卓也(Cygames)\\n译：yingyingyingqwq',
        'Lời: Takuya Ichihashi (Cygames)・Haruka Sato (Cygames)\\nSáng tác・Phối khí: Takuya Ichihashi (Cygames)',
    ),
    '1175': (
        '作词・作曲：池田健仁 (Cygames)\\n编曲：塚田耕平\\n弦乐编曲：市桥卓也 (Cygames)\\n译：yingyingyingqwq',
        'Lời・Sáng tác: Kento Ikeda (Cygames)\\nPhối khí: Kohei Tsukada\\nPhối khí dây: Takuya Ichihashi (Cygames)',
    ),
    '1176': (
        '作词・作曲・编曲：梯拓哉 (Cygames)\n译：yingyingyingqwq',
        'Lời・Sáng tác・Phối khí: Takuya Kakehashi (Cygames)',
    ),
    '1177': (
        '作词・作曲・编曲：Lucas Nainemoutou (Cygames)\n译：yingyingyingqwq',
        'Lời・Sáng tác・Phối khí: Lucas Nainemoutou (Cygames)',
    ),
    '1181': (
        '作词・作曲：池田健仁 (Cygames)\\n编曲：加藤庆久 (Cygames)・池田健仁 (Cygames)\\n译：yingyingyingqwq',
        'Lời・Sáng tác: Kento Ikeda (Cygames)\\nPhối khí: Yoshihisa Kato (Cygames)・Kento Ikeda (Cygames)',
    ),
}


def normalize_verified_bridge_credit(
    source: str,
    target: str,
    *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> tuple[str, list[str]]:
    """Return a structural comparison view, never a mutated source record.

    Only exact, independently verified full credits may lose their final bridge
    metadata separator. Keep the real credit lines' separator style, wording and
    creator identities unchanged. Other contexts stay under normal QA.
    """
    path = tuple(map(str, json_path or []))
    if source_path != "text_data_dict.json" or len(path) != 2 or path[0] != "17":
        return source, []
    record = VERIFIED_CREDITS.get(path[1])
    if record is None or source != record[0]:
        return source, []
    if target != record[1]:
        return source, ["verified_bridge_credit_mismatch"]
    sep = "\\n" if "\\n" in source else "\n"
    prefix, credit = source.rsplit(sep, 1)
    if credit != "译：yingyingyingqwq":
        return source, ["verified_bridge_credit_source_mismatch"]
    return prefix, []
