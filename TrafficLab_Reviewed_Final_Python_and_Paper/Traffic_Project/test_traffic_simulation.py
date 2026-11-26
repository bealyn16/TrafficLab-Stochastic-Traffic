"""Verification tests for the submitted stochastic model."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
from traffic_simulation import (
    ROUTES, Route, DEFAULT_STOP, DEFAULT_LIGHT, load_distribution,
    deterministic_travel_min, simulate, summary, sensitivity_data, run_experiments, sample_stop_sign_delay, sample_traffic_light_delay
)

class TestTrafficModel(unittest.TestCase):
    def test_baseline_driving(self):
        self.assertAlmostEqual(deterministic_travel_min(ROUTES[0]),60*8/28)
    def test_zero_delay(self):
        a=simulate(ROUTES[0],100,42,delay_scale=0)
        self.assertTrue(np.allclose(a[:,0],a[:,1]))
    def test_seed_reproducible(self):
        self.assertTrue(np.array_equal(simulate(ROUTES[0],200,42), simulate(ROUTES[0],200,42)))
    def test_decomposition(self):
        a=simulate(ROUTES[0],200,42)
        self.assertTrue(np.allclose(a[:,0],a[:,1]+a[:,2]+a[:,3]))
    def test_nonnegative(self):
        a=simulate(ROUTES[1],200,42)
        self.assertTrue((a[:,2:]>=0).all())
    def test_route_without_intersections(self):
        r=Route('No stops',5,50,0,0)
        self.assertTrue(np.allclose(simulate(r,30,3)[:,0],6))
    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):simulate(ROUTES[0],0,42)
        with self.assertRaises(ValueError):simulate(ROUTES[0],100,42,delay_scale=-1)
        with self.assertRaises(ValueError):Route('Bad',5,0,1,1)
    def test_multiplier_sensitivity(self):
        out=sensitivity_data(ROUTES,200,42)
        for route in ROUTES:
            means=[r['mean_minutes'] for r in out if r['route']==route.name]
            self.assertTrue(all(x <= y+1e-12 for x,y in zip(means,means[1:])))
    def test_csv_loading(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'observed.csv'
            p.write_text('delay_seconds,frequency\n5,3\n10,1\n',encoding='utf-8')
            self.assertEqual(load_distribution(p,DEFAULT_STOP),[(5,3),(10,1)])
    def test_separate_delay_samplers(self):
        rng = np.random.default_rng(123)
        self.assertEqual(sample_stop_sign_delay(rng, [(7, 1)]), 7)
        self.assertEqual(sample_traffic_light_delay(rng, [(18, 1)]), 18)

    def test_reject_fractional_csv_frequency(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'bad.csv'
            p.write_text('delay_seconds,frequency\n5,2.5\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                load_distribution(p, DEFAULT_STOP)

    def test_report_exports(self):
        with tempfile.TemporaryDirectory() as t:
            base,sens,repeats=run_experiments(t)
            self.assertEqual(len(base),2)
            self.assertEqual(len(sens),10)
            self.assertEqual(len(repeats),40)
            self.assertEqual(len(list((Path(t)/'results').glob('*.csv'))),4)

if __name__=='__main__': unittest.main()
