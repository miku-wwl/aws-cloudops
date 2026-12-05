"""Offline teaching model. Explicit denies are inputs, not an IAM policy parser."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Session:
    user: str
    account: str
    role: str
    expires: int


@dataclass
class Directory:
    assignments: dict = field(default_factory=dict)
    groups_by_user: dict = field(default_factory=dict)

    def sync(self, user, groups, *, active=True):
        if active:
            self.groups_by_user[user] = set(groups)
        else:
            self.groups_by_user.pop(user, None)

    def account_tiles(self, user, *, saml_valid):
        if not saml_valid or user not in self.groups_by_user:
            return set()
        return {assignment for group in self.groups_by_user[user]
                for assignment in self.assignments.get(group, ())}

    def issue(self, user, account, role, *, now, duration, saml_valid):
        if duration <= 0:
            raise ValueError('duration must be positive')
        if (account, role) not in self.account_tiles(user, saml_valid=saml_valid):
            raise PermissionError('no eligible account assignment')
        return Session(user, account, role, now + duration)


def decision(session, *, now, role_allows, boundary_allows, scp_allows, emergency_deny=False):
    """Model a member-account identity-policy path with no resource-policy grant."""
    if now >= session.expires:
        return 'SESSION_EXPIRED'
    if emergency_deny or not scp_allows:
        return 'ORGANIZATION_DENY'
    if not boundary_allows or not role_allows:
        return 'ROLE_SCOPE_DENY'
    return 'ALLOW'
