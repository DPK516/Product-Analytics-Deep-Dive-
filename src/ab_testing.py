"""A/B testing helpers: sample size, two-proportion z-test, confidence interval, SRM check."""
from math import sqrt

from scipy import stats


def required_sample_size(p_baseline: float, mde_abs: float, alpha: float = 0.05, power: float = 0.80) -> int:
    """Users needed PER ARM to detect an absolute lift `mde_abs` (two-sided test)."""
    p1, p2 = p_baseline, p_baseline + mde_abs
    p_bar = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    num = (z_a * sqrt(2 * p_bar * (1 - p_bar)) + z_b * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return int(num / mde_abs ** 2) + 1


def two_proportion_ztest(x_control: int, n_control: int, x_treat: int, n_treat: int, alpha: float = 0.05) -> dict:
    """Pooled two-proportion z-test with an unpooled confidence interval for the difference."""
    p_c, p_t = x_control / n_control, x_treat / n_treat
    p_pool = (x_control + x_treat) / (n_control + n_treat)
    se_pool = sqrt(p_pool * (1 - p_pool) * (1 / n_control + 1 / n_treat))
    z = (p_t - p_c) / se_pool
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    se_diff = sqrt(p_c * (1 - p_c) / n_control + p_t * (1 - p_t) / n_treat)
    z_crit = stats.norm.ppf(1 - alpha / 2)
    diff = p_t - p_c
    return {
        "p_control": p_c, "p_treatment": p_t,
        "abs_lift": diff, "rel_lift": diff / p_c if p_c else float("nan"),
        "z": z, "p_value": p_value,
        "ci_low": diff - z_crit * se_diff, "ci_high": diff + z_crit * se_diff,
        "significant": bool(p_value < alpha),
    }


def srm_check(n_control: int, n_treat: int, expected_ratio: float = 0.5) -> dict:
    """Sample-ratio-mismatch chi-square test: did randomisation split users as designed?"""
    total = n_control + n_treat
    expected = [total * (1 - expected_ratio), total * expected_ratio]
    chi2, p = stats.chisquare([n_control, n_treat], f_exp=expected)
    return {"chi2": float(chi2), "p_value": float(p), "srm_detected": bool(p < 0.001)}
