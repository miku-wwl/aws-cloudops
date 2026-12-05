"""Single-receiver route model. Generic BGP exercise, not a vendor route simulator."""

from dataclasses import dataclass
from ipaddress import ip_address, ip_network


@dataclass(frozen=True)
class Route:
    prefix: str
    via: str
    local_preference: int
    as_path: tuple[int, ...]
    med: int = 0


def lookup(routes, destination):
    address = ip_address(destination)
    matches = [(ip_network(r.prefix).prefixlen, r) for r in routes if address in ip_network(r.prefix)]
    if not matches:
        return None
    best_len = max(length for length, _ in matches)
    best_pref = max(r.local_preference for length, r in matches if length == best_len)
    finalists = [r for length, r in matches if length == best_len and r.local_preference == best_pref]
    shortest = min(len(r.as_path) for r in finalists)
    finalists = [r for r in finalists if len(r.as_path) == shortest]
    # Compare MED only between paths from each adjacent AS. Stable names model a final tie-break.
    by_as = {}
    for route in finalists:
        adjacent = route.as_path[0] if route.as_path else None
        incumbent = by_as.get(adjacent)
        if incumbent is None or (route.med, route.via) < (incumbent.med, incumbent.via):
            by_as[adjacent] = route
    return min(by_as.values(), key=lambda r: r.via)


def conversation(forward_routes, return_routes, source, target, *, stateful_checkpoints):
    fwd = lookup(forward_routes, target)
    rev = lookup(return_routes, source)
    if fwd is None or rev is None:
        return 'NO_BIDIRECTIONAL_ROUTE'
    if stateful_checkpoints.get(fwd.via) != stateful_checkpoints.get(rev.via):
        return 'ASYMMETRIC_INSPECTION'
    return 'PATHS_ELIGIBLE'
