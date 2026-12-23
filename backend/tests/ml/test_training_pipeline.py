"""Tests for the ML training, evaluation, and MLflow tracking pipeline."""

from pathlib import Path

from app.ml.training.benchmark_pipeline import run_benchmark_training


def test_benchmark_training_logs_mlflow_and_saves_artifacts(
    tmp_path: Path,
) -> None:
    """Pipeline computes ROC-AUC/F1/MAE/RMSE, logs to MLflow, and saves models."""
    artifact_dir = tmp_path / "models"
    tracking_uri = f"sqlite:///{(tmp_path / 'mlflow.db').as_posix()}"
    version = "v0.1.0-test"

    results = run_benchmark_training(
        artifact_dir=artifact_dir,
        tracking_uri=tracking_uri,
        version=version,
    )

    assert "roc_auc" in results["supplier_reliability"]
    assert "f1" in results["supplier_reliability"]
    assert "roc_auc" in results["order_risk"]
    assert "mae" in results["delivery_prediction"]
    assert "rmse" in results["delivery_prediction"]

    for name in ("supplier_reliability", "order_risk", "delivery_prediction"):
        assert (artifact_dir / f"{name}_{version}.pkl").exists()
