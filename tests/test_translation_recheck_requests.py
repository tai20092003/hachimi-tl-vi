import json
from pathlib import Path

import pytest

from scripts.build_translation_review_plan import _prior_is_resolved, TRANSLATION_REVIEW_POLICY_VERSION
from scripts.translation_review_common import (
    RECHECK_REQUESTS_PATH, batch_item_context_matches, context_snapshot_hash,
    item_scoped_context_hash, item_scoped_policy_hash, load_recheck_requests,
    text_fingerprint,
)


UID = "zhcn:" + "a"*24
OTHER = "zhcn:" + "b"*24
SOURCE = "原文数字7"
PATH = "text_data_dict.json"
JP = ["128", "1"]
TARGET = "Mục khác"


def record():
    return {
        "request_id":"verified-numeric:"+UID,
        "uid":UID,
        "source_path":PATH,
        "json_path":JP,
        "source_fingerprint":text_fingerprint(SOURCE),
        "scope_version":"numeric-v1",
        "prior_current_fingerprint":text_fingerprint(TARGET),
        "reason":"Native numeric mismatch newly detected; new review needed.",
    }


def write(root, payload):
    path = root / RECHECK_REQUESTS_PATH
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(payload),encoding="utf-8")


def scope(root, uid=UID, source=SOURCE, source_path=PATH, json_path=JP):
    return item_scoped_context_hash(key=None, uid=uid, source=source, source_path=source_path,
                                    json_path=json_path, locked_terms=[], community_terms=[],
                                    recheck_requests=load_recheck_requests(root))


def item(uid=UID):
    return {"uid":uid,"source_text":SOURCE,"source_fingerprint":text_fingerprint(SOURCE),
            "source_path":PATH,"json_path":JP,"key":JP[0],
            "current_text":TARGET,"current_fingerprint":text_fingerprint(TARGET),
            "item_context_sha256":None}


def test_exact_recheck_scope_invalidates_only_matching_uid_source_path_and_fingerprint(tmp_path):
    old_global=context_snapshot_hash(tmp_path)
    old_policy=item_scoped_policy_hash(tmp_path)
    assert scope(tmp_path) is None
    write(tmp_path,{"schema_version":1,"requests":[record()]})
    assert context_snapshot_hash(tmp_path)==old_global
    assert item_scoped_policy_hash(tmp_path)!=old_policy
    assert scope(tmp_path)
    assert scope(tmp_path,uid=OTHER) is None
    assert scope(tmp_path,source="原文数字8") is None
    assert scope(tmp_path,source_path="other.json") is None
    assert scope(tmp_path,json_path=["128","2"]) is None


def test_request_reopens_prior_once_and_new_accepted_context_resolves(tmp_path):
    prior={"policy_version":TRANSLATION_REVIEW_POLICY_VERSION,"context_snapshot_sha256":"global",
           "source_fingerprint":text_fingerprint(SOURCE),"current_fingerprint":text_fingerprint(TARGET),
           "action":"keep","confidence":"high","item_context_sha256":None}
    args=dict(context_hash="global",source_fp=text_fingerprint(SOURCE),
              current_fp=text_fingerprint(TARGET),bridge_sensitive=False,bridge_hash="")
    assert _prior_is_resolved(prior,item_context_hash=None,**args)
    write(tmp_path,{"schema_version":1,"requests":[record()]})
    current_scope=scope(tmp_path)
    assert not _prior_is_resolved(prior,item_context_hash=current_scope,**args)
    corrected="Mục số 7"
    fresh={**prior,"action":"revise","current_fingerprint":text_fingerprint(corrected),
           "item_context_sha256":current_scope}
    assert _prior_is_resolved(fresh,item_context_hash=current_scope,
                              **{**args,"current_fp":text_fingerprint(corrected)})
    # Old history remains an unmodified object; review context changes only
    # on a separate accepted decision.
    assert prior["item_context_sha256"] is None
    row=record();row["reason"]="Improved provenance note"
    row["prior_current_fingerprint"]=text_fingerprint(corrected)
    write(tmp_path,{"schema_version":1,"requests":[row]})
    assert scope(tmp_path)==current_scope  # evidence edits do not churn scope


def test_old_batch_carry_excludes_requested_row_but_preserves_unaffected_row(tmp_path):
    batch={"items":[item(),item(OTHER)]}
    assert batch_item_context_matches(tmp_path,batch)=={UID,OTHER}
    write(tmp_path,{"schema_version":1,"requests":[record()]})
    assert batch_item_context_matches(tmp_path,batch)=={OTHER}
    batch["items"][0]["item_context_sha256"]=scope(tmp_path)
    assert batch_item_context_matches(tmp_path,batch)=={UID,OTHER}


@pytest.mark.parametrize("bad",[
    {"source_fingerprint":"tampered"},{"uid":"not-an-identity"},{"json_path":[]},
    {"source_path":"../other.json"},{"source_path":"/absolute"},{"prior_current_fingerprint":"bad"},
    {"scope_version":""},{"reason":""},
])
def test_malformed_requests_fail_closed(tmp_path,bad):
    write(tmp_path,{"schema_version":1,"requests":[{**record(),**bad}]})
    with pytest.raises(ValueError):
        item_scoped_policy_hash(tmp_path)


def test_duplicate_request_identity_fails_closed(tmp_path):
    write(tmp_path,{"schema_version":1,"requests":[record(),record()]})
    with pytest.raises(ValueError):
        load_recheck_requests(tmp_path)
