"""Small regression tests; no contest inputs or expensive course dispatch."""
import unittest

import gurobipy as gp
import numpy as np

from .awarded_campaign import summarized
from .campaign import rank_points, summarize
from .dispatch import DailyLP, FullAwardInfeasible
from .model import Surrogate, solve
from tools.activsg2000.dcopf import Branch, Bus, Generator


class ModelTests(unittest.TestCase):
    def test_psd_projection_and_bill_gradient(self):
        m = np.array([500., 1000.])
        p = np.array([[1., 2.], [2., 1.]])
        gamma = np.array([[[.01, .02], [.01, -.01]], [[0., 0.], [.01, .01]]])
        w = np.array([.6, .4])
        s = Surrogate(p, gamma, w, m)
        c, q, raw, eigen = s.coefficients()
        self.assertLess(eigen[0], 0)
        self.assertGreaterEqual(np.linalg.eigvalsh(q)[0], -1e-12)
        np.testing.assert_allclose(c, w @ (p-gamma @ m))
        self.assertAlmostEqual(float(c@m + m@raw@m), float(w@p@m))
        ref_bill, gradient = s.scenario_affine()
        perturbation = np.array([.001, -.002])
        actual = (p + gamma@perturbation) @ (m+perturbation)
        np.testing.assert_allclose(actual-ref_bill, gradient@perturbation, atol=1e-6, rtol=0)

    def test_miqp_risk_and_hosting(self):
        buses = ["1", "2", "3"]
        # Bus 1 is cheap on average but expensive in the worst scenario.
        p = np.array([[1., 2., 4.], [5., 2., 4.]])
        s = Surrogate(p, np.zeros((2,3,3)), np.array([.9,.1]), np.array([750.,750.,0.]))
        hosting = {"1": 1.3*925, "2": 1.3*1500, "3": 1.3*1500}
        risk_neutral, meta = solve(s, hosting, buses, 2, 0, 500, time_limit=10)
        risk_averse, _ = solve(s, hosting, buses, 2, .25, 500, time_limit=10)
        np.testing.assert_array_equal(risk_neutral, [925,575,0])
        np.testing.assert_array_equal(risk_averse, [250,1250,0])
        self.assertEqual(meta["active"]["hosting_grid_cap"], ["1"])

    def test_weighted_results_and_a1(self):
        self.assertEqual([rank_points(x) for x in range(1,11)], [5,5,4,4,3,3,2,2,1,1])
        rows = {field: dict(scope="joint", class_award_mw=15000, class_alpha=1, alpha=1,
                            bill_usd=bill, rank=rank, gap_to_top_usd=gap)
                for field, bill, rank, gap in (("a", 10, 1, 0), ("b", 20, 3, 4))}
        summary = summarize((("1",1500),), rows, {"a":.75,"b":.25})
        self.assertEqual((summary["bill_usd"],summary["rank"],summary["first"],summary["points"]),
                         (12.5,1.5,.75,4.75))
        self.assertTrue(summary["a1"])
        rows["b"]["scope"] = "joint_projection"
        self.assertFalse(summarize((("1",1500),), rows, {"a":.75,"b":.25})["a1"])

    def test_fixed_award_coverage_is_own_award_not_class(self):
        rows = dict(a=dict(scope="fixed_awards_joint", award_mw=1500, class_award_mw=11400,
                           bill_usd=10, rank=2, gap_to_top_usd=3))
        self.assertTrue(summarized((("1",1500),), rows, {"a":1.})["a1"])
        rows["b"] = dict(scope="fixed_awards_infeasible")
        result = summarized((("1",1500),), rows, {"a":.6,"b":.4})
        self.assertFalse(result["a1"])
        self.assertEqual((result["coverage"],result["infeasible"]),(.6,["b"]))

    def test_dispatch_certificate_respects_feasible_load(self):
        buses = (Bus("1",0.,True), Bus("2",0.))
        generators = (Generator("g","1",0.,10.,1.),)
        branches = (Branch("line","1","2",1.,4.),)
        with gp.Env(empty=True) as env:
            env.setParam("OutputFlag",0)
            env.start()
            lp = DailyLP([(buses,generators,branches,{})]*24, (), {}, ["1","2"], 0, env, True)
            try:
                lp.solve(np.array([0.,4.]))
                with self.assertRaises(FullAwardInfeasible) as exc:
                    lp.solve(np.array([0.,5.]))
                a, rhs = exc.exception.coefficients, exc.exception.lower
                self.assertIsNotNone(a)
                self.assertGreaterEqual(a @ [0.,4.],rhs-1e-7)
                self.assertLess(a @ [0.,5.],rhs)
                with self.assertRaises(FullAwardInfeasible) as phase:
                    lp._phase_one(np.array([0.,5.]))
                a, rhs = phase.exception.coefficients, phase.exception.lower
                self.assertGreaterEqual(a @ [0.,4.],rhs-1e-6)
                self.assertLess(a @ [0.,5.],rhs)
            finally:
                lp.close()


if __name__ == "__main__":
    unittest.main()
