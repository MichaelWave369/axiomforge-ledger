from copy import deepcopy
from datetime import date
import hashlib
import pytest
from axiomforge.provenance import load_sources, validate_sources, fingerprint, check_fingerprint


def test_seed_sources():
    rows = load_sources()["sources"]
    assert len(rows) == 12
    assert len({r["problem_id"] for r in rows}) == 10
    assert all(r["artifact_state"] == "not_captured" for r in rows)


@pytest.mark.parametrize("field,value", [
    ("problem_id", "unknown"), ("kind", "proof"), ("artifact_state", "verified"),
    ("review_scope", "proof_accepted"), ("url", "https://user:pass@example.org"),
    ("url", "javascript:alert(1)"), ("url", "http://example.org"),
    ("version_date", "2026-12-01"), ("reviewed_on", "2026-02-30"),
    ("citation_locator", ""), ("limitation", None),
])
def test_reject_bad_source(field, value):
    doc = deepcopy(load_sources())
    doc["sources"][0][field] = value
    with pytest.raises(ValueError):
        validate_sources(doc)


def test_duplicate_and_unknown_fields():
    doc = deepcopy(load_sources())
    doc["sources"].append(deepcopy(doc["sources"][0]))
    with pytest.raises(ValueError):
        validate_sources(doc)
    doc = deepcopy(load_sources())
    doc["sources"][0]["solved"] = True
    with pytest.raises(ValueError):
        validate_sources(doc)


def test_capture_and_tampering(tmp_path):
    path = tmp_path / "synthetic.txt"
    payload = b"synthetic fixture, not source evidence"
    path.write_bytes(payload)
    receipt = fingerprint(path, "cmi-rh", date.today().isoformat())
    assert receipt["sha256"] == hashlib.sha256(payload).hexdigest()
    assert receipt["origin"] == "operator_supplied_unverified"
    assert receipt["scope"] == "byte_identity_only"
    assert receipt["byte_count"] == len(payload)
    assert check_fingerprint(path, receipt)
    for key, value in [("source_id", "cmi-navier"), ("problem_id", "aes"),
                       ("source_record_sha256", "0" * 64), ("origin", "authenticated"),
                       ("byte_count", True), ("sha256", "0" * 64)]:
        assert not check_fingerprint(path, {**receipt, key: value})
    assert not check_fingerprint(path, {**receipt, "proof": True})
    path.write_bytes(payload + b"!")
    assert not check_fingerprint(path, receipt)


def test_reject_empty_unknown_and_future(tmp_path):
    path = tmp_path / "fixture"
    path.write_bytes(b"")
    with pytest.raises(ValueError):
        fingerprint(path, "cmi-rh", date.today().isoformat())
    path.write_bytes(b"fixture")
    with pytest.raises(ValueError):
        fingerprint(path, "not-registered", date.today().isoformat())
    with pytest.raises(ValueError):
        fingerprint(path, "cmi-rh", "9999-01-01")
    with pytest.raises(ValueError):
        fingerprint(path, "nist-aes", "2000-01-01")


def test_bounded_file(tmp_path, monkeypatch):
    import axiomforge.provenance as provenance
    monkeypatch.setattr(provenance, "MAX_BYTES", 3)
    path = tmp_path / "fixture"
    path.write_bytes(b"four")
    with pytest.raises(ValueError):
        fingerprint(path, "cmi-rh", date.today().isoformat())
