# output.py
# Formats and displays the results of a statistical test using the rich library.
# Also handles optional plots (histogram, Q-Q plot) using matplotlib.

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
import numpy as np

console = Console()


def print_results(result, data1=None, data2=None):
    """
    Takes a result dictionary (returned by any test function) and prints it
    in a nicely formatted panel with colour-coded significance.

    result -- the dict with keys: test_name, statistic_label, statistic,
              pvalue, alpha, h0, h1, conclusion
    data1  -- (optional) first dataset, used for plotting
    data2  -- (optional) second dataset, used for plotting
    """
    alpha   = result.get("alpha", 0.05)
    p_value = result["pvalue"]
    reject  = p_value < alpha   # True if we reject H₀

    # ── Hypotheses table ──────────────────────────────────────
    hyp_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    hyp_table.add_column("Label", style="bold")
    hyp_table.add_column("Statement")
    hyp_table.add_row("H₀:", result["h0"])
    hyp_table.add_row("H₁:", result["h1"])

    # ── Results table ─────────────────────────────────────────
    res_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    res_table.add_column("Label", style="bold")
    res_table.add_column("Value")

    stat_label = result.get("statistic_label", "Statistic")
    res_table.add_row(f"{stat_label}:", str(result["statistic"]))
    res_table.add_row("p-value:", f"{p_value}")

    # Show degrees of freedom if the chi-square test provided them
    if "dof" in result:
        res_table.add_row("Degrees of freedom:", str(result["dof"]))

    # ── Decision banner ───────────────────────────────────────
    if reject:
        decision = f"[bold red]At α = {alpha}: REJECT H₀[/bold red]"
    else:
        decision = f"[bold green]At α = {alpha}: FAIL TO REJECT H₀[/bold green]"

    # ── Conclusion ────────────────────────────────────────────
    conclusion_text = result["conclusion"]

    # ── Print everything inside a rich Panel ──────────────────
    console.print()
    console.print(Panel(
        f"[bold cyan]{result['test_name']}[/bold cyan]\n\n"
        f"[underline]Hypotheses[/underline]\n{_render(hyp_table)}\n"
        f"[underline]Test Results[/underline]\n{_render(res_table)}\n"
        f"{decision}\n\n"
        f"[underline]Conclusion[/underline]\n{conclusion_text}",
        title="[bold]Statistical Test Result[/bold]",
        border_style="blue",
        expand=False,
    ))

    # Show the expected frequency table for chi-square results
    if "expected" in result:
        _print_expected_table(result["expected"])

    # ── Optional plot ─────────────────────────────────────────
    _offer_plot(data1, data2, result["test_name"])


def _render(table):
    """
    Helper: renders a rich Table object to a plain string so it can be
    embedded inside a Panel. Rich Panels don't directly accept Table objects
    as part of a formatted string, so we capture the output.
    """
    from io import StringIO
    from rich.console import Console as _Console
    buf = StringIO()
    tmp = _Console(file=buf, highlight=False)
    tmp.print(table)
    return buf.getvalue().rstrip()


def _print_expected_table(expected):
    """
    Prints the expected frequency table from a chi-square test.
    """
    console.print("\n[bold]Expected Frequencies (under H₀):[/bold]")
    table = Table(box=box.SIMPLE)
    n_cols = expected.shape[1]

    # Add a column for each category of the second variable
    for j in range(n_cols):
        table.add_column(f"Col {j+1}", justify="right")

    # Add each row of expected counts
    for row in expected:
        table.add_row(*[f"{v:.2f}" for v in row])

    console.print(table)


def _offer_plot(data1, data2, test_name):
    """
    Asks the user if they want to see a plot. If yes, shows options.
    Only available when numerical data was passed in.
    """
    # Only offer plots when we have at least one dataset
    if data1 is None:
        return

    console.print("\nWould you like to see a plot?")
    console.print("  [1] Histogram")
    console.print("  [2] Q-Q Plot (tests normality)")
    console.print("  [3] No thanks")

    choice = input("Your choice (1/2/3): ").strip()

    if choice == "1":
        _plot_histogram(data1, data2, test_name)
    elif choice == "2":
        _plot_qq(data1, test_name)
    # If 3 or anything else, just continue


def _plot_histogram(data1, data2, title):
    """
    Plots histogram(s) of the data using matplotlib.
    If two datasets are provided, they're shown side by side.
    """
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(data1, bins="auto", alpha=0.7, label="Group 1 / Sample", color="steelblue", edgecolor="white")

    if data2 is not None:
        ax.hist(data2, bins="auto", alpha=0.7, label="Group 2", color="coral", edgecolor="white")
        ax.legend()

    ax.set_title(f"Histogram — {title}")
    ax.set_xlabel("Value")
    ax.set_ylabel("Frequency")
    plt.tight_layout()
    plt.show()


def _plot_qq(data, title):
    """
    Plots a Q-Q (quantile-quantile) plot to visually check if data is normally distributed.
    Points close to the diagonal line suggest normality.
    """
    import matplotlib.pyplot as plt
    from scipy import stats

    fig, ax = plt.subplots(figsize=(6, 6))

    # probplot computes the theoretical quantiles and the sample quantiles
    (theoretical_q, sample_q), (slope, intercept, r) = stats.probplot(data, dist="norm")

    ax.scatter(theoretical_q, sample_q, color="steelblue", edgecolors="navy", s=40, zorder=3)
    # Draw the reference line (perfectly normal data would fall on this)
    ax.plot(theoretical_q, slope * np.array(theoretical_q) + intercept,
            color="red", linewidth=1.5, label="Reference line")

    ax.set_title(f"Q-Q Plot — {title}")
    ax.set_xlabel("Theoretical Quantiles")
    ax.set_ylabel("Sample Quantiles")
    ax.legend()
    plt.tight_layout()
    plt.show()
