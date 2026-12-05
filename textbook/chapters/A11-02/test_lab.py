import unittest

from lab import Route, conversation, lookup


class Routing(unittest.TestCase):
    def setUp(self):
        self.dx = Route('10.80.0.0/16', 'dx', 200, (64520, 64530))
        self.vpn = Route('10.80.0.0/16', 'vpn', 100, (64520,))
        self.return_dx = Route('10.10.0.0/16', 'dx', 200, (64525,))
        self.return_vpn = Route('10.10.0.0/16', 'vpn', 100, (64525,))
        self.inspect = {'dx':'firewall-a','vpn':'firewall-b'}

    def result(self, fwd, rev):
        return conversation(fwd, rev, '10.10.2.5', '10.80.4.6', stateful_checkpoints=self.inspect)

    def test_primary_withdrawal_and_restoration(self):
        self.assertEqual(lookup([self.dx,self.vpn],'10.80.4.6'),self.dx)
        self.assertEqual(lookup([self.vpn],'10.80.4.6'),self.vpn)
        self.assertEqual(lookup([self.vpn,self.dx],'10.80.4.6'),self.dx)

    def test_more_specific_backup_wins_for_its_covered_space(self):
        specific = Route('10.80.4.0/24', 'vpn', 50, (64520,))
        self.assertEqual(lookup([self.dx,specific],'10.80.4.6'),specific)
        self.assertEqual(lookup([self.dx,specific],'10.80.5.6'),self.dx)

    def test_return_table_and_stateful_symmetry_are_independent(self):
        self.assertEqual(self.result([self.dx],[]),'NO_BIDIRECTIONAL_ROUTE')
        self.assertEqual(self.result([self.vpn],[self.return_dx]),'ASYMMETRIC_INSPECTION')
        self.assertEqual(self.result([self.vpn],[self.return_vpn]),'PATHS_ELIGIBLE')

    def test_med_within_same_neighbor_as(self):
        first=Route('10.80.0.0/16','a',100,(64520,),30)
        second=Route('10.80.0.0/16','b',100,(64520,),15)
        other=Route('10.80.0.0/16','z',100,(64525,),0)
        self.assertEqual(lookup([other,first,second],'10.80.4.6'),second)
