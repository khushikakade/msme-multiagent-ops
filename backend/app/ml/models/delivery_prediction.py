"""Baseline ML model for predicting order production & delivery duration."""

import numpy as np
from sklearn.ensemble import RandomForestRegressor


class DeliveryPredictionModel:
    """Random forest regressor baseline for estimating delivery days."""

    def __init__(self) -> None:
        self._model = RandomForestRegressor(n_estimators=50, random_state=42)
        self._is_fitted = False

    def fit(self, features: np.ndarray, target_days: np.ndarray) -> None:
        """Fit regressor on order/capacity features and observed delivery days."""
        self._model.fit(features, target_days)
        self._is_fitted = True

    def predict_days(self, features: np.ndarray) -> np.ndarray:
        """Predict estimated delivery duration in days."""
        if not self._is_fitted:
            raise RuntimeError(
                "DeliveryPredictionModel must be fitted before inference."
            )
        return self._model.predict(features)
