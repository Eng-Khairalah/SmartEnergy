"""Run synthetic checks anywhere and integration checks after executing the notebook."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.impute import SimpleImputer
from sklearn.metrics import confusion_matrix, f1_score, mean_absolute_error

from src.serving import predict_hour

APP = Path("data/processed/app")


@pytest.fixture
def example():
    df = pd.DataFrame({"electricity_kwh": [20., 30., 31.], "temperature": [10., 11., 12.]})
    return df, dict(features=list(df), imputer=SimpleImputer().fit(df),
                    thresholds=[20., 30.], reg=None, reg_name="Son ölçüm",
                    cls=None, cls_name="Son ölçüm")


def test_thresholds_and_column_order(example):
    df, bundle = example
    power, classes = predict_hour(bundle, df.iloc[:, ::-1].assign(target_kwh_1h=999.))
    np.testing.assert_array_equal(power, df.electricity_kwh)
    np.testing.assert_array_equal(classes, [0, 1, 2])


def test_invalid_input(example):
    df, bundle = example
    with pytest.raises(ValueError):
        predict_hour(bundle, df.assign(electricity_kwh=np.nan))
    bundle["features"].append("target_kwh_1h")
    with pytest.raises(ValueError):
        predict_hour(bundle, df)


@pytest.fixture(scope="module")
def artifacts():
    if not (APP / "models.joblib").exists():
        pytest.skip("Run SmartEnergy.ipynb first to exercise the local artifacts")
    return joblib.load(APP / "models.joblib"), pd.read_parquet(APP / "hours.parquet")


def test_artifacts(artifacts):
    bundle, hours = artifacts
    assert hours.building_id.nunique() == 12 and len(hours) == 53014
    assert not hours.duplicated(["building_id", "timestamp"]).any()
    assert "target_kwh_1h" not in bundle["features"]
    x = hours[bundle["features"]]
    prediction, category = predict_hour(bundle, x)
    np.testing.assert_allclose(prediction, hours.prediction)
    np.testing.assert_array_equal(category, hours.predicted_class)
    np.testing.assert_array_equal(np.digitize(hours.target_kwh_1h, bundle["thresholds"], right=True),
                                  hours.actual_class)
    np.testing.assert_array_equal(confusion_matrix(hours.actual_class, category), bundle["matrix"])
    assert bundle["reg_name"] == bundle["validation_mae"].idxmin()
    assert bundle["cls_name"] == bundle["validation"]["Makro F1"].idxmax()
    assert mean_absolute_error(hours.target_kwh_1h, prediction) == pytest.approx(
        bundle["regression"].loc[bundle["reg_name"], "MAE (kWh)"])
    assert f1_score(hours.actual_class, category, average="macro") == pytest.approx(
        bundle["classification"].loc[bundle["cls_name"], "Makro F1"])


def test_profiles(artifacts):
    bundle, _ = artifacts
    profiles = pd.read_parquet(APP / "profiles.parquet")
    assert profiles.index.is_unique and len(profiles) == 1543
    assert np.isfinite(profiles[["PC1", "PC2"]]).all().all()
    assert profiles["Küme"].nunique() == bundle["scores"]["Silüet"].idxmax()
    assert profiles.groupby("Küme").size().equals(bundle["clusters"]["bina"])
