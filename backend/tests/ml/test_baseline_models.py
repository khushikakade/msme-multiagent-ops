"""Tests for baseline ML models (using synthetic data for software testing)."""

import numpy as np
from app.ml.models.delivery_prediction import DeliveryPredictionModel
from app.ml.models.order_risk import OrderRiskModel
from app.ml.models.supplier_reliability import SupplierReliabilityModel


def test_baseline_ml_models_fit_and_predict() -> None:
    """All three baseline ML models fit and return valid predictions."""
    x = np.array(
        [
            [2.0, 0.9, 10.0],
            [10.0, 0.4, 50.0],
            [3.0, 0.85, 20.0],
            [12.0, 0.3, 60.0],
        ]
    )
    y_cls = np.array([1, 0, 1, 0])
    y_days = np.array([3.0, 14.0, 4.0, 16.0])

    rel = SupplierReliabilityModel()
    rel.fit(x, y_cls)
    probs = rel.predict_on_time_probability(x[:2])
    assert probs.shape == (2,)
    assert np.all((probs >= 0.0) & (probs <= 1.0))

    risk = OrderRiskModel()
    risk.fit(x, y_cls)
    r_probs = risk.predict_risk_probability(x[:2])
    assert r_probs.shape == (2,)

    deliv = DeliveryPredictionModel()
    deliv.fit(x, y_days)
    preds = deliv.predict_days(x[:2])
    assert preds.shape == (2,)
