"""Source-bound relationship contract examples, not independent gold labels."""

from copy import deepcopy

import pytest
from pydantic import ValidationError

from recallready.demo.offline_fixtures import ADDITIONAL_PAIRS, GROUP_C_EXAMPLES as EXAMPLES, example
from recallready.agent1.group_c_contract import ContractError, validate_group_c_result
from recallready.agent1.interpreter import InterpretationError, interpret, main
from recallready.evidence.source import FIELDS, GROUP_C, Source
from recallready.agent1.validation import _PRODUCT_ITEM, _PRODUCT_UPC



@pytest.mark.parametrize("recall", GROUP_C)
def test_six_group_c_relation_envelopes(recall):
    source = Source()
    payload, ctx = example(source, recall)
    assert validate_group_c_result(payload, source, **ctx).model_dump() == payload


@pytest.mark.parametrize("change", ["span", "offset", "value", "evidence", "role", "context"])
def test_reject_forged_relation(change):
    source = Source()
    payload, ctx = example(source, "H-1388-2026")
    payload = deepcopy(payload)
    relation = payload["relations"][0]
    if change == "span":
        relation["source_span"] = "LOT 00000ZRAA1  EXP 08/18/2026"
    elif change == "offset":
        relation["start"] += 1
    elif change == "value":
        relation["parts"][0]["value"] = "00000ZRAA3"
    elif change == "evidence":
        relation["evidence_id"] = "EV-H-1361-2026-CODE_INFO"
    elif change == "role":
        relation["parts"][0]["role"] = "state"
    else:
        ctx["snapshot_id"] = "OTHER"
    with pytest.raises((ContractError, ValidationError)):
        validate_group_c_result(payload, source, **ctx)


def test_unknown_cannot_be_asserted_as_relationship():
    source = Source()
    payload, ctx = example(source, "F-1420-2012")
    payload["relations"] = [dict(kind="code_date", evidence_id="EV-F-1420-2012-CODE_INFO",
                                 start=0, end=7, source_span="Unknown",
                                 parts=[dict(role="code", value="Unknown"),
                                        dict(role="date", value="2026")])]
    with pytest.raises(ContractError):
        validate_group_c_result(payload, source, **ctx)


def test_second_lot_date_pair_cannot_be_omitted_or_swapped():
    source = Source()
    payload, ctx = example(source, "H-1388-2026")
    payload["relations"].pop()
    with pytest.raises(ContractError, match="pair is missing"):
        validate_group_c_result(payload, source, **ctx)
    payload, ctx = example(source, "H-1388-2026")
    payload["relations"][0]["parts"][1]["value"] = "08/18/2026"
    with pytest.raises(ContractError):
        validate_group_c_result(payload, source, **ctx)


@pytest.mark.parametrize("recall,expected_count", [
    ("H-1388-2026", 2), ("H-1361-2026", 7),
    ("H-1396-2026", 2), ("F-1420-2012", 0),
    ("F-0536-2021", 1), ("F-2413-2017", 7),
])
def test_all_explicit_challenge_pairs_are_required(recall, expected_count):
    source = Source()
    payload, ctx = example(source, recall)
    assert len(payload["relations"]) == expected_count
    if expected_count:
        payload["relations"].pop()
        with pytest.raises(ContractError):
            validate_group_c_result(payload, source, **ctx)


def test_wrong_state_or_split_year_rejected():
    source = Source()
    payload, ctx = example(source, "H-1361-2026")
    payload["relations"][3]["parts"][0]["value"] = "Illinois"
    with pytest.raises(ContractError):
        validate_group_c_result(payload, source, **ctx)


def test_state_codes_cannot_be_promoted_to_lots():
    source = Source()
    payload, ctx = example(source, "H-1361-2026")
    payload["base"]["facts"]["identifiers"] = [dict(
        kind="lot", value="TFIC207", scope_note=source.lookup(**ctx)["code_info"],
        evidence_ids=["EV-H-1361-2026-CODE_INFO"],
    )]
    with pytest.raises(ContractError, match="not explicitly labeled lots"):
        validate_group_c_result(payload, source, **ctx)


def test_second_unlabeled_code_date_cannot_be_called_best_by():
    source = Source()
    payload, ctx = example(source, "H-1396-2026")
    payload["base"]["facts"]["identifiers"] = [dict(
        kind="best_by_date", value="SEP 19 2027",
        scope_note=source.lookup(**ctx)["code_info"],
        evidence_ids=["EV-H-1396-2026-CODE_INFO"],
    )]
    with pytest.raises(ContractError, match="Best-by date lacks"):
        validate_group_c_result(payload, source, **ctx)


def test_extra_swapped_code_date_pair_rejected():
    source = Source()
    payload, ctx = example(source, "H-1396-2026")
    original = source.lookup(**ctx)["code_info"]
    payload["relations"].append(dict(
        kind="code_date", evidence_id="EV-H-1396-2026-CODE_INFO",
        start=0, end=len(original), source_span=original,
        parts=[dict(role="code", value="L6080C"),
               dict(role="date", value="SEP 19 2027")],
    ))
    with pytest.raises(ContractError, match="omit or alter"):
        validate_group_c_result(payload, source, **ctx)
    payload, ctx = example(source, "F-2413-2017")
    payload["relations"][1]["parts"][1]["value"] = "1/10/2018"
    with pytest.raises(ContractError):
        validate_group_c_result(payload, source, **ctx)


def test_explicit_f2413_lot_codes_cannot_be_recast_as_unlabeled_codes():
    source = Source()
    payload, ctx = example(source, "F-2413-2017")
    payload["relations"][0]["kind"] = "code_date"
    payload["relations"][0]["parts"][0]["role"] = "code"
    with pytest.raises(ContractError, match="omit or alter"):
        validate_group_c_result(payload, source, **ctx)


@pytest.mark.parametrize("kind,value", [("other", "81068"), ("upc", "7 95631 81068 4")])
def test_f0536_labeled_product_identifiers_cannot_be_omitted(kind, value):
    source = Source()
    payload, ctx = example(source, "F-0536-2021")
    payload["base"]["facts"]["identifiers"] = [
        item for item in payload["base"]["facts"]["identifiers"]
        if (item["kind"], item["value"]) != (kind, value)
    ]
    with pytest.raises(ContractError, match="Explicit product"):
        validate_group_c_result(payload, source, **ctx)


def test_group_c_cannot_enter_legacy_paid_interpreter():
    source = Source()
    class OfflineClient:
        max_retries = 0
    with pytest.raises(InterpretationError, match="relationship interpreter"):
        interpret(source, OfflineClient(), None, recall_number=GROUP_C[0],
                  snapshot_id=source.snapshot_id)
    with pytest.raises(SystemExit) as exc:
        main(["--recall", GROUP_C[0], "--allow-paid-call"])
    assert exc.value.code == 2
