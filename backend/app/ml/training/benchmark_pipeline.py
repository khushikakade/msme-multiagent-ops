"""Training, evaluation, and MLflow tracking pipeline (synthetic/dev benchmarks)."""

import pickle
from pathlib import Path

import mlflow
import numpy as np
from sklearn.model_selection import train_test_split

from app.ml.evaluation.benchmark_metrics import (
    compute_classification_metrics,
    compute_regression_metrics,
)
from app.ml.models.delivery_prediction import DeliveryPredictionModel
from app.ml.models.order_risk import OrderRiskModel
from app.ml.models.supplier_reliability import SupplierReliabilityModel


def generate_synthetic_benchmark_data(
    n_samples: int = 200,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate deterministic synthetic data for software testing and dev benchmarks.

    Note: Synthetic data only — never claim these metrics as real-world performance.
    """
    rng = np.random.default_rng(seed)
    lead_time = rng.uniform(1.0, 15.0, size=n_samples)
    past_on_time = rng.uniform(0.3, 0.99, size=n_samples)
    moq = rng.uniform(10.0, 100.0, size=n_samples)
    features = np.column_stack([lead_time, past_on_time, moq])

    reliability_label = (past_on_time - 0.03 * lead_time > 0.45).astype(int)
    risk_label = (1 - reliability_label).astype(int)
    delivery_days = 2.0 + 0.8 * lead_time + rng.normal(0.0, 0.5, size=n_samples)
    return features, reliability_label, risk_label, delivery_days


def run_benchmark_training(
    artifact_dir: Path,
    tracking_uri: str,
    version: str = "v0.1.0-synthetic",
) -> dict[str, dict[str, float]]:
    """Train all 3 baseline models, log to MLflow, and save versioned artifacts."""
    artifact_dir.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("msme-ops-synthetic-benchmarks")

    x, y_rel, y_risk, y_days = generate_synthetic_benchmark_data()
    x_tr, x_te, rel_tr, rel_te, risk_tr, risk_te, days_tr, days_te = (
        train_test_split(x, y_rel, y_risk, y_days, test_size=0.25, random_state=42)
    )

    results: dict[str, dict[str, float]] = {}

    with mlflow.start_run(run_name=f"baseline-suite-{version}"):
        mlflow.log_param("dataset_type", "synthetic_dev_benchmark")
        mlflow.log_param("model_version", version)

        rel_model = SupplierReliabilityModel()
        rel_model.fit(x_tr, rel_tr)
        rel_metrics = compute_classification_metrics(
            rel_te, rel_model.predict_on_time_probability(x_te)
        )
        results["supplier_reliability"] = rel_metrics

        risk_model = OrderRiskModel()
        risk_model.fit(x_tr, risk_tr)
        risk_metrics = compute_classification_metrics(
            risk_te, risk_model.predict_risk_probability(x_te)
        )
        results["order_risk"] = risk_metrics

        deliv_model = DeliveryPredictionModel()
        deliv_model.fit(x_tr, days_tr)
        deliv_metrics = compute_regression_metrics(
            days_te, deliv_model.predict_days(x_te)
        )
        results["delivery_prediction"] = deliv_metrics

        for model_name, metrics in results.items():
            for metric_name, val in metrics.items():
                mlflow.log_metric(f"{model_name}_{metric_name}", val)

        for name, obj in [
            ("supplier_reliability", rel_model),
            ("order_risk", risk_model),
            ("delivery_prediction", deliv_model),
        ]:
            out_path = artifact_dir / f"{name}_{version}.pkl"
            with out_path.open("wb") as f:
                pickle.dump(obj, f)
            mlflow.log_artifact(str(out_path))

    return results
