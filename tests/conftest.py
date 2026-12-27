import pytest


@pytest.fixture
def unverified_bridge_fixture():
    return {
        "id": "curation.bridge.synthetic-unverified",
        "zh_cn_exact": ["待核实的技能名"],
        "mode": "defer_until_canonical",
        "evidence": [{"note": "Synthetic test-only unresolved identity."}],
    }
