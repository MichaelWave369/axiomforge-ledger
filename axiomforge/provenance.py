"""Documentary source records and offline operator-supplied byte fingerprints."""
import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from .frontier import load_registry

MANIFEST = Path(__file__).resolve().parents[1] / "web" / "src" / "provenance.json"
MAX_BYTES = 100 * 1024 * 1024
FIELDS = {"id", "problem_id", "publisher", "title", "url", "kind", "version_date",
          "reviewed_on", "review_scope", "artifact_state", "citation_locator",
          "observation", "limitation"}
KINDS = {"overview", "standard_record", "announcement", "listing"}
IDENT = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")


def iso_day(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("expected ISO calendar day")
    return value


def validate_sources(doc):
    if not isinstance(doc, dict) or set(doc) != {"schema_version", "sources"}:
        raise ValueError("invalid provenance document")
    if doc["schema_version"] != "axiomforge-provenance/v1":
        raise ValueError("unknown provenance version")
    sources = doc["sources"]
    if not isinstance(sources, list) or not 1 <= len(sources) <= 500:
        raise ValueError("invalid sources")
    ids = set()
    topics = {p["id"] for p in load_registry()["problems"]}
    for row in sources:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("invalid source fields")
        for key in FIELDS - {"version_date"}:
            if not isinstance(row[key], str) or not row[key].strip() or len(row[key]) > 2048:
                raise ValueError("invalid source text: " + key)
        if not IDENT.fullmatch(row["id"]) or row["id"] in ids:
            raise ValueError("invalid or duplicate source id")
        ids.add(row["id"])
        if row["problem_id"] not in topics or row["kind"] not in KINDS:
            raise ValueError("unknown topic or source kind")
        if row["review_scope"] != "page_metadata_and_visible_description" or row["artifact_state"] != "not_captured":
            raise ValueError("page review does not establish artifact capture or proof")
        reviewed = iso_day(row["reviewed_on"])
        if row["version_date"] is not None and iso_day(row["version_date"]) > reviewed:
            raise ValueError("source version follows review")
        u = row["url"]
        if any(c.isspace() or ord(c) < 32 or c == chr(92) for c in u):
            raise ValueError("unsafe source URL")
        parts = urlsplit(u)
        if parts.scheme != "https" or not parts.hostname or parts.username is not None or parts.password is not None:
            raise ValueError("HTTPS source without credentials required")
    return doc


def load_sources():
    with MANIFEST.open(encoding="utf-8") as f:
        return validate_sources(json.load(f))


def source_by_id(source_id):
    for row in load_sources()["sources"]:
        if row["id"] == source_id:
            return row
    raise ValueError("unknown source id")


def source_digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def fingerprint(path, source_id, captured_on):
    """Bind selected bytes to a source record; never authenticate origin."""
    row = source_by_id(source_id)
    captured_on = iso_day(captured_on)
    if captured_on > date.today().isoformat():
        raise ValueError("capture date is in the future")
    if row["version_date"] is not None and captured_on < row["version_date"]:
        raise ValueError("capture predates registered source version")
    path = Path(path)
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected regular file at most 100 MiB")
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            size += len(block)
            if size > MAX_BYTES:
                raise ValueError("artifact too large")
            digest.update(block)
    if not size:
        raise ValueError("empty artifact")
    return {"schema_version": "axiomforge-artifact/v1", "source_id": source_id,
            "problem_id": row["problem_id"], "source_record_sha256": source_digest(row),
            "captured_on": captured_on, "byte_count": size, "sha256": digest.hexdigest(),
            "origin": "operator_supplied_unverified", "scope": "byte_identity_only"}


def check_fingerprint(path, receipt):
    if not isinstance(receipt, dict):
        return False
    try:
        actual = fingerprint(path, receipt["source_id"], receipt["captured_on"])
        return type(receipt.get("byte_count")) is int and actual == receipt
    except (KeyError, TypeError, ValueError, OSError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    capture = sub.add_parser("capture")
    capture.add_argument("source_id")
    capture.add_argument("file")
    capture.add_argument("--captured-on", required=True)
    check = sub.add_parser("check")
    check.add_argument("receipt")
    check.add_argument("file")
    args = parser.parse_args()
    try:
        if args.command == "validate":
            data = load_sources()
            print(f"{len(data['sources'])} source records; zero captured artifacts")
        elif args.command == "capture":
            print(json.dumps(fingerprint(args.file, args.source_id, args.captured_on), indent=2))
        else:
            with open(args.receipt, encoding="utf-8") as f:
                result = check_fingerprint(args.file, json.load(f))
            print("BYTE_MATCH_ONLY" if result else "MISMATCH_OR_INVALID")
            return 0 if result else 1
    except (ValueError, OSError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
