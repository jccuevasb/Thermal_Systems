import math
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"Python"))
import csp_model as m

class TestModel(unittest.TestCase):
    def test_energy_and_mass(self):
        r=m.solve()
        self.assertAlmostEqual(r["salt_mdot"]*1500*275,1e6)
        self.assertAlmostEqual(r["rankine"]["net_cycle_W"]+r["rankine"]["condenser_W"],1e6)
        self.assertAlmostEqual(r["salt_inventory_kg"]/r["salt_mdot"],4*3600)
        self.assertAlmostEqual(r["Lpre_m"]+r["Lboil_m"],20)
        self.assertAlmostEqual(r["tube_mdot"]*8,r["rankine"]["mdot"])
    def test_limits(self):
        for x in [0,.1,.5,1]:
            self.assertAlmostEqual(m.holdup_density(x),1/(m.VF+x*(m.VG-m.VF)))
            self.assertAlmostEqual(m.momentum_volume(x),m.VF+x*(m.VG-m.VF))
        r=m.boiling_dp(100,.025,10,math.pi/2,.02,0)
        self.assertEqual(r["acc_Pa"],0)
        self.assertAlmostEqual(r["grav_Pa"],m.RHOF*m.g*10)
        self.assertEqual(m.boiling_dp(100,.025,10,0,.02,1)["grav_Pa"],0)
    def test_gravity_and_slip(self):
        self.assertLess(m.alpha(.2,2),m.alpha(.2))
        r=m.solve()
        self.assertGreater(r["boiling_slip2"]["grav_Pa"],r["boiling_HEM"]["grav_Pa"])
        self.assertEqual(r["boiling_slip2"]["acc_Pa"],r["boiling_HEM"]["acc_Pa"])
        self.assertAlmostEqual(r["boiling_HEM"]["mean_rho"],m.trapz(m.holdup_density,0,1),delta=.02)
    def test_lm_and_salt(self):
        r=m.solve()
        self.assertAlmostEqual(r["LM_at_x_half"]["F_TP"],r["LM_at_x_half"]["F_f"]*r["LM_at_x_half"]["phi_f2"])
        self.assertGreater(r["salt_pipe"]["Re"],4000)
        self.assertAlmostEqual(m.darcy_factor(1000,0),.064)
        with self.assertRaises(ValueError): m.darcy_factor(3000,0)
        with self.assertRaises(ValueError): m.alpha(1.1)
if __name__=="__main__": unittest.main()
