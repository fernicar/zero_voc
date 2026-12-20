"""Exhaustive Exact-Rational Verification Suite for zero-voc (v14)."""

from fractions import Fraction
import unittest

from audit_v14 import (
    analyze_branch_pool_petri_net,
    audit_channel_independence,
    audit_supergame,
    dissect_bimatrix,
    interaction_aligned_dominance,
)
from kernels_v14 import (
    Asymmetric3SCirculation,
    IntegerSlider3DKernel,
    SiphonMinKernel,
    Z3CubedHaarKernel,
)
from stream_v14 import COLLAPSE_MEAN, COLLAPSE_SUM, ConsequenceStream

DEMON_CRUSADE_TSV = """' tier: I_DemonCrusade
-2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cknight"
-1\t[]\t"interaction":"1"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dvampire"
2\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cshield"
-2\t[]\t"interaction":"2"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cshield"\t"vs":"Dvampire"
4\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cpriest"
7\t[]\t"interaction":"3"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dvampire"
-1\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dghoul"\t"vs":"Cknight"
-4\t[]\t"interaction":"4"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dghoul"
-2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dghoul"\t"vs":"Cshield"
0\t[]\t"interaction":"5"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cshield"\t"vs":"Dghoul"
-2\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dghoul"\t"vs":"Cpriest"
-1\t[]\t"interaction":"6"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dghoul"
-2\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cknight"
0\t[]\t"interaction":"7"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dzombie"
-1\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cshield"
1\t[]\t"interaction":"8"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cshield"\t"vs":"Dzombie"
-1\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cpriest"
-5\t[]\t"interaction":"9"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dzombie"
"""

THREE_PARTIES_TSV = """' tier: N_ThreeParties
-2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"faith"\t"party":"archers"
-1\t[]\t"interaction":"1"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"archers"
-1\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
-2\t[]\t"interaction":"2"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"archers"
0\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"faith"\t"party":"archers"
0\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"stamina"\t"party":"healers"
4\t[]\t"interaction":"5"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"healers"
4\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"6"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"healers"
0\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"stamina"\t"party":"healers"
0\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
-2\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
2\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"reload"\t"party":"lancers"
-1\t[]\t"interaction":"9"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"lancers"
-1\t[]\t"interaction":"10"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"10"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
-2\t[]\t"interaction":"10"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"lancers"
0\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
2\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"reload"\t"party":"lancers"
0\t[]\t"interaction":"12"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"12"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
"""


class TestSparringDiffGuardrails(unittest.TestCase):

    def test_row2_petri_net_exact_4_4_4_and_floyd_precondition(self):
        res = analyze_branch_pool_petri_net(THREE_PARTIES_TSV, thinker="person", branch_key="party")
        self.assertTrue(res["is_perpendicular"])
        self.assertEqual(res["detector_used"], "floyd_o1")
        self.assertEqual(res["cycles"], [["faith", "stamina", "reload"]])
        self.assertFalse(res["pool_roles"]["HP"]["is_one_to_one"])
        for edge in (("reload", "faith"), ("faith", "stamina"), ("stamina", "reload")):
            self.assertEqual(res["edge_flux"][edge]["matched_flux"], Fraction(4, 1))

    def test_row3_demon_crusade_aligned_dominance_ignores_per_cell_offsets(self):
        dom = interaction_aligned_dominance(DEMON_CRUSADE_TSV)
        self.assertEqual(dom["adjacency"]["Dghoul"], ["Cknight"])
        self.assertEqual(dom["adjacency"]["Dvampire"], ["Cshield"])
        self.assertEqual(dom["adjacency"]["Dzombie"], ["Cpriest"])
        self.assertEqual(dom["detector_used"], "dfs_complete")
        self.assertEqual(len(dom["cycles"]), 5)

    def test_row4_and_row8_lazy_stream_pluggable_collapse_and_ragged_lists(self):
        s = ConsequenceStream(scope="RaggedLottery", randomizer_contract="IID_CSPRNG")
        for line in [
            '3\t[]\t"option":"opt1"\t"state":"a"',
            '0\t[]\t"option":"opt1"\t"state":"b"',
            '0\t[]\t"option":"opt1"\t"state":"c"',
            '2\t[]\t"option":"opt2"\t"state":"x"',
            '0\t[]\t"option":"opt2"\t"state":"y"',
        ]:
            s << line
        self.assertEqual(s.measure(1, axes=["option"], collapse=COLLAPSE_SUM), {"opt1": Fraction(3, 1), "opt2": Fraction(2, 1)})
        self.assertEqual(s.measure(1, axes=["option"], collapse=COLLAPSE_MEAN), {"opt1": Fraction(1, 1), "opt2": Fraction(1, 1)})
        cert = s.certify_branches(axis="option")
        self.assertEqual(cert["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertTrue(cert["provisional"])

        rep = ConsequenceStream()
        for i in range(500):
            rep << f'1\t[]\t"interaction":"{i}"\t"option":"Rock"\t"vs":"Scissors"'
        self.assertEqual(len(rep.cells), 1)
        self.assertEqual(rep.measure(0, collapse=COLLAPSE_SUM), Fraction(500, 1))
        self.assertEqual(rep.measure(0, collapse=COLLAPSE_MEAN), Fraction(1, 1))

    def test_row7_label_invariant_bimatrix_dissector_and_gram_charpoly(self):
        rps_A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]
        rps_B = [[-x for x in r] for r in rps_A]
        dg_A = [[2, -1, -1], [-1, 2, -1], [-1, -1, 2]]
        dg_B = [[-x for x in r] for r in dg_A]
        dc_A = [[-2, 2, 4], [-1, -2, -2], [-2, -1, -1]]
        dc_B = [[-1, -2, 7], [-4, 0, -1], [0, 1, -5]]
        tj_A = [[-1, -1, 1], [-1, -1, 1], [1, -1, -1], [-1, 2, -1]]
        tj_B = [[-1, 1, -1], [0, 0, -1], [-1, -1, 1], [0, -1, 1]]

        c_rps = dissect_bimatrix(rps_A, rps_B, scope="E_RPS")
        c_dg = dissect_bimatrix(dg_A, dg_B, scope="G_DiceGuess")
        c_dc = dissect_bimatrix(dc_A, dc_B, scope="I_DemonCrusade")
        c_tj = dissect_bimatrix(tj_A, tj_B, scope="TierJ_4x3")

        self.assertEqual(c_rps["grade"], "ORBIT_INVARIANT")
        self.assertEqual(c_dg["grade"], "ORBIT_INVARIANT")
        self.assertEqual(c_dc["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertEqual(c_tj["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertEqual(c_dc["sign_topology"], c_dg["sign_topology"])
        self.assertEqual(c_rps["gram_charpoly"], (Fraction(1), Fraction(-24), Fraction(144), Fraction(0)))
        self.assertEqual(c_dg["gram_charpoly"], (Fraction(1), Fraction(-72), Fraction(1296), Fraction(0)))
        self.assertEqual(c_dc["gram_charpoly"], (Fraction(1), Fraction(-64), Fraction(900), Fraction(0)))
        self.assertEqual(c_tj["gram_charpoly"], (Fraction(1), Fraction(-36), Fraction(240), Fraction(0)))
        self.assertEqual(c_tj["cooperative_row_means"], [Fraction(-1, 3), Fraction(-1, 3), Fraction(-1, 3), Fraction(0, 1)])
        self.assertEqual(c_dc["cooperative_row_means"], [Fraction(4, 3), Fraction(-5, 3), Fraction(-4, 3)])

    def test_row9_supergame_parent_wrapping_defeasibility(self):
        rps_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(0, 1), "summary_variance": Fraction(2, 3)}
        slot_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(-1, 10), "summary_variance": Fraction(99, 100)}
        z3_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(0, 1), "summary_variance": Fraction(1676, 27)}

        escape = audit_supergame("TodayChoice_Casino", {"RPS": rps_cert, "SlotMachine": slot_cert})
        self.assertEqual(escape["parent_grade"], "NON_EQUALIZING")
        self.assertEqual(escape["strictly_dominated_children"], ["SlotMachine"])

        downgrade = audit_supergame("TodayChoice_Fair", {"RPS": rps_cert, "Z3_SpaceSim": z3_cert})
        self.assertEqual(downgrade["parent_grade"], "MEAN_EQUALIZING_ONLY")

    def test_row10_parallel_channel_independence_d6_vs_coset(self):
        d6_obs = [(face % 2, (face - 1) // 2) for face in range(1, 7)]
        self.assertTrue(audit_channel_independence(d6_obs)["independent"])
        c0 = Z3CubedHaarKernel.coset(0)
        self.assertTrue(audit_channel_independence([(w, s) for w, s, m in c0])["independent"])
        self.assertFalse(audit_channel_independence([((w, s), m) for w, s, m in c0])["independent"])


class TestExactIntegerKernelsV14(unittest.TestCase):

    def test_z3_cubed_haar_rank26_orbit_invariant_and_cosets(self):
        A, B = Z3CubedHaarKernel.payoff_matrices()
        cert = dissect_bimatrix(A, B, scope="Z3CubedHaar", randomizer_contract="IID_CSPRNG")
        self.assertEqual(cert["grade"], "ORBIT_INVARIANT")
        self.assertEqual(cert["rank"], 26)
        self.assertEqual(cert["nullity"], 1)
        self.assertFalse(cert["cooperative_drift_varies"])
        self.assertEqual(Z3CubedHaarKernel.coset_ev(0, 1), Fraction(2, 3))
        self.assertEqual(Z3CubedHaarKernel.coset_ev(1, 2), Fraction(2, 3))
        self.assertEqual(Z3CubedHaarKernel.coset_ev(2, 0), Fraction(2, 3))

    def test_integer_slider_3d_siphon_and_3s_circulation(self):
        k3 = IntegerSlider3DKernel(scale_m=4)
        grid = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
        for v1 in [(4, 0, 0), (4, 4, 0), (3, 1, 0), (4, 4, 4)]:
            self.assertEqual(sum((k3.resolve(v1, v2) for v2 in grid), Fraction(0, 1)), Fraction(0, 1))
        self.assertEqual(sum(k3.resolve_n_player([(4, 0, 0), (2, 4, 0), (0, 2, 4)]), Fraction(0, 1)), Fraction(0, 1))

        sm = SiphonMinKernel(scale_m=4)
        self.assertEqual(sum((sm.resolve((3, 2, 1), v2) for v2 in grid), Fraction(0, 1)), Fraction(0, 1))
        self.assertEqual(sum(sm.resolve_triple_siphon((4, 1, 0), (0, 3, 2), (2, 2, 4)), Fraction(0, 1)), Fraction(0, 1))

        for j in range(4):
            for s in range(5):
                self.assertEqual(sum(Asymmetric3SCirculation.resolve_3player_weighted(i, j, s)[0] for i in range(3)), 0)


if __name__ == "__main__":
    unittest.main()
