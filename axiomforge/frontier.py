"""Validate the documentary R0.1 registry; never verify mathematical claims."""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

REGISTRY = Path(__file__).resolve().parents[1] / "web" / "src" / "frontier.json"
CATEGORIES = {"Foundations", "Cryptography", "Complexity", "Number theory", "Physics", "Geometry"}
TYPES = {"foundational_question", "hardness_problem", "conjecture", "security_target", "optimization_frontier"}
KEYS = {"id", "title", "category", "record_type", "question", "boundary", "review_state", "reference_leads"}
ROOT_KEYS = {"schema_version", "release", "snapshot_date", "scope", "problems"}
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")


def validate_registry(doc):
    """Reject unknown fields and any promotion; source leads are not evidence."""
    if not isinstance(doc, dict) or set(doc) != ROOT_KEYS:
        raise ValueError("invalid registry fields")
    if doc["schema_version"] != "axiomforge-frontier/v1" or doc["release"] != "R0.1":
        raise ValueError("unsupported registry version")
    if not isinstance(doc["snapshot_date"], str):
        raise ValueError("invalid snapshot date")
    try:
        if date.fromisoformat(doc["snapshot_date"]).isoformat() != doc["snapshot_date"]:
            raise ValueError("invalid snapshot date")
    except ValueError as exc:
        raise ValueError("invalid snapshot date") from exc
    if not isinstance(doc["scope"], str) or not doc["scope"].strip():
        raise ValueError("missing scope")
    problems = doc["problems"]
    if not isinstance(problems, list) or not 1 <= len(problems) <= 500:
        raise ValueError("invalid problem list")
    seen = set()
    for row in problems:
        if not isinstance(row, dict) or set(row) != KEYS:
            raise ValueError("invalid problem fields")
        for field in KEYS - {"reference_leads"}:
            if not isinstance(row[field], str) or not row[field].strip() or len(row[field]) > 2000:
                raise ValueError("invalid problem text: " + field)
        ident = row["id"]
        if not ID.fullmatch(ident) or ident in seen:
            raise ValueError("invalid or duplicate problem id")
        seen.add(ident)
        if row["category"] not in CATEGORIES or row["record_type"] not in TYPES:
            raise ValueError("unknown problem category/type")
        if row["review_state"] != "not_reviewed":
            raise ValueError("R0.1 cannot promote review state")
        refs = row["reference_leads"]
        if not isinstance(refs, list) or len(refs) > 20:
            raise ValueError("invalid source leads")
        for ref in refs:
            if not isinstance(ref, str) or len(ref) > 2048 or any(c.isspace() or ord(c) < 32 for c in ref):
                raise ValueError("invalid source lead")
            url = urlsplit(ref)
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError("source lead must be an HTTPS URL without credentials")
        if len(refs) != len(set(refs)):
            raise ValueError("duplicate source lead")
    return doc


def load_registry():
    with REGISTRY.open(encoding="utf-8") as source:
        return validate_registry(json.load(source))


if __name__ == "__main__":
    registry = load_registry()
    print(f"{len(registry['problems'])} documentary topics; zero adjudicated results")
