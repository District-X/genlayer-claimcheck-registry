# Submission package — ClaimCheck Registry (Builder, Intelligent Contracts, 0–500 PTS)

Status: publish + deploy 28 Des 2026 dari Rabby pengguna; belum submit Portal.
Contribution date: 28/12/2026
Contract: 0x06B50B6feFd8FE7a7D808ab0DB0b03692e5351Fb
Deploy tx: 0x54f57e1926410e3217bba7cbd4d3514ccf64cd3c2a5a4fc34e81009f0e71bb4f

Title: ClaimCheck Registry — permanent LLM-verified claim registry

Notes (683/1.000 karakter):
ClaimCheck Registry is a permanent, LLM-verified claim registry for GenLayer: anyone registers an exact claim plus the source URL said to support it (uneditable once stored), then anyone triggers the one check — validators fetch the source and judge by LLM consensus whether it supports the claim. The verdict is enumerable and consistency-checked (Boolean supported flag must be true exactly when the code is 'supported'; malformed or inconsistent verdicts revert and record nothing). Verdicts are supported/unsupported/unclear, stored once with checker and timestamp, and searchable per submitter so track records are public. No GEN is held. 10 direct tests pass, genvm-lint clean.

Evidence:
1. GitHub Repository — https://github.com/District-X/genlayer-claimcheck-registry
2. GenLayer Explorer Contract — https://explorer-studio.genlayer.com/address/0x06B50B6feFd8FE7a7D808ab0DB0b03692e5351Fb
