# tests/nonparametric.py
# Implements the Wilcoxon Rank Sum test and the Sign test.
# These are "non-parametric" tests — they don't assume a normal distribution.

from scipy import stats


def wilcoxon_rank_sum(data1, data2, alpha=0.05):
    """
    Wilcoxon Rank Sum Test (also called Mann-Whitney U test).
    Used to compare two independent groups when data might not be normal.

    data1 -- list/array for group 1
    data2 -- list/array for group 2
    alpha -- significance level (default 0.05)
    """
    # mannwhitneyu is scipy's implementation of the Wilcoxon rank sum test.
    # alternative="two-sided" means we're testing for ANY difference (not directional).
    u_stat, p_value = stats.mannwhitneyu(data1, data2, alternative="two-sided")

    return {
        "test_name": "Wilcoxon Rank Sum Test (Mann-Whitney U)",
        "statistic_label": "U",
        "statistic": round(u_stat, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": "The two groups have the same distribution (no difference in medians)",
        "h1": "The two groups have DIFFERENT distributions (medians differ)",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            "that the two groups are significantly different."
        ),
    }


def sign_test(data, median0, alpha=0.05):
    """
    Sign test: a simple non-parametric test for whether a sample median equals a specific value.
    It works by counting how many values are above vs. below the hypothesised median.

    This is implemented manually using scipy's binomtest:
    - Each observation is a "success" if it's above median0, "failure" if below.
    - Values exactly equal to median0 are discarded (they give no information).
    - Under H0, the probability of a success should be 0.5 (equal chance above/below).

    data    -- list/array of numeric values
    median0 -- the hypothesised median value
    alpha   -- significance level (default 0.05)
    """
    # Count observations above and below the hypothesised median
    above = sum(1 for x in data if x > median0)
    below = sum(1 for x in data if x < median0)
    ties  = sum(1 for x in data if x == median0)   # these are dropped

    # Effective sample size (after removing ties)
    n_effective = above + below

    if n_effective == 0:
        # Edge case: all values equal the hypothesised median
        return {
            "test_name": "Sign Test",
            "statistic_label": "S (positives)",
            "statistic": 0,
            "pvalue": 1.0,
            "alpha": alpha,
            "h0": f"The population median equals {median0}",
            "h1": f"The population median does NOT equal {median0}",
            "conclusion": "All values equal the hypothesised median. No evidence against H₀.",
        }

    # Use the binomial test: under H0, P(above) = 0.5
    result = stats.binomtest(above, n_effective, p=0.5, alternative="two-sided")
    p_value = result.pvalue

    extra_note = ""
    if ties > 0:
        extra_note = f" ({ties} tie(s) with {median0} were excluded from the analysis.)"

    return {
        "test_name": "Sign Test",
        "statistic_label": "S (positives)",
        "statistic": above,
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "h0": f"The population median equals {median0}  (M = {median0})",
        "h1": f"The population median does NOT equal {median0}  (M ≠ {median0})",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            f"that the true median is different from {median0}.{extra_note}"
        ),
    }
