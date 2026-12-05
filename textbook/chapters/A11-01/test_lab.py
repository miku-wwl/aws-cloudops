import unittest

from lab import Directory, decision


class IdentityLifecycle(unittest.TestCase):
    def setUp(self):
        self.directory = Directory({'risk-oncall': {('risk-prod', 'ReadIncident')}})
        self.grants = dict(role_allows=True, boundary_allows=True, scp_allows=True)

    def test_valid_saml_without_scim_or_group_gets_no_account(self):
        self.assertEqual(self.directory.account_tiles('ana', saml_valid=True), set())
        self.directory.sync('ana', {'billing'})
        self.assertEqual(self.directory.account_tiles('ana', saml_valid=True), set())

    def test_scim_does_not_make_invalid_saml_valid(self):
        self.directory.sync('ana', {'risk-oncall'})
        self.assertEqual(self.directory.account_tiles('ana', saml_valid=False), set())

    def test_move_changes_new_assignments(self):
        self.directory.sync('ana', {'risk-oncall'})
        self.assertEqual(self.directory.account_tiles('ana', saml_valid=True), {('risk-prod', 'ReadIncident')})
        self.directory.sync('ana', {'billing'})
        self.assertEqual(self.directory.account_tiles('ana', saml_valid=True), set())

    def test_leaver_denies_new_session_but_existing_one_has_a_clock(self):
        self.directory.sync('ana', {'risk-oncall'})
        session = self.directory.issue('ana', 'risk-prod', 'ReadIncident', now=5, duration=60, saml_valid=True)
        self.directory.sync('ana', set(), active=False)
        with self.assertRaises(PermissionError):
            self.directory.issue('ana', 'risk-prod', 'ReadIncident', now=10, duration=60, saml_valid=True)
        self.assertEqual(decision(session, now=10, **self.grants), 'ALLOW')
        self.assertEqual(decision(session, now=10, emergency_deny=True, **self.grants), 'ORGANIZATION_DENY')
        self.assertEqual(decision(session, now=65, **self.grants), 'SESSION_EXPIRED')

    def test_role_boundary_and_scp_each_gate_an_issued_session(self):
        self.directory.sync('ana', {'risk-oncall'})
        session = self.directory.issue('ana', 'risk-prod', 'ReadIncident', now=1, duration=10, saml_valid=True)
        self.assertEqual(decision(session, now=2, **(self.grants | {'boundary_allows':False})), 'ROLE_SCOPE_DENY')
        self.assertEqual(decision(session, now=2, **(self.grants | {'scp_allows':False})), 'ORGANIZATION_DENY')
