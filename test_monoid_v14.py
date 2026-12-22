"""Verify subtraction-free MonoidEngine across N=1, N=2, N=3, multi-party, ragged, and nested games."""

from fractions import Fraction
import unittest

from monoid_v14 import CommutativeCell, MonoidEngine


class TestSubtractionFreeMonoidEngine(unittest.TestCase):

    def test_commutative_and_associative_monoid_laws_no_sub(self):
        a = CommutativeCell().add(Fraction(1, 2)).add(Fraction(-3, 4))
        b = CommutativeCell().add(Fraction(5, 1))
        c = CommutativeCell().add(None).add(Fraction(1, 2))
        self.assertFalse(hasattr(a, "__sub__"))
        ab, ba = a + b, b + a
        self.assertEqual((ab.count, ab.total, ab.pmf), (ba.count, ba.total, ba.pmf))
        lhs, rhs = (a + b) + c, a + (b + c)
        self.assertEqual((lhs.count, lhs.absent_count, lhs.total, lhs.pmf),
                         (rhs.count, rhs.absent_count, rhs.total, rhs.pmf))
        self.assertTrue(lhs.has_fog)

    def test_n1_single_seat_and_n2_rps_same_unified_api(self):
        coin = MonoidEngine.from_tsv(
            '1\t\t"interaction":"1"\t"thinker":"person"\t"option":"H"\t"vs":"h"\n'
            '0\t\t"interaction":"2"\t"thinker":"person"\t"option":"H"\t"vs":"t"\n'
            '0\t\t"interaction":"3"\t"thinker":"person"\t"option":"T"\t"vs":"h"\n'
            '1\t\t"interaction":"4"\t"thinker":"person"\t"option":"T"\t"vs":"t"\n'
        )
        self.assertEqual(coin.audit_seat("person")["grade"], "ORBIT_INVARIANT")

        rps = MonoidEngine.from_tsv(
            '0\t\t"interaction":"1"\t"thinker":"person"\t"option":"R"\t"vs":"R"\n'
            '0\t\t"interaction":"1"\t"thinker":"RNG"\t"option":"R"\t"vs":"R"\n'
            '-1\t\t"interaction":"2"\t"thinker":"person"\t"option":"R"\t"vs":"P"\n'
            '1\t\t"interaction":"2"\t"thinker":"RNG"\t"option":"P"\t"vs":"R"\n'
            '1\t\t"interaction":"3"\t"thinker":"person"\t"option":"R"\t"vs":"S"\n'
            '-1\t\t"interaction":"3"\t"thinker":"RNG"\t"option":"S"\t"vs":"R"\n'
            '1\t\t"interaction":"4"\t"thinker":"person"\t"option":"P"\t"vs":"R"\n'
            '-1\t\t"interaction":"4"\t"thinker":"RNG"\t"option":"R"\t"vs":"P"\n'
            '0\t\t"interaction":"5"\t"thinker":"person"\t"option":"P"\t"vs":"P"\n'
            '0\t\t"interaction":"5"\t"thinker":"RNG"\t"option":"P"\t"vs":"P"\n'
            '-1\t\t"interaction":"6"\t"thinker":"person"\t"option":"P"\t"vs":"S"\n'
            '1\t\t"interaction":"6"\t"thinker":"RNG"\t"option":"S"\t"vs":"P"\n'
            '-1\t\t"interaction":"7"\t"thinker":"person"\t"option":"S"\t"vs":"R"\n'
            '1\t\t"interaction":"7"\t"thinker":"RNG"\t"option":"R"\t"vs":"S"\n'
            '1\t\t"interaction":"8"\t"thinker":"person"\t"option":"S"\t"vs":"P"\n'
            '-1\t\t"interaction":"8"\t"thinker":"RNG"\t"option":"P"\t"vs":"S"\n'
            '0\t\t"interaction":"9"\t"thinker":"person"\t"option":"S"\t"vs":"S"\n'
            '0\t\t"interaction":"9"\t"thinker":"RNG"\t"option":"S"\t"vs":"S"\n'
        )
        self.assertEqual(rps.audit_seat("person")["grade"], "ORBIT_INVARIANT")
        self.assertEqual(rps.audit_seat("RNG")["grade"], "ORBIT_INVARIANT")
        self.assertEqual(rps.audit_dominance_cycles()["cycles"], [["P", "R", "S"]])

    def test_demon_crusade_crippled_rps_and_n3_zero_subtraction(self):
        dc = MonoidEngine.from_tsv(
            '-2\t\t"interaction":"1"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cknight"\n'
            '-1\t\t"interaction":"1"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dvampire"\n'
            '2\t\t"interaction":"2"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cshield"\n'
            '-2\t\t"interaction":"2"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dvampire"\n'
            '4\t\t"interaction":"3"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cpriest"\n'
            '7\t\t"interaction":"3"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dvampire"\n'
            '-1\t\t"interaction":"4"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cknight"\n'
            '-4\t\t"interaction":"4"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"5"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cshield"\n'
            '0\t\t"interaction":"5"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"6"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cpriest"\n'
            '-1\t\t"interaction":"6"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"7"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cknight"\n'
            '0\t\t"interaction":"7"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dzombie"\n'
            '-1\t\t"interaction":"8"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cshield"\n'
            '1\t\t"interaction":"8"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dzombie"\n'
            '-1\t\t"interaction":"9"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cpriest"\n'
            '-5\t\t"interaction":"9"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dzombie"\n'
        )
        res = dc.audit_seat("person")
        self.assertTrue(res["cross_participant_parity"])
        self.assertFalse(res["drift_constant"])
        self.assertEqual(res["common_slice_means"], [Fraction(-5, 3), Fraction(4, 3), Fraction(-4, 3)])
        self.assertEqual(len(dc.audit_dominance_cycles()["cycles"]), 5)

        g3 = MonoidEngine.from_tsv(
            '60\t\t"interaction":"1"\t"thinker":"Smash"\t"option":"W1"\n'
            '60\t\t"interaction":"1"\t"thinker":"Slice"\t"option":"L1"\n'
            '60\t\t"interaction":"1"\t"thinker":"Spike"\t"option":"T1"\n'
            '60\t\t"interaction":"2"\t"thinker":"Smash"\t"option":"W2"\n'
            '60\t\t"interaction":"2"\t"thinker":"Slice"\t"option":"L2"\n'
            '60\t\t"interaction":"2"\t"thinker":"Spike"\t"option":"T2"\n'
        )
        for th in ("Smash", "Slice", "Spike"):
            self.assertEqual(g3.audit_seat(th)["grade"], "ORBIT_INVARIANT")


if __name__ == "__main__":
    unittest.main()
