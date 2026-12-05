"""Synchronous, in-memory account-request contract exercise with a caller-supplied clock."""

from dataclasses import dataclass, field
from hashlib import sha256


@dataclass(frozen=True)
class Request:
    key: str
    owner: str
    ou: str
    region: str


@dataclass
class Job:
    request: Request
    state: str = 'REQUESTED'
    plan_hash: str | None = None
    approval: tuple[str, int] | None = None
    completed: set = field(default_factory=set)
    resume_from: str | None = None

    def expect(self, *valid):
        if self.state not in valid:
            raise ValueError(f'{self.state} is not valid here')

    def validate(self):
        self.expect('REQUESTED')
        if not self.request.owner or self.request.ou not in {'Workloads/NonProd','Sandbox'} or self.request.region not in {'ap-southeast-6','ap-southeast-2'}:
            self.state = 'FAILED'
            return
        self.state = 'VALIDATED'

    def plan(self, artifact):
        self.expect('VALIDATED','PLANNED','APPROVED')
        self.plan_hash = sha256(artifact).hexdigest()
        self.approval = None
        self.state = 'PLANNED'

    def approve(self, reviewer, *, now, expires):
        self.expect('PLANNED')
        if not reviewer or reviewer == self.request.owner or expires <= now:
            raise ValueError('need a separate reviewer and unexpired approval')
        self.approval = (self.plan_hash, expires)
        self.state = 'APPROVED'

    def apply(self, artifact, *, now):
        self.expect('APPROVED')
        digest = sha256(artifact).hexdigest()
        approved_digest, expires = self.approval
        if digest != approved_digest or now >= expires:
            self.approval = None
            self.state = 'PLANNED'
            raise ValueError('the exact artifact needs a current approval')
        self.state = 'PROVISIONING'

    def checkpoint(self, name, *, passed):
        transitions = {'account':('PROVISIONING','CUSTOMIZING'),'baseline':('CUSTOMIZING','VERIFYING'),
                       'independent-verification':('VERIFYING','READY')}
        before, after = transitions[name]
        self.expect(before)
        if not passed:
            self.resume_from = before
            self.state = 'FAILED'
            return
        self.completed.add(name)
        self.state = after

    def recover(self, *, reconciled):
        self.expect('FAILED','RECOVERING')
        if self.resume_from is None:
            raise ValueError('validation failure needs a corrected request')
        self.state = 'RECOVERING'
        if reconciled:
            self.state = self.resume_from
            self.resume_from = None

    def drift(self, *, desired_hash, observed_hash):
        self.expect('READY')
        return desired_hash != observed_hash

    def decommission(self, *, approved, retention_complete):
        self.expect('READY','DECOMMISSIONING')
        if not approved:
            raise ValueError('decommission requires its own approval')
        self.state = 'DECOMMISSIONING' if not retention_complete else 'RETIRED'


class Queue:
    def __init__(self):
        self.jobs = {}

    def submit(self, request):
        if not request.key:
            raise ValueError('missing idempotency key')
        existing = self.jobs.get(request.key)
        if existing and existing.request != request:
            raise ValueError('key already refers to a different request')
        if not existing:
            self.jobs[request.key] = Job(request)
        return self.jobs[request.key]
