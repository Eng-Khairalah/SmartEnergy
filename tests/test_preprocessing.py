"""Synthetic contracts only. Local CSVs are not required."""
import numpy as np
import pandas as pd
import pytest

from src.preprocessing.clean import clean_meta, clean_power, clean_weather, compare
from src.preprocessing.features import (HOUR, INPUTS, OUTPUT, TARGET, TEST_FROM, VALID_FROM,
                                        building_features, fit_preprocessor, forecast_pairs)
from src.preprocessing.integration import COLUMNS, daylight_flags, integrate
from src.preprocessing.io import WEATHER, check_inputs, read_table


def sample(start="2016-01-02 00:00:00", periods=5, zone="UTC"):
    hours = pd.date_range(start, periods=periods, freq="h", name="timestamp")
    power = pd.DataFrame({"A": np.arange(periods, dtype=float),
                          "B": np.arange(periods, dtype=float) + 10}, index=hours)
    meta = pd.DataFrame({"building_id": ["A", "B"], "site_id": ["X", "Y"],
                         "timezone": zone, "primaryspaceusage": ["Office", np.nan],
                         "electricity": "Yes", "sqm": [20., 30.]})
    weather = pd.DataFrame({"timestamp": hours, "site_id": "X",
                            **{c: np.arange(periods, dtype=float) for c in WEATHER}})
    return power, meta, weather


def panel(*args, **kwargs):
    power, meta, weather = sample(*args, **kwargs)
    return integrate(power, meta, weather, daylight_flags(power.index, meta.timezone.unique()))


def test_inputs(tmp_path):
    with pytest.raises(FileNotFoundError, match="electricity_cleaned.csv"):
        check_inputs(tmp_path)
    file = tmp_path / "electricity.csv"
    file.write_text("timestamp,A\n2016-01-01 00:00:00,\n")
    assert read_table("electricity", tmp_path).A.isna().all()
    with pytest.raises(ValueError):
        read_table("gas", tmp_path)


@pytest.mark.parametrize("header", ["time,A", "timestamp,A,A", "timestamp,", "timestamp"])
def test_bad_header(tmp_path, header):
    (tmp_path / "electricity.csv").write_text(header + "\n")
    with pytest.raises(ValueError):
        read_table("electricity", tmp_path)


def test_conversion_and_missing():
    power, meta, weather = sample()
    raw = power.reset_index()
    raw["A"] = ["0", "-5", "bad", "inf", "1000000"]
    clean = clean_power(raw)
    assert isinstance(clean.index, pd.DatetimeIndex)
    np.testing.assert_allclose(clean.A, [0, -5, np.nan, np.nan, 1000000])
    meta.loc[0, "sqm"] = -2
    weather.loc[0, ["airTemperature", "precipDepth1HR"]] = -1
    assert pd.isna(clean_meta(meta).sqm.iloc[0])
    result = clean_weather(weather)
    assert result.airTemperature.iloc[0] == -1
    assert pd.isna(result.precipDepth1HR.iloc[0])


def test_duplicate_resolution():
    power, _, weather = sample()
    raw = power.reset_index()
    pd.testing.assert_frame_equal(clean_power(pd.concat([raw, raw])), power, check_freq=False)
    with pytest.raises(ValueError):
        clean_weather(pd.concat([weather, weather.assign(windSpeed=8)]))
    with pytest.raises(ValueError):
        compare(power, power.iloc[1:])


@pytest.mark.parametrize("bad", ["?", "2016-01-01 00:05:00", None])
def test_timestamp_errors(bad):
    with pytest.raises(ValueError):
        clean_power(pd.DataFrame({"timestamp": [bad], "A": [1]}))


def test_join_and_coverage():
    frame = panel()
    assert list(frame) == COLUMNS and len(frame) == 10
    assert frame.electricity_kwh.tolist() == [0, 1, 2, 3, 4, 10, 11, 12, 13, 14]
    assert frame.weather_matched.sum() == 5
    assert frame.loc[frame.building_id == "B", "airTemperature"].isna().all()
    power, meta, weather = sample()
    flags = daylight_flags(power.index, ["UTC"])
    with pytest.raises(pd.errors.MergeError):
        integrate(power, meta, pd.concat([weather, weather]), flags)
    with pytest.raises(pd.errors.MergeError):
        integrate(power, pd.concat([meta, meta]), weather, flags)
    with pytest.raises(ValueError):
        integrate(power, meta.iloc[:1], weather, flags)


def test_alignment_gaps_and_reproducibility():
    frame = panel().drop(index=2)
    frame.loc[7, "electricity_kwh"] = np.nan
    pairs = forecast_pairs(frame)
    assert list(pairs) == OUTPUT
    assert pairs[TARGET].tolist() == [1, 4, 11, 14]
    assert pairs.hour.tolist() == [0, 3, 0, 3]
    assert pairs.weekend.eq(1).all() and pairs.day_of_week.eq(5).all() and pairs.month.eq(1).all()
    pd.testing.assert_frame_equal(pairs, forecast_pairs(frame.sample(frac=1, random_state=7)))
    changed = frame.copy()
    changed.loc[1, "airTemperature"] = 500
    pd.testing.assert_series_equal(pairs[INPUTS].iloc[0], forecast_pairs(changed)[INPUTS].iloc[0])
    assert TARGET not in INPUTS and "split" not in INPUTS


@pytest.mark.parametrize("boundary,first,second", [(VALID_FROM, "train", "validation"),
                                                   (TEST_FROM, "validation", "test")])
def test_chronology(boundary, first, second):
    pairs = forecast_pairs(panel(boundary.tz_localize(None) - 2 * HOUR))
    assert set(pairs.split) == {first, second}
    assert (pairs.loc[pairs.split == first, "time_utc"] + HOUR < boundary).all()
    assert (pairs.loc[pairs.split == second, "time_utc"] >= boundary).all()
    assert len(pairs) == 6


@pytest.mark.parametrize("start", ["2016-03-13", "2016-11-06"])
def test_dst_exclusions(start):
    frame = panel(start, zone="US/Eastern")
    assert frame.dst_uncertain.sum() == 2
    pairs = forecast_pairs(frame)
    assert len(pairs) == 4 and not pairs.dst_uncertain.any()


def test_training_only_statistics_and_unknown_category():
    frame = panel("2016-12-31 20:00:00", periods=8)
    pairs = forecast_pairs(frame)
    with pytest.raises(ValueError):
        fit_preprocessor(pairs)
    train = pairs[pairs.split == "train"]
    future = pairs[pairs.split != "train"].copy()
    future["site_id"] = "unseen"
    future["sqm"] = 10000
    transform = fit_preprocessor(train)
    stats = transform.named_transformers_["numeric"][0].statistics_
    assert stats[1] == 25
    assert "unseen" not in transform.named_transformers_["category"][1].categories_[0]
    assert transform.transform(future[INPUTS]).shape[0] == len(future)
    frame.loc[frame.timestamp.dt.year == 2017, "electricity_kwh"] = 10000
    profiles = building_features(frame)
    assert profiles.loc["A", "mean_kwh"] == 1.5
    assert profiles.loc["B", "observations"] == 4


def test_common_cutoff_respects_local_time():
    # In New York the January UTC cutoff is at 19:00 on December 31.
    pairs = forecast_pairs(panel("2016-12-31 17:00:00", zone="US/Eastern"))
    assert set(pairs.loc[pairs.split == "train", "hour"]) == {17}
    assert set(pairs.loc[pairs.split == "validation", "hour"]) == {19, 20}
    disguised = pairs.assign(split="train")
    with pytest.raises(ValueError):
        fit_preprocessor(disguised)


def test_no_weather_and_no_building_are_distinct():
    power, meta, weather = sample()
    flags = daylight_flags(power.index, ["UTC"])
    result = integrate(power, meta, weather.iloc[:0], flags)
    assert len(result) == power.size and not result.weather_matched.any()
    with pytest.raises(ValueError):
        integrate(power, meta.assign(site_id=np.nan), weather, flags)
