# R0.1 — Mathematical Frontier / Cartography

This is Phase 01 of Operation Mathematical Frontier. The original image supplied
26 topics, not evidence of any claimed resolution. The registry is a documentary
inventory, not a current external consensus database or a proof system.

## One canonical dataset

- `web/src/frontier.json`: stable IDs, topic types, scope statements and reference leads.
- `python -m axiomforge.frontier`: structural validation; no network or external execution.
- `python -m pytest tests/test_frontier.py -q`: registry contract tests.
- React's Mathematical Frontier tab: local search, category filter and scope details.

All records have `review_state: not_reviewed`. This means *not adjudicated by
this registry*, not necessarily unsolved in the literature. Even the continuum
hypothesis entry acknowledges independence results without assigning a solved
status. Reference links are review leads, not authenticated source artifacts.
Some topics intentionally have no source leads until provenance work. No claim
is promoted based on the tier list. The meme's severity tiers are not retained
as real-world risk scores.

The target list separates conjectures, foundations, optimization, hardness
assumptions, and concrete cryptographic security targets. SHA-256 preimages
and collisions are not interchangeable. A curve equation is not ECDLP.
No attack algorithms, exploitable parameters, or cryptographic break claims
are included.

## Nine-phase mission

1. Cartography: canonical registry and read-only view (this candidate).
2. Provenance: [R0.2 documentary source registry and offline fingerprints](FRONTIER_PROVENANCE.md). Full paper review and actual capture remain pending.
3. Verification: validated PhiProof receipts; PASS applies only to an individual check.
4. Formalism: bounded, isolated Lean checker with frozen canonical statements,
   pinned dependencies, explicit axioms and reproducible logs; no untrusted
   source execution on the application host.
5. Falsification: predeclared counterexamples and independent numerical tests.
6. Interconnection: typed theorem dependencies, assumptions, and contracts.
7. Impact: separate evidence-backed engineering/security impact assessments.
8. Application: reproducible experimental algorithm benchmarks.
9. Observatory: public review dashboard and offline exports.

Candidate interfaces: [PhiProof](https://github.com/MichaelWave369/PhiProof),
[Riemann-Proof-Audit](https://github.com/MichaelWave369/Riemann-Proof-Audit),
[Langarian Math](https://github.com/MichaelWave369/langarian-math).
These are not wired together by R0.1. Existing receipt semantics, database,
stub prover and local FastAPI routes are untouched. No automated promotion.
