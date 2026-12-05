import unittest

from lab import Queue, Request


class AccountDelivery(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()
        self.request = Request('ticket-20','owner','Workloads/NonProd','ap-southeast-6')
        self.job = self.queue.submit(self.request)

    def prepare(self):
        self.job.validate()
        self.job.plan(b'plan-A')
        self.job.approve('reviewer',now=10,expires=20)

    def complete(self):
        for name in ('account','baseline','independent-verification'):
            self.job.checkpoint(name,passed=True)

    def test_good_request_and_exact_apply_reaches_ready(self):
        self.prepare()
        self.job.apply(b'plan-A',now=19)
        self.complete()
        self.assertEqual(self.job.state,'READY')

    def test_policy_rejects_unapproved_ou_and_requester_cannot_approve(self):
        other = self.queue.submit(Request('other','owner','Security','ap-southeast-6'))
        other.validate()
        self.assertEqual(other.state,'FAILED')
        self.job.validate()
        self.job.plan(b'plan-A')
        with self.assertRaises(ValueError):
            self.job.approve('owner',now=10,expires=20)

    def test_expired_or_changed_plan_stops_execution(self):
        for artifact, now in ((b'plan-A',20),(b'plan-B',11)):
            with self.subTest(artifact=artifact,now=now):
                self.setUp()
                self.prepare()
                with self.assertRaises(ValueError):
                    self.job.apply(artifact,now=now)
                self.assertEqual(self.job.state,'PLANNED')
                self.assertIsNone(self.job.approval)

    def test_replan_invalidates_approval_and_duplicate_request_reuses_job(self):
        self.prepare()
        self.job.plan(b'plan-B')
        self.assertEqual(self.job.state,'PLANNED')
        self.assertIs(self.queue.submit(self.request),self.job)
        with self.assertRaises(ValueError):
            self.queue.submit(Request(self.request.key,'other','Sandbox','ap-southeast-2'))

    def test_provision_failure_is_reconciled_before_retry(self):
        self.prepare()
        self.job.apply(b'plan-A',now=12)
        self.job.checkpoint('account',passed=False)
        self.job.recover(reconciled=False)
        self.assertEqual(self.job.state,'RECOVERING')
        self.assertIs(self.queue.submit(self.request),self.job)
        self.job.recover(reconciled=True)
        self.complete()
        self.assertEqual(self.job.state,'READY')

    def test_verification_failure_requires_retry_without_recreating_account(self):
        self.prepare()
        self.job.apply(b'plan-A',now=12)
        self.job.checkpoint('account',passed=True)
        self.job.checkpoint('baseline',passed=True)
        self.job.checkpoint('independent-verification',passed=False)
        self.job.recover(reconciled=True)
        self.assertEqual(self.job.completed,{'account','baseline'})
        self.job.checkpoint('independent-verification',passed=True)
        self.assertEqual(self.job.state,'READY')

    def test_drift_and_decommission_retention_gate(self):
        self.prepare()
        self.job.apply(b'plan-A',now=12)
        self.complete()
        self.assertTrue(self.job.drift(desired_hash='wanted',observed_hash='found'))
        with self.assertRaises(ValueError):
            self.job.decommission(approved=False,retention_complete=True)
        self.job.decommission(approved=True,retention_complete=False)
        self.assertEqual(self.job.state,'DECOMMISSIONING')
        self.job.decommission(approved=True,retention_complete=True)
        self.assertEqual(self.job.state,'RETIRED')
