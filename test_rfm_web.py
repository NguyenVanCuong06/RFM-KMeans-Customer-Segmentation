import unittest

import joblib
import pandas as pd

from app import app, metrics
from train_final_model import DATA, FEATURES, prepare


class RfmTests(unittest.TestCase):
    def test_invoice_lines(self):
        raw = pd.DataFrame(dict(InvoiceNo=['A', 'A', 'C1', 'B'],
                                InvoiceDate=['2011-01-01'] * 3 + ['2011-01-03'],
                                CustomerID=[1, 1, 1, 2], Quantity=[1, 2, 3, 1],
                                UnitPrice=[10, 10, 10, 5]))
        _, rfm, _ = prepare(raw)
        self.assertEqual(rfm.loc[1].tolist(), [3, 1, 30])

    def test_saved_model(self):
        df = pd.read_csv(DATA / 'customer_segments.csv')
        model = joblib.load(DATA / 'rfm_pipeline.pkl')
        self.assertTrue((model.predict(df[FEATURES]) == df.Cluster).all())
        self.assertEqual([r['k'] for r in metrics()['rows']], list(range(2, 11)))

    def test_web(self):
        client = app.test_client()
        for url in ['/', '/data?customer_id=%5B', '/rfm?customer_id=%5B',
                    '/report', '/evaluation', '/kmeans', '/predict']:
            self.assertEqual(client.get(url).status_code, 200, url)
        for value, status in [('8500', 200), ('nan', 400), ('-2', 400)]:
            response = client.post('/predict', data=dict(Recency=10, Frequency=15, Monetary=value))
            self.assertEqual(response.status_code, status)
