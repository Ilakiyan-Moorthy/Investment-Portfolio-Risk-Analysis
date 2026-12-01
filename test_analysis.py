import unittest
import numpy as np
import pandas as pd
from analysis import prices, metrics, optimise, ASSETS
class Tests(unittest.TestCase):
    def test_drawdown(self):
        r=pd.Series([-.1,.2,-.25]); self.assertAlmostEqual(metrics(r)['Maximum drawdown'],-.25)
    def test_weights(self):
        w=optimise(prices().pct_change().dropna()[ASSETS]); self.assertAlmostEqual(w.sum(),1); self.assertTrue(np.all(w>=-1e-8)); self.assertTrue(np.all(w<=.40000001))
    def test_reproducibility(self):
        pd.testing.assert_frame_equal(prices(),prices())
if __name__=='__main__': unittest.main()
