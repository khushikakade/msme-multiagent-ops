"""Baseline ML model for predicting on-time supplier fulfilment probability."""

import numpy as np
from sklearn.linear_model import LogisticRegression


class SupplierReliabilityModel:
    """Logistic regression baseline for supplier on-time delivery prediction.

    Note: Intended for training on historical supplier records; synthetic data
    may be used for software testing only.
    """

    def __init__(self) -> None:
        self._model = LogisticRegression(random_state=42)
        self._is_fitted = False

    def fit(self, features: np.ndarray, labels: np.ndarray) -> None:
        """Fit the baseline classifier on [lead_time_days, past_on_time_rate, moq]."""
        self._model.fit(features, labels)
        self._is_fitted = True

    def predict_on_time_probability(self, features: np.ndarray) -> np.ndarray:
        """Return probability of on-time fulfilment (class 1)."""
        if not self._is_fitted:
            raise RuntimeError(
                "SupplierReliabilityModel must be fitted before inference."
            )
        return self._model.predict_proba(features)[:, 1]
