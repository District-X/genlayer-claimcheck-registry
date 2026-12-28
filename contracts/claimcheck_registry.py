# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

# ClaimCheck Registry — a permanent, LLM-verified claim registry for GenLayer.
#
# Problem: claims circulate with a source link attached, but checking
# whether the source actually supports the claim is manual, unrecorded
# work. The same claim gets re-litigated in every thread, screenshots
# outlive corrections, and there is no neutral, timestamped record of
# "this source was read and did / did not support this statement".
#
# This contract is that record:
#   1. Anyone registers a claim: the exact statement plus the source URL
#      said to support it. Registration is permanent; the claim text and
#      source can never be edited afterwards, so the record cannot be
#      quietly rewritten.
#   2. Anyone then triggers the check. The contract fetches the source
#      page and validators judge, by LLM consensus through the
#      equivalence principle, whether the source supports the claim.
#      The verdict payload is enumerable and consistency-checked: a
#      Boolean "supported" flag plus a code ("supported" /
#      "unsupported" / "unclear"), where supported must be true exactly
#      when the code is "supported". Malformed or inconsistent verdicts
#      revert and record nothing, so a garbled judgement can never be
#      stored as fact.
#   3. The verdict, checker and check time are stored permanently, once:
#      a checked claim cannot be re-checked into a different answer.
#      Claims are searchable per submitter, so a submitter's track
#      record of supported vs unsupported claims is public.
#
# "Unclear" is a first-class outcome: a source that is unreachable,
# ambiguous, or simply does not address the claim is recorded as such
# instead of being forced into a yes/no the evidence does not carry.
#
# How this differs from the sibling primitives: the escrows and
# PredictionPot settle money between parties, AppealableModeration
# judges bonded content with an appeal round. ClaimCheck Registry holds
# no GEN and settles nothing between parties — it is a reusable,
# educational registry primitive showing equivalence-principle source
# assessment with a permanent public record.
#
# Network target: GenLayer Studio (61999) / Studio Next (61997).
# Author: Malaka (District-X) — Builder contribution, Dec 2026.

import json
from datetime import datetime

from dataclasses import dataclass
from genlayer import *


@allow_storage
@dataclass
class Claim:
    id: str
    submitter: Address
    statement: str
    source_url: str
    status: str  # pending | checked
    verdict: str  # "" | "supported" | "unsupported" | "unclear"
    checker: str  # hex address, "" until checked
    submitted_at: u256
    checked_at: u256  # 0 until checked


class ClaimCheckRegistry(gl.Contract):
    claims: TreeMap[str, Claim]
    by_submitter: TreeMap[str, str]  # submitter hex -> comma-joined claim ids
    claim_count: u256

    def __init__(self):
        self.claim_count = 0

    # -- internal helpers -------------------------------------------------

    def _now(self) -> int:
        raw = gl.message_raw["datetime"]
        if isinstance(raw, (int, float)):
            return int(raw)
        return int(datetime.fromisoformat(str(raw)).timestamp())

    def _get_claim(self, claim_id: str) -> Claim:
        if claim_id not in self.claims:
            raise gl.vm.UserError("Claim not found")
        return self.claims[claim_id]

    def _judge(self, statement: str, source_url: str) -> str:
        def judge() -> str:
            web_data = gl.nondet.web.render(source_url, mode="text")
            task = f"""
Check whether a source page supports a claim.

Claim:
{statement}

Source page content:
{web_data}

Respond in JSON:
{{
    "supported": bool, // true only if the source clearly supports the claim as stated
    "code": str // exactly one of: "supported" (the source clearly supports the claim), "unsupported" (the source contradicts the claim or clearly does not support it), "unclear" (the source is unreachable, ambiguous, or does not address the claim). "supported" must be true exactly when "code" is "supported", and false otherwise.
}}

It is mandatory that you respond only using the JSON format above,
nothing else. Don't include any other words or characters,
your output must be only JSON without any formatting prefix or suffix.
This result should be perfectly parsable by a JSON parser without errors.
        """
            result = gl.nondet.exec_prompt(task, response_format="json")
            return json.dumps(result, sort_keys=True)

        verdict = json.loads(gl.eq_principle.strict_eq(judge))
        supported = verdict.get("supported")
        code = verdict.get("code")
        if not isinstance(supported, bool) or code not in ("supported", "unsupported", "unclear"):
            raise gl.vm.UserError("Malformed verdict")
        if supported is not (code == "supported"):
            raise gl.vm.UserError("Inconsistent verdict")
        return str(code)

    # -- claim lifecycle ----------------------------------------------------

    @gl.public.write
    def submit_claim(self, statement: str, source_url: str) -> str:
        if statement == "" or source_url == "":
            raise gl.vm.UserError("Statement and source URL are required")

        claim_id = f"claim_{self.claim_count}"
        self.claim_count += 1
        submitter = gl.message.sender_address
        self.claims[claim_id] = Claim(
            id=claim_id,
            submitter=submitter,
            statement=statement,
            source_url=source_url,
            status="pending",
            verdict="",
            checker="",
            submitted_at=u256(self._now()),
            checked_at=0,
        )
        key = submitter.as_hex
        existing = self.by_submitter.get(key, "")
        self.by_submitter[key] = claim_id if existing == "" else f"{existing},{claim_id}"
        return claim_id

    @gl.public.write
    def check_claim(self, claim_id: str) -> None:
        # Anyone may trigger the one permanent check. A checked claim can
        # never be re-checked into a different verdict.
        claim = self._get_claim(claim_id)
        if claim.status != "pending":
            raise gl.vm.UserError("Claim has already been checked")

        verdict = self._judge(claim.statement, claim.source_url)
        claim.verdict = verdict
        claim.status = "checked"
        claim.checker = gl.message.sender_address.as_hex
        claim.checked_at = u256(self._now())

    # -- views --------------------------------------------------------------

    @gl.public.view
    def get_claim(self, claim_id: str) -> dict:
        claim = self._get_claim(claim_id)
        return {
            "id": claim.id,
            "submitter": claim.submitter.as_hex,
            "statement": claim.statement,
            "source_url": claim.source_url,
            "status": claim.status,
            "verdict": claim.verdict,
            "checker": claim.checker,
            "submitted_at": int(claim.submitted_at),
            "checked_at": int(claim.checked_at),
        }

    @gl.public.view
    def get_claims_by_submitter(self, submitter: str) -> list:
        ids = self.by_submitter.get(Address(submitter).as_hex, "")
        return [] if ids == "" else ids.split(",")

    @gl.public.view
    def get_claim_count(self) -> int:
        return int(self.claim_count)
