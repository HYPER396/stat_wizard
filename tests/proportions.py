# tests/proportions.py
# Implements the binomial test and the z-test for one proportion.

from scipy import stats
from statsmodels.stats.proportion import proportions_ztest


def binomial_test(k, n, p0, alpha=0.05):
    """
    Binomial test: tests whether the true proportion matches an expected value.

    k     -- number of successes observed in the sample
    n     -- total number of trials (sample size)
    p0    -- the hypothesised proportion (e.g. 0.5 for a fair coin)
    alpha -- significance level (default 0.05)
    """
    # scipy.stats.binomtest returns a result object; .pvalue gives the p-value
    result = stats.binomtest(k, n, p0, alternative="two-sided")
    p_value = result.pvalue

    # The observed proportion for display purposes
    observed_p = round(k / n, 4)

    return {
        "test_name": "Binomial Test",
        "statistic_label": "Observed proportion",
        "statistic": observed_p,
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": f"The true proportion equals {p0}  (p = {p0})",
        "h1": f"The true proportion does NOT equal {p0}  (p ≠ {p0})",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            f"that the true proportion is different from {p0}."
        ),
    }


def z_test_proportion(k, n, p0, alpha=0.05):
    """
    Z-test for one proportion: large-sample approximation version of the binomial test.
    Best used when n is large (n*p0 >= 5 and n*(1-p0) >= 5).

    k     -- number of successes observed
    n     -- total sample size
    p0    -- the hypothesised proportion
    alpha -- significance level (default 0.05)
    """
    # proportions_ztest from statsmodels takes (count, nobs, value)
    z_stat, p_value = proportions_ztest(k, n, value=p0, alternative="two-sided")

    observed_p = round(k / n, 4)

    return {
        "test_name": "Z-Test for One Proportion",
        "statistic_label": "z",
        "statistic": round(z_stat, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": f"The population proportion equals {p0}  (p = {p0})",
        "h1": f"The population proportion does NOT equal {p0}  (p ≠ {p0})",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            f"that the true proportion is different from {p0}. "
            f"(Observed: {observed_p})"
        ),
    }
