import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.ab_testing import required_sample_size, srm_check, two_proportion_ztest  # noqa: E402


def test_sample_size_matches_textbook():
    # 10% -> 12% at alpha=0.05, power=0.8 needs roughly 3,800 users per arm
    assert 3700 <= required_sample_size(0.10, 0.02) <= 3900


def test_ztest_detects_real_difference():
    r = two_proportion_ztest(100, 1000, 150, 1000)
    assert r["significant"] and r["abs_lift"] > 0 and r["ci_low"] > 0


def test_ztest_no_difference():
    r = two_proportion_ztest(100, 1000, 101, 1000)
    assert not r["significant"] and r["ci_low"] < 0 < r["ci_high"]


def test_srm_flags_bad_split_only():
    assert not srm_check(1000, 1010)["srm_detected"]
    assert srm_check(1000, 1300)["srm_detected"]
