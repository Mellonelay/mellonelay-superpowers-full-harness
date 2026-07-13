from __future__ import annotations

from enum import Enum


class WorkflowState(str, Enum):
    CREATED = "created"
    ANCHORED = "anchored"
    DISCOVERED = "discovered"
    MEASURED = "measured"
    CORRECTION_REQUIRED = "correction_required"
    AWAITING_APPROVAL = "awaiting_approval"
    CORRECTED = "corrected"
    VERIFICATION_REQUIRED = "verification_required"
    VERIFIED = "verified"
    ADJUDICATION_REQUIRED = "adjudication_required"
    ADJUDICATED = "adjudicated"
    RELEASABLE = "releasable"
    BLOCKED = "blocked"
    INDETERMINATE = "indeterminate"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SUPERSEDED = "superseded"


class ActorKind(str, Enum):
    USER = "user"
    MODEL = "model"
    SYSTEM = "system"
    EXTERNAL_POLICY = "external_policy"
    QUORUM = "quorum"


class ApprovalState(str, Enum):
    PENDING = "pending"
    PREAUTHORIZED = "preauthorized"
    APPROVED = "approved"
    DENIED = "denied"


class ApprovalOutcome(str, Enum):
    ALLOW = "allow"
    BLOCKED = "blocked"
    APPROVAL_REQUIRED = "approval_required"


class ConstraintEffect(str, Enum):
    PRESERVED = "preserved"
    MODIFIED = "modified"
    REMOVED = "removed"
    UNKNOWN = "unknown"


class ProofClass(str, Enum):
    ENUMERATED = "enumerated"
    OPENED = "opened"
    STRUCTURALLY_PARSED = "structurally_parsed"
    SEMANTICALLY_READ = "semantically_read"
    VISUALLY_INSPECTED = "visually_inspected"
    RUNTIME_VERIFIED = "runtime_verified"
    INDEPENDENTLY_ADJUDICATED = "independently_adjudicated"


class EvidenceResult(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    INDETERMINATE = "indeterminate"


class DriftStatus(str, Enum):
    NO_DRIFT = "no_drift"
    CORRECTABLE_DRIFT = "correctable_drift"
    APPROVAL_REQUIRED = "approval_required"
    INDETERMINATE = "indeterminate"


class Verdict(str, Enum):
    VERIFIED = "verified"
    REFUTED = "refuted"
    BLOCKED = "blocked"
    INDETERMINATE = "indeterminate"
