# ClaimCheck Registry — permanent LLM-verified claim registry for GenLayer

Claims circulate with a source link attached, but whether the source
actually supports the claim is checked manually and recorded nowhere.
This contract is the neutral, timestamped record: anyone registers a
claim plus its source URL (permanent, uneditable), anyone triggers
the one check, and GenLayer validators fetch the source and judge by
LLM consensus whether it supports the claim.

Lifecycle: `submit_claim` (statement + source URL) → `check_claim`
(one permanent verdict). The verdict payload is enumerable and
consistency-checked: a Boolean `supported` flag plus a code
(`supported` / `unsupported` / `unclear`), where supported must be
true exactly when the code is `supported`; malformed or inconsistent
verdicts revert and record nothing. A checked claim can never be
re-checked into a different answer, and claims are searchable per
submitter, so track records are public. "Unclear" is first-class: an
unreachable or ambiguous source is recorded as such, not forced into
a yes/no the evidence does not carry.

No GEN is held and nothing settles between parties — distinct from
the escrows, PredictionPot and AppealableModeration. A reusable,
educational registry primitive for equivalence-principle source
assessment.

Tests: `PYTHONPATH=. pytest tests/direct/ -v` — 10 direct-mode tests.
Lint: `genvm-lint check contracts/claimcheck_registry.py` — passed, 5 methods.

Author: Malaka (District-X), Dec 2026. Network: GenLayer Studio (61999).

Deployment: not yet deployed — pending author approval (deploy from
author wallet via CLI `--wallet browser`).
