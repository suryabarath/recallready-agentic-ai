"""Reviewed offline proposals and simulated service adapters for development demos.

These fixtures are illustrative responses. They are not independent labels or
live Qdrant/OpenAI results. The normal local validation and coordinator run.
"""

import json
from pathlib import Path

import httpx
from openai import OpenAI

from recallready.evidence.qdrant_a1 import QdrantA1
from recallready.evidence.source import FIELDS, GROUP_A, GROUP_B, GROUP_C
from recallready.agent1.validation import _PRODUCT_ITEM, _PRODUCT_UPC

EXAMPLES = json.loads(Path(__file__).with_name("group_a_review_examples.json").read_text(encoding="utf-8"))

SNAPSHOT = "FDA-FOOD-2026-10-23-USER-SNAPSHOT"
EVENTS = dict(zip(GROUP_B, ("92067", "92215", "92421", "93135", "91355", "99538")))
IDENTIFIERS = {
    "F-0818-2023": (("upc", "8904067712635", "code_info"),
                     ("lot", "US3-12", "code_info")),
    "F-0882-2023": (("batch", "2-401", "code_info"),),
    "F-1025-2023": (("batch", "101097", "code_info"),),
    "F-0011-2024": (("lot", "23194", "code_info"),
                     ("expiry_date", "13/JAN/2025", "code_info"),
                     ("upc", "858788004495", "code_info")),
    "F-0332-2023": (("upc", "855099007764", "product_description"),
                     ("lot", "022422SRB", "code_info"),
                     ("expiry_date", "2/24/2024", "code_info")),
    "H-1273-2026": (("upc", "194346207961", "product_description"),
                     ("lot", "LB028ACP04", "code_info"),
                     ("expiry_date", "January 28, 2027", "code_info")),
}


def context(recall):
    return dict(recall_number=recall, event_id=EVENTS[recall], snapshot_id=SNAPSHOT)


def eid(recall, field="code_info"):
    return f"EV-{recall}-{field.upper()}"


def expected_result(source, recall):
    """Assemble canonical envelope plus explicit reviewed Group B identifiers."""
    ctx = context(recall)
    record = source.lookup(**ctx)
    passages = {field: source.resolve(eid(recall, field), **ctx) for field in FIELDS}
    source_fields = {
        field: dict(
            original_text=passage.original_text,
            evidence_id=passage.evidence_id,
            point_id=passage.point_id,
        )
        for field, passage in passages.items()
    }
    source_fields.update(
        recalling_firm=dict(original_text=record["recalling_firm"], evidence_id=None, point_id=None),
        classification=dict(original_text=record["classification"], evidence_id=None, point_id=None),
    )
    identifiers = [
        dict(
            kind=kind,
            value=value,
            scope_note=record[field],
            evidence_ids=[eid(recall, field)],
        )
        for kind, value, field in IDENTIFIERS[recall]
    ]
    return dict(
        contract_version="0.1-proposed",
        snapshot_id=SNAPSHOT,
        event_id=record["event_id"],
        facts=dict(
            recall_number=recall,
            product_name=record["product_description"],
            recalling_firm=record["recalling_firm"],
            recall_reason=record["reason_for_recall"],
            classification=record["classification"],
            identifiers=identifiers,
            uncertainties=[],
            evidence_ids=[eid(recall, field) for field in FIELDS],
        ),
        source_fields=source_fields,
    )


GROUP_C_EXAMPLES = {
    "H-1388-2026": ("lot_date", "LOT 00000ZRAA1  EXP 08/15/2026",
                    (("lot", "00000ZRAA1"), ("date", "08/15/2026"))),
    "H-1361-2026": ("state_code_date", "Illinois: TFIC207, 8/7/2026",
                    (("state", "Illinois"), ("code", "TFIC207"), ("date", "8/7/2026"))),
    "H-1396-2026": ("code_date", "L6080C SEP 20 2027",
                    (("code", "L6080C"), ("date", "SEP 20 2027"))),
    "F-0536-2021": ("date_range", "04/20/2021 thru Use By:  05/04/2021",
                    (("range_start", "04/20/2021"), ("range_end", "05/04/2021"))),
    "F-2413-2017": ("lot_date", "3516 / 1/3/2018",
                    (("lot", "3516"), ("date", "1/3/2018"))),
}
ADDITIONAL_PAIRS = {
    "H-1361-2026": [
        ("Illinois", "TFIC209", "8/9/2026"),
        ("Illinois", "TFIC211", "8/11/2026"),
        ("Texas", "TFTX209", "8/9/2026"),
        ("Texas", "TFTX211", "8/11/2026"),
        ("Texas", "TFTX213U11", "8/13/2026"),
        ("Texas", "TFTX216", "8/16/2026"),
    ],
    "H-1396-2026": [("L6079C", "SEP 19 2027")],
    "F-2413-2017": [
        ("3525", "1/10/2 018"), ("3536", "1/16/2018"),
        ("3553", "1/26/2018"), ("3571", "2/6/2018"),
        ("3537", "1/16/2018"), ("3570", "2/6/2018"),
    ],
}


def example(source, recall):
    record = source.lookup(recall, snapshot_id=source.snapshot_id)
    context = dict(recall_number=recall, event_id=record["event_id"], snapshot_id=source.snapshot_id)
    fields = {}
    for field in FIELDS:
        evidence = source.resolve(f"EV-{recall}-{field.upper()}", **context)
        fields[field] = dict(original_text=evidence.original_text,
                             evidence_id=evidence.evidence_id, point_id=evidence.point_id)
    for field in ("recalling_firm", "classification"):
        fields[field] = dict(original_text=record.get(field), evidence_id=None, point_id=None)
    base = dict(contract_version="0.1-proposed", snapshot_id=source.snapshot_id,
                event_id=record["event_id"], source_fields=fields,
                facts=dict(recall_number=recall, product_name=record["product_description"],
                           recalling_firm=record["recalling_firm"],
                           recall_reason=record["reason_for_recall"],
                           classification=record["classification"], identifiers=[],
                           uncertainties=["Group C relationships require human review."],
                           evidence_ids=[fields[f]["evidence_id"] for f in FIELDS]))
    product = record["product_description"]
    for kind, pattern in (("upc", _PRODUCT_UPC), ("other", _PRODUCT_ITEM)):
        for match in pattern.finditer(product):
            base["facts"]["identifiers"].append(dict(
                kind=kind, value=match.group(1), scope_note=product,
                evidence_ids=[fields["product_description"]["evidence_id"]],
            ))
    relations = []
    if recall in GROUP_C_EXAMPLES:
        kind, span, parts = GROUP_C_EXAMPLES[recall]
        if recall == "H-1361-2026":
            span = "TFIC207, 8/7/2026"
        start = record["code_info"].index(span)
        relations.append(dict(kind=kind, evidence_id=fields["code_info"]["evidence_id"],
                              start=start, end=start + len(span), source_span=span,
                              parts=[dict(role=role, value=value) for role, value in parts]))
    if recall == "H-1388-2026":
        span = "LOT 00000ZUAD2  EXP 08/18/2026"
        start = record["code_info"].index(span)
        relations.append(dict(kind="lot_date", evidence_id=fields["code_info"]["evidence_id"],
                              start=start, end=start + len(span), source_span=span,
                              parts=[dict(role="lot", value="00000ZUAD2"),
                                     dict(role="date", value="08/18/2026")]))
    for values in ADDITIONAL_PAIRS.get(recall, []):
        if recall == "H-1361-2026":
            state, code, date = values
            span = code + ", " + date
            start = record["code_info"].index(span)
            end = start + len(span)
            kind = "state_code_date"
            parts = (("state", state), ("code", code), ("date", date))
        else:
            code, date = values
            span = (code + " " + date) if recall == "H-1396-2026" else (code + " / " + date)
            start = record["code_info"].index(span)
            end = start + len(span)
            kind = "code_date" if recall == "H-1396-2026" else "lot_date"
            parts = ((("code", code), ("date", date)) if recall == "H-1396-2026"
                     else (("lot", code), ("date", date)))
        relations.append(dict(kind=kind, evidence_id=fields["code_info"]["evidence_id"],
                              start=start, end=end, source_span=record["code_info"][start:end],
                              parts=[dict(role=role, value=value) for role, value in parts]))
    return dict(contract_version="0.2-group-c-provisional", base=base,
                relations=relations), context


def group_c_proposal(source, recall):
    envelope, _ = example(source, recall)
    identifiers = [{key: item[key] for key in ("kind", "value", "evidence_ids")}
                   for item in envelope["base"]["facts"]["identifiers"]]
    return dict(identifiers=identifiers, uncertainties=envelope["base"]["facts"]["uncertainties"],
                relations=[{key: relation[key] for key in ("kind", "evidence_id", "source_span", "parts")}
                           for relation in envelope["relations"]])


def client_for(outputs, seen):
    def respond(request):
        seen.append(json.loads(request.content))
        item = outputs.pop(0)
        if isinstance(item, Exception):
            raise item
        text, status = item
        return httpx.Response(200, json=dict(id='resp_test', object='response', created_at=1,
            model='gpt-6-luna', status=status,
            output=[dict(type='message', id='msg_test', role='assistant', status='completed',
                         content=[dict(type='output_text', text=text, annotations=[])])],
            usage=dict(input_tokens=4000, output_tokens=2000, total_tokens=6000,
                       input_tokens_details=dict(cached_tokens=0),
                       output_tokens_details=dict(reasoning_tokens=1500))))
    return OpenAI(api_key='offline-test-key', max_retries=0,
                  http_client=httpx.Client(transport=httpx.MockTransport(respond)))


def points_for(store, recall):
    record = store.lookup(recall, snapshot_id=store.snapshot_id)
    points = []
    for field in FIELDS:
        evidence = store.resolve(f"EV-{recall}-{field.upper()}", recall_number=recall,
                                 event_id=record["event_id"], snapshot_id=store.snapshot_id)
        points.append(dict(id=evidence.point_id, score=0.75, payload={
            key: getattr(evidence, key) for key in
            ("evidence_id", "recall_number", "event_id", "snapshot_id", "field_name")
        }))
        points[-1]["payload"]["source_system"] = "openFDA_food_enforcement"
    return points


def retriever_for(store, points, calls):
    def transport(method, path, body):
        calls.append((method, path, body))
        return {"result": {"points": points}}
    return QdrantA1("https://example.qdrant.io", "dummy-qdrant-key", store, transport=transport)


def fixture_output(store, recall):
    if recall in GROUP_C:
        return group_c_proposal(store, recall), example(store, recall)[0]
    expected = (EXAMPLES[GROUP_A.index(recall)] if recall in GROUP_A
                else expected_result(store, recall))
    proposal = dict(identifiers=[{key: item[key] for key in ("kind", "value", "evidence_ids")}
                                for item in expected["facts"]["identifiers"]],
                    uncertainties=expected["facts"]["uncertainties"])
    return proposal, expected
