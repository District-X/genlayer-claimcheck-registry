"""Direct-mode tests for ClaimCheck Registry.

Run: PYTHONPATH=. pytest tests/direct/ -v (requires genlayer-test).
Covers claim registration, per-submitter indexing, LLM checking
(mocked) for supported/unsupported/unclear, one-check permanence,
and malformed/inconsistent verdict rejection. Multi-validator
consensus is Studio integration scope, as with the sibling primitives.
"""

import json

import pytest

from tests.direct.conftest import to_hex

SOURCE = "https://example.com/report"


def _submit(direct_vm, contract, submitter, statement="The release shipped in February."):
    direct_vm.sender = submitter
    return contract.submit_claim(statement, SOURCE)


def _mock_verdict(direct_vm, payload):
    direct_vm.mock_web(r".*example\.com/report.*",
                       {"status": 200, "body": "Stable release shipped 12 February."})
    direct_vm.mock_llm(r".*Check whether a source page supports.*",
                       json.dumps(payload))


def test_submit_claim_pending(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    cid = _submit(direct_vm, c, direct_alice)
    assert cid == "claim_0"
    claim = c.get_claim(cid)
    assert claim["submitter"] == to_hex(direct_alice)
    assert claim["status"] == "pending" and claim["verdict"] == ""
    assert claim["checked_at"] == 0
    assert c.get_claim_count() == 1


def test_submit_empty_rejected(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    direct_vm.sender = direct_alice
    with pytest.raises(Exception):
        c.submit_claim("", SOURCE)
    with pytest.raises(Exception):
        c.submit_claim("A claim.", "")


def test_claims_indexed_per_submitter(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice, "First claim.")
    _submit(direct_vm, c, direct_bob, "Bob's claim.")
    _submit(direct_vm, c, direct_alice, "Second claim.")
    assert c.get_claims_by_submitter(to_hex(direct_alice)) == ["claim_0", "claim_2"]
    assert c.get_claims_by_submitter(to_hex(direct_bob)) == ["claim_1"]
    assert c.get_claim_count() == 3


def test_check_supported(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice)
    _mock_verdict(direct_vm, {"supported": True, "code": "supported"})
    direct_vm.sender = direct_bob  # anyone may trigger the check
    c.check_claim("claim_0")
    claim = c.get_claim("claim_0")
    assert claim["status"] == "checked" and claim["verdict"] == "supported"
    assert claim["checker"] == to_hex(direct_bob)
    assert claim["checked_at"] >= claim["submitted_at"]


def test_check_unsupported(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice, "The release shipped in January.")
    _mock_verdict(direct_vm, {"supported": False, "code": "unsupported"})
    c.check_claim("claim_0")
    assert c.get_claim("claim_0")["verdict"] == "unsupported"


def test_check_unclear(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice, "The team celebrated with cake.")
    _mock_verdict(direct_vm, {"supported": False, "code": "unclear"})
    c.check_claim("claim_0")
    claim = c.get_claim("claim_0")
    assert claim["status"] == "checked" and claim["verdict"] == "unclear"


def test_double_check_rejected(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice)
    _mock_verdict(direct_vm, {"supported": True, "code": "supported"})
    c.check_claim("claim_0")
    _mock_verdict(direct_vm, {"supported": False, "code": "unsupported"})
    with pytest.raises(Exception):  # verdict is permanent
        c.check_claim("claim_0")
    assert c.get_claim("claim_0")["verdict"] == "supported"


def test_inconsistent_verdict_reverts(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice)
    _mock_verdict(direct_vm, {"supported": True, "code": "unsupported"})
    with pytest.raises(Exception):
        c.check_claim("claim_0")
    claim = c.get_claim("claim_0")
    assert claim["status"] == "pending" and claim["verdict"] == ""


def test_malformed_verdict_reverts(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    _submit(direct_vm, c, direct_alice)
    _mock_verdict(direct_vm, {"supported": "yes", "code": "maybe"})
    with pytest.raises(Exception):
        c.check_claim("claim_0")
    assert c.get_claim("claim_0")["status"] == "pending"


def test_unknown_claim_rejected(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy("contracts/claimcheck_registry.py")
    with pytest.raises(Exception):
        c.get_claim("claim_99")
    with pytest.raises(Exception):
        c.check_claim("claim_99")
    assert c.get_claims_by_submitter(to_hex(direct_alice)) == []
