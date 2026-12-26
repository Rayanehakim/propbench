import tempfile
import unittest
from pathlib import Path

import numpy as np

import propbench as pb


class TestMaps(unittest.TestCase):
    def test_sources(self):
        pb.verify()
        counts = [len(data[0]) for n in pb.NAMES for flag in (True, False)
                  for _, data in pb.runs(n, flag)]
        self.assertEqual((len(counts), sum(counts)), (13,198))

    def test_round_trip(self):
        for name in pb.NAMES:
            rpm, t, p = pb.static_map(name)
            speed, power = pb.at_thrust(name,t)
            np.testing.assert_allclose(speed,rpm)
            np.testing.assert_allclose(power,p)

    def test_first_observation(self):
        t,p = pb.at_rpm('APC',2377)
        self.assertAlmostEqual(t,0.84746696,7)
        self.assertAlmostEqual(p,1.225*(2377/60)**3*.254**5*.0431)

    def test_equal_force(self):
        self.assertAlmostEqual(pb.at_thrust('GWS',4)[1],32.73735,4)

    def test_reject_extrapolation(self):
        for x in [-1,0,8,np.nan,np.inf]:
            with self.assertRaises(ValueError):
                pb.at_thrust('GWS',x)
        with self.assertRaises(ValueError):
            pb.efficiency('APC',.9)

    def test_overlap(self):
        for name in pb.NAMES:
            self.assertEqual(len(pb.efficiency(name,.5)),2)

    def test_density_scaling(self):
        np.testing.assert_allclose(pb.at_rpm('APC',4000,1),np.array(pb.at_rpm('APC',4000,2))/2)
        with self.assertRaises(ValueError):
            pb.static_map('APC',0)

    def test_held_out_points(self):
        self.assertEqual(len(pb.cross_validate('APC')),14)

    def test_synthetic_bench_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'trial.csv'
            file.write_text('prop,rpm,thrust_N,density_kg_m3\nAPC,2377,0.84746696,1.225\n')
            self.assertAlmostEqual(next(pb.bench(file))[-1],0,5)
