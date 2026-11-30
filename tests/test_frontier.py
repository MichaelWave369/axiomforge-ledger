from copy import deepcopy
import pytest
from axiomforge.frontier import load_registry, validate_registry

EXPECTED = {
    "continuum-hypothesis",
    "integer-factorization",
    "elliptic-curve-dlp",
    "p-vs-np",
    "sha-256",
    "aes",
    "lattice-hardness",
    "code-based-hardness",
    "sha-3",
    "chacha20",
    "pairing-hardness",
    "isogeny-hardness",
    "hawk",
    "eth",
    "matrix-multiplication",
    "smale-ninth",
    "unique-games",
    "riemann-hypothesis",
    "navier-stokes",
    "yang-mills",
    "hodge",
    "birch-swinnerton-dyer",
    "vp-vnp",
    "collatz",
    "goldbach",
    "twin-primes",
}


def test_inventory_complete_and_unreviewed():
    doc = load_registry()
    assert len(doc["problems"]) == 26
    assert {row["id"] for row in doc["problems"]} == EXPECTED
    assert all(row["review_state"] == "not_reviewed" for row in doc["problems"])
    assert len({row["category"] for row in doc["problems"]}) == 6


@pytest.mark.parametrize("field,value", [
    ("review_state", "solved"), ("review_state", "broken"),
    ("review_state", "verified"), ("category", "apocalypse"),
    ("record_type", "proof"), ("question", ""), ("boundary", None),
    ("reference_leads", ["http://example.org"]),
    ("reference_leads", ["javascript:alert(1)"]),
    ("reference_leads", ["https://user:secret@example.org"]),
    ("reference_leads", [42]), ("reference_leads", ["https://example.org", "https://example.org"]),
])
def test_invalid_problem_rejected(field, value):
    doc = deepcopy(load_registry())
    doc["problems"][0][field] = value
    with pytest.raises(ValueError):
        validate_registry(doc)


def test_duplicate_id_rejected():
    doc = load_registry()
    doc["problems"].append(deepcopy(doc["problems"][0]))
    with pytest.raises(ValueError):
        validate_registry(doc)


def test_extra_proof_field_rejected():
    doc = load_registry()
    doc["problems"][0]["proof_verified"] = True
    with pytest.raises(ValueError):
        validate_registry(doc)


@pytest.mark.parametrize("field,value", [("schema_version","v999"), ("snapshot_date","2026-02-30"), ("problems",[])])
def test_invalid_root_rejected(field, value):
    doc = load_registry()
    doc[field] = value
    with pytest.raises(ValueError):
        validate_registry(doc)
