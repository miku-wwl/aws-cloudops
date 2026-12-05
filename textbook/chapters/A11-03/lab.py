"""Offline policy gate and failover critical-path exercises for a fictional bank."""

from dataclasses import dataclass


def authorized(*, identity_allows, scp_allows, rcp_allows, explicit_deny, resource_allows=True):
    """Cross-account exercise assumes all listed layers apply to both accounts."""
    return all((identity_allows, scp_allows, rcp_allows, resource_allows)) and not explicit_deny


@dataclass(frozen=True)
class Step:
    minutes: int
    needs: tuple[str, ...] = ()


def recovery_minutes(graph, gate):
    """Earliest end for a dependency graph whose independent tasks may run concurrently."""
    completion = {}

    def schedule(name, ancestry):
        if name in ancestry:
            raise ValueError(f'cycle at {name}')
        if name not in completion:
            task = graph[name]
            if task.minutes < 0:
                raise ValueError('duration cannot be negative')
            start = max((schedule(dep, ancestry | {name}) for dep in task.needs), default=0)
            completion[name] = start + task.minutes
        return completion[name]

    return schedule(gate, set())


def estimated_loss_minutes(*, disruption_at, latest_recoverable_commit):
    if not 0 <= latest_recoverable_commit <= disruption_at:
        raise ValueError('inconsistent recovery timestamp')
    return disruption_at - latest_recoverable_commit


BANKING_DR = {
    'declare': Step(5),
    'keys-and-network': Step(12, ('declare',)),
    'compute': Step(10, ('declare',)),
    'restore-db': Step(25, ('keys-and-network',)),
    'reconcile-ledger': Step(12, ('restore-db',)),
    'riskcase': Step(8, ('restore-db','compute')),
    'accept-traffic': Step(6, ('reconcile-ledger','riskcase')),
}
