# Submission package — ClaimCheck Registry (Builder, Intelligent Contracts, 0–500 PTS)

Status: DRAFT terbangun lokal 28 Des 2026 — belum publish GitHub, belum
deploy, belum submit Portal. Menunggu persetujuan pengguna.
Contribution date: (diisi saat deploy, format dd/mm/yyyy — sebutkan ke
pengguna sebelum form disentuh)

Title: ClaimCheck Registry — permanent LLM-verified claim registry

Notes (683/1.000 karakter):
ClaimCheck Registry is a permanent, LLM-verified claim registry for GenLayer: anyone registers an exact claim plus the source URL said to support it (uneditable once stored), then anyone triggers the one check — validators fetch the source and judge by LLM consensus whether it supports the claim. The verdict is enumerable and consistency-checked (Boolean supported flag must be true exactly when the code is 'supported'; malformed or inconsistent verdicts revert and record nothing). Verdicts are supported/unsupported/unclear, stored once with checker and timestamp, and searchable per submitter so track records are public. No GEN is held. 10 direct tests pass, genvm-lint clean.

Evidence (akan dipakai sesudah publish + deploy):
1. GitHub Repository — https://github.com/District-X/genlayer-claimcheck-registry (belum dibuat)
2. GenLayer Explorer Contract — https://explorer-studio.genlayer.com/address/<alamat kontrak sesudah deploy dari Rabby pengguna>
