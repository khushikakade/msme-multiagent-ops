"""Baseline ML model for classifying order delay/margin/cancellation risk."""

import numpy as np
from sklearn.linear_model import LogisticRegression


class OrderRiskModel:
    """Binary risk classifier baseline for flagging high-risk orders."""

    def __init__(self) -> None:
        self._model = LogisticRegression(random_state=42)
        self._is_fitted = False

    def fit(self, features: np.ndarray, risk_labels: np.ndarray) -> None:
        """Fit classifier on order features and binary risk labels (0=low, 1=high)."""
        self._model.fit(features, risk_labels)
        self._is_fitted = True

    def predict_risk_probability(self, features: np.ndarray) -> np.ndarray:
        """Return probability of high order risk (class 1)."""
        if not self._is_fitted:
            raise RuntimeError("OrderRiskModel must be fitted before inference.")
        return self._model.predict_proba(features)[:, 1]
