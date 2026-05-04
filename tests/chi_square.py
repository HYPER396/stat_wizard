# tests/chi_square.py
# Implements the Chi-square test of association (independence).

from scipy import stats
import numpy as np


def chi_square_test(contingency_table, alpha=0.05):
    """
    Chi-square test of association: checks if two categorical variables are related.

    contingency_table -- a 2D list or numpy array of observed counts.
                         Rows = categories of variable 1,
                         Columns = categories of variable 2.
    alpha             -- significance level (default 0.05)

    Example table (2x2):
        [[40, 10],
         [20, 30]]
    """
    # chi2_contingency returns: chi2 statistic, p-value, degrees of freedom,
    # and the expected frequency table
    chi2, p_value, dof, expected = stats.chi2_contingency(contingency_table)

    return {
        "test_name": "Chi-Square Test of Association",
        "statistic_label": "χ²",
        "statistic": round(chi2, 4),
        "pvalue": round(p_value, 4),
        "alpha": alpha,
        "dof": dof,                     # degrees of freedom (extra info for the output)
        "expected": expected,           # expected frequencies table (shown to user)
        "h0": "The two categorical variables are INDEPENDENT (no association)",
        "h1": "The two categorical variables are NOT independent (there IS an association)",
        "conclusion": (
            f"There is {'enough' if p_value < alpha else 'not enough'} evidence to conclude "
            "that the two variables are associated."
        ),
    }


def build_contingency_table():
    """
    Interactively asks the user to enter a contingency table row by row.
    Returns a 2D list of integers.
    """
    from rich.console import Console
    console = Console()

    console.print("\n[bold]Enter the contingency table row by row.[/bold]")
    console.print("Each row represents one category of your first variable.")
    console.print("Each value in the row is a count for a category of your second variable.")
    console.print("Example for a 2×2 table:  40,10  then  20,30\n")

    rows = []
    row_num = 1

    while True:
        raw = input(f"  Row {row_num} (comma-separated counts, or press Enter to finish): ").strip()

        # Empty line means the user is done entering rows
        if raw == "":
            if len(rows) < 2:
                console.print("[red]A contingency table needs at least 2 rows. Please enter more.[/red]")
                continue
            break

        # Parse the comma-separated integers
        try:
            values = [int(x.strip()) for x in raw.split(",")]
            # Make sure all rows have the same number of columns
            if rows and len(values) != len(rows[0]):
                console.print(f"[red]Each row must have {len(rows[0])} value(s). Try again.[/red]")
                continue
            if len(values) < 2:
                console.print("[red]Each row needs at least 2 values. Try again.[/red]")
                continue
            rows.append(values)
            row_num += 1
        except ValueError:
            console.print("[red]Please enter whole numbers separated by commas.[/red]")

    return rows
