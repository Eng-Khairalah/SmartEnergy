"""Inference for trusted local SmartEnergy notebook outputs."""
import numpy as np


def predict_hour(bundle, rows):
    """Use the trained column order. Never read outcomes or fit on a request."""
    features = bundle["features"]
    if "target_kwh_1h" in features or "split" in features:
        raise ValueError("Hedef ve veri bölümü girdi olamaz.")
    if not np.isfinite(rows["electricity_kwh"]).all():
        raise ValueError("Son tüketim ölçümü gerekli.")
    x = bundle["imputer"].transform(rows[features])
    if bundle["reg"] is None:
        if bundle["reg_name"] != "Son ölçüm":
            raise ValueError("Regresyon modeli eksik.")
        power = x[:, 0]
    else:
        model, columns = bundle["reg"]
        power = model.predict(x[:, columns])
    if bundle["cls"] is None:
        if bundle["cls_name"] != "Son ölçüm":
            raise ValueError("Sınıflandırma modeli eksik.")
        levels = np.digitize(x[:, 0], bundle["thresholds"], right=True)
    else:
        levels = bundle["cls"].predict(x)
    return power, levels
