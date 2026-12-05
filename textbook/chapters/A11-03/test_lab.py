import unittest

from lab import BANKING_DR, Step, authorized, estimated_loss_minutes, recovery_minutes


class GovernanceAndRecovery(unittest.TestCase):
    def test_controls_cannot_grant_missing_permissions(self):
        self.assertFalse(authorized(identity_allows=False, scp_allows=True, rcp_allows=True, explicit_deny=False))
        self.assertFalse(authorized(identity_allows=True, scp_allows=True, rcp_allows=True, resource_allows=False, explicit_deny=False))
        self.assertTrue(authorized(identity_allows=True, scp_allows=True, rcp_allows=True, explicit_deny=False))

    def test_explicit_deny_and_resource_boundaries(self):
        self.assertFalse(authorized(identity_allows=True, scp_allows=True, rcp_allows=True, explicit_deny=True))
        self.assertFalse(authorized(identity_allows=True, scp_allows=True, rcp_allows=False, explicit_deny=False))

    def test_critical_path_and_rpo_are_separate(self):
        self.assertEqual(recovery_minutes(BANKING_DR,'accept-traffic'),60)
        slow_keys = BANKING_DR | {'keys-and-network':Step(27,('declare',))}
        self.assertEqual(recovery_minutes(slow_keys,'accept-traffic'),75)
        self.assertEqual(estimated_loss_minutes(disruption_at=88,latest_recoverable_commit=83),5)

    def test_invalid_recovery_plans_fail_visibly(self):
        with self.assertRaisesRegex(ValueError,'cycle'):
            recovery_minutes({'a':Step(2,('b',)),'b':Step(3,('a',))},'a')
        with self.assertRaises(KeyError):
            recovery_minutes({'a':Step(0,('missing',))},'a')
