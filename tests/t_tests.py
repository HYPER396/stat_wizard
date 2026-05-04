# tests/t_tests.py
# Implements one-sample, two-sample (Welch's), and paired t-tests using scipy.stats.

from scipy import stats


def one_sample_ttest(data, popmean, alpha=0.05):
    """
    One-sample t-test: tests if the sample mean is different from a known value.

    data     -- list or array of numeric values (the sample)
    popmean  -- the hypothesised population mean to compare against
    alpha    -- significance level (default 0.05)
    """
    # Run the test; scipy returns the t-statistic and p-value
    t_stat, p_value = stats.ttest_1samp(data, popmean)

    # Build the result dictionary that output.py will use
    return {
        "test_name": "One-Sample t-Test",
        "statistic_label": "t",
        "statistic": round(t_stat, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": f"The population mean equals {popmean}  (μ = {popmean})",
        "h1": f"The population mean does NOT equal {popmean}  (μ ≠ {popmean})",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            f"that the true mean is different from {popmean}."
        ),
    }


def two_sample_ttest(data1, data2, alpha=0.05):
    """
    Welch's two-sample t-test: compares means of two independent groups.
    equal_var=False means we use Welch's version (doesn't assume equal variances).

    data1 -- list/array for group 1
    data2 -- list/array for group 2
    alpha -- significance level (default 0.05)
    """
    t_stat, p_value = stats.ttest_ind(data1, data2, equal_var=False)

    return {
        "test_name": "Welch's Two-Sample t-Test",
        "statistic_label": "t",
        "statistic": round(t_stat, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": "The two group means are equal  (μ₁ = μ₂)",
        "h1": "The two group means are NOT equal  (μ₁ ≠ μ₂)",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            "that the two group means are significantly different."
        ),
    }


def paired_ttest(data1, data2, alpha=0.05):
    """
    Paired t-test: used when the same subjects are measured twice (e.g. before/after).
    The two lists must be the same length and matched by index.

    data1 -- measurements at time 1 (or condition A)
    data2 -- measurements at time 2 (or condition B)
    alpha -- significance level (default 0.05)
    """
    t_stat, p_value = stats.ttest_rel(data1, data2)

    return {
        "test_name": "Paired t-Test",
        "statistic_label": "t",
        "statistic": round(t_stat, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": "There is no mean difference between the paired measurements  (μ_d = 0)",
        "h1": "There IS a mean difference between the paired measurements  (μ_d ≠ 0)",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            "that the paired measurements are significantly different."
        ),
    }
