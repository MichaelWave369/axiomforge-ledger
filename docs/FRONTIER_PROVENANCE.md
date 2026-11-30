# R0.2 — Provenance

Phase 02 adds a documentary source registry independently from the frozen R0.1 topic inventory. Twelve publisher-controlled page records were inspected on 2026-11-30 for ten topics. Each has a scoped observation, locator and limitation. This is page-level review, not review of full papers or official problem-description PDFs, or proof correctness. Sixteen topics still lack reviewed source records here.

CMI's Navier–Stokes announcement and Riemann listing are separate from problem overviews. Institutional acknowledgment does not certify a proof. Version dates and inspection dates are distinct; unknown exact dates are null. No archive bytes were captured during seed review; all seeds have artifact_state not_captured.

## Offline operator workflow

```sh
python -m axiomforge.provenance validate
python -m axiomforge.provenance capture cmi-rh downloaded-page.html --captured-on 2026-11-30 > local-receipt.json
python -m axiomforge.provenance check local-receipt.json downloaded-page.html
python -m pytest tests/test_provenance.py -q
```

Use the actual capture day, not the example day. No downloads or execution. Operator-selected files are bounded to 100 MiB and streamed into SHA-256. Receipts omit local paths, bind the source-record digest and topic, and label origin unverified. A match establishes consistency with the supplied receipt only; it does not authenticate the publisher, validate timestamps, guarantee independent history, or prove the observation. Protect receipts separately; modifying both a receipt and artifact defeats an unsigned local receipt. Changing the source record invalidates earlier matching receipts against the current registry. Capture does not mutate or promote seed records.

The React view shows documentary metadata, observations, limitations and links. It does not import or verify artifact receipts or run Python. No existing receipts, prover, API or database semantics change. R0.3 will define the PhiProof adapter after inspecting the upstream contract.
