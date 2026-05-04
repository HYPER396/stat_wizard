# main.py
# Entry point for the Statistical Test Wizard.
# Run with:  python main.py
# Demo mode: python main.py --demo

import sys
from rich.console import Console
from rich.panel import Panel

# Import our own modules
from decision_tree import run_decision_tree
from data_input import (
    get_numbers_from_user,
    get_float,
    get_integer,
    load_csv,
    pick_column,
)
from output import print_results
from tests.t_tests import one_sample_ttest, two_sample_ttest, paired_ttest
from tests.proportions import binomial_test, z_test_proportion
from tests.chi_square import chi_square_test, build_contingency_table
from tests.nonparametric import wilcoxon_rank_sum, sign_test

console = Console()


# ─────────────────────────────────────────────
# WELCOME BANNER
# ─────────────────────────────────────────────

def print_banner():
    """Prints the app title using a rich Panel."""
    console.print(Panel(
        "[bold white]Statistical Test Wizard[/bold white]\n"
        "[dim]Guided test selection · scipy-powered · plain-English results[/dim]",
        border_style="bright_blue",
        expand=False,
    ))
    console.print()


# ─────────────────────────────────────────────
# DATA INPUT SELECTION
# ─────────────────────────────────────────────

def choose_input_method():
    """
    Asks the user how they want to provide data.
    Returns either 'manual' or 'csv'.
    """
    console.print("[bold]How would you like to provide your data?[/bold]")
    console.print("  [cyan]1[/cyan]  Type numbers manually")
    console.print("  [cyan]2[/cyan]  Load from a CSV file")
    console.print("  [dim]q  Quit[/dim]")

    while True:
        raw = input("Your choice (1, 2, or q): ").strip()
        if raw.lower() in ("q", "quit", "exit"):
            console.print("\n[bold]Goodbye! Good luck with your stats.[/bold]")
            sys.exit(0)
        elif raw == "1":
            return "manual"
        elif raw == "2":
            return "csv"
        else:
            console.print("[red]Please enter 1, 2, or q.[/red]")


def get_single_dataset(method, label="your data"):
    """
    Collects one dataset from the user using their chosen input method.
    Returns a list of floats.
    """
    if method == "manual":
        console.print(f"\n[bold]Enter {label}:[/bold]")
        return get_numbers_from_user(f"  Numbers (comma-separated): ")
    else:
        df = None
        while df is None:
            df = load_csv()
        console.print(f"\n[bold]Choose the column for {label}:[/bold]")
        return pick_column(df)


def get_two_datasets(method):
    """
    Collects two datasets from the user (for two-group tests).
    When using CSV mode, lets the user load the same file twice or use different files.
    """
    if method == "manual":
        console.print("\n[bold]Group 1 data:[/bold]")
        data1 = get_numbers_from_user("  Numbers (comma-separated): ")
        console.print("\n[bold]Group 2 data:[/bold]")
        data2 = get_numbers_from_user("  Numbers (comma-separated): ")
        return data1, data2
    else:
        # Load the file once and let the user pick two columns
        console.print("\n[bold]Load your CSV file (can contain both groups as separate columns):[/bold]")
        df = None
        while df is None:
            df = load_csv()
        console.print("\n[bold]Choose the column for Group 1:[/bold]")
        data1 = pick_column(df)
        console.print("\n[bold]Choose the column for Group 2:[/bold]")
        data2 = pick_column(df)
        return data1, data2


# ─────────────────────────────────────────────
# TEST RUNNER
# ─────────────────────────────────────────────

def run_test(test_name, input_method):
    """
    Given the name of the chosen test, collects the necessary data and parameters,
    runs the test, and prints the results.

    test_name    -- string returned by run_decision_tree()
    input_method -- 'manual' or 'csv'
    """

    # ── One-sample t-test ─────────────────────────────────────
    if test_name == "one_sample_ttest":
        data = get_single_dataset(input_method, "your sample")
        mu0 = get_float("\nEnter the hypothesised population mean (e.g. 170): ")
        alpha = _get_alpha()
        result = one_sample_ttest(data, mu0, alpha)
        print_results(result, data1=data)

    # ── Two-sample t-test (Welch's) ───────────────────────────
    elif test_name == "two_sample_ttest":
        data1, data2 = get_two_datasets(input_method)
        alpha = _get_alpha()
        result = two_sample_ttest(data1, data2, alpha)
        print_results(result, data1=data1, data2=data2)

    # ── Paired t-test ─────────────────────────────────────────
    elif test_name == "paired_ttest":
        console.print("\n[bold]Enter the first set of measurements (e.g. 'before' values):[/bold]")
        data1 = get_single_dataset(input_method, "Group 1 / Before")
        console.print("\n[bold]Enter the second set of measurements (e.g. 'after' values):[/bold]")
        data2 = get_single_dataset(input_method, "Group 2 / After")

        # Paired tests require both lists to be the same length
        if len(data1) != len(data2):
            console.print(
                f"[red]Error: paired data must have the same number of values. "
                f"Group 1 has {len(data1)}, Group 2 has {len(data2)}.[/red]"
            )
            return

        alpha = _get_alpha()
        result = paired_ttest(data1, data2, alpha)
        print_results(result, data1=data1, data2=data2)

    # ── Binomial test ─────────────────────────────────────────
    elif test_name == "binomial_test":
        console.print()
        n = get_integer("Total number of trials (sample size): ", min_val=1)
        k = get_integer(f"Number of successes observed (0 to {n}): ", min_val=0, max_val=n)
        p0 = get_float("Hypothesised proportion (e.g. 0.5): ", min_val=0.0, max_val=1.0)
        alpha = _get_alpha()
        result = binomial_test(k, n, p0, alpha)
        print_results(result)   # no numeric data array to plot here

    # ── Z-test for proportion ─────────────────────────────────
    elif test_name == "z_test_proportion":
        console.print()
        n = get_integer("Total number of observations (sample size): ", min_val=1)
        k = get_integer(f"Number of successes (0 to {n}): ", min_val=0, max_val=n)
        p0 = get_float("Hypothesised proportion (e.g. 0.5): ", min_val=0.0, max_val=1.0)
        alpha = _get_alpha()
        result = z_test_proportion(k, n, p0, alpha)
        print_results(result)

    # ── Chi-square test ───────────────────────────────────────
    elif test_name == "chi_square_test":
        console.print()
        table = build_contingency_table()
        alpha = _get_alpha()
        result = chi_square_test(table, alpha)
        print_results(result)

    # ── Wilcoxon Rank Sum ─────────────────────────────────────
    elif test_name == "wilcoxon_rank_sum":
        data1, data2 = get_two_datasets(input_method)
        alpha = _get_alpha()
        result = wilcoxon_rank_sum(data1, data2, alpha)
        print_results(result, data1=data1, data2=data2)

    # ── Sign test ─────────────────────────────────────────────
    elif test_name == "sign_test":
        data = get_single_dataset(input_method, "your sample")
        m0 = get_float("\nEnter the hypothesised median (e.g. 50): ")
        alpha = _get_alpha()
        result = sign_test(data, m0, alpha)
        print_results(result, data1=data)

    else:
        console.print(f"[red]Unknown test: {test_name}[/red]")


def _get_alpha():
    """
    Asks the user for a significance level.
    Defaults to 0.05 if they just press Enter.
    """
    raw = input("\nSignificance level α (press Enter for default 0.05, or q to quit): ").strip()
    if raw.lower() in ("q", "quit", "exit"):
        console.print("\n[bold]Goodbye! Good luck with your stats.[/bold]")
        sys.exit(0)
    if raw == "":
        return 0.05
    try:
        value = float(raw)
        if 0 < value < 1:
            return value
        else:
            console.print("[yellow]Invalid α — using default 0.05.[/yellow]")
            return 0.05
    except ValueError:
        console.print("[yellow]Could not parse α — using default 0.05.[/yellow]")
        return 0.05


# ─────────────────────────────────────────────
# DEMO MODE  (python main.py --demo)
# ─────────────────────────────────────────────

def run_demo():
    """
    Runs a built-in demo using the birds.csv dataset from the course homework.
    Performs a Welch's two-sample t-test comparing urban vs. rural bird song decibels.
    """
    console.print(Panel(
        "[bold]Demo Mode[/bold] — Birds.csv dataset\n"
        "Testing whether urban birds sing louder than rural birds.\n"
        "Test: Welch's Two-Sample t-Test  |  α = 0.05",
        border_style="magenta",
        expand=False,
    ))

    import os
    demo_path = os.path.join(os.path.dirname(__file__), "birds.csv")

    import pandas as pd
    try:
        df = pd.read_csv(demo_path)
    except FileNotFoundError:
        console.print("[red]birds.csv not found. Place it in the same folder as main.py.[/red]")
        return

    # Show the user what we loaded
    console.print(f"\n[green]Loaded birds.csv[/green] — {len(df)} rows, columns: {list(df.columns)}")

    # Find the decibel column and the group column (flexible — handles varying column names)
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if not numeric_cols:
        console.print("[red]No numeric columns found in birds.csv.[/red]")
        return

    # Use the first numeric column as the measurement and try to detect a group column
    decibel_col = numeric_cols[0]
    group_col   = None
    for col in df.columns:
        if df[col].dtype == object or df[col].nunique() == 2:
            group_col = col
            break

    if group_col is None:
        console.print("[red]Could not detect a grouping column in birds.csv.[/red]")
        return

    groups = df[group_col].unique()
    console.print(f"Measurement column: [cyan]{decibel_col}[/cyan]")
    console.print(f"Group column: [cyan]{group_col}[/cyan]  →  groups: {list(groups)}\n")

    # Split into two groups
    g1 = df[df[group_col] == groups[0]][decibel_col].dropna().tolist()
    g2 = df[df[group_col] == groups[1]][decibel_col].dropna().tolist()

    console.print(f"  {groups[0]} group: {len(g1)} birds")
    console.print(f"  {groups[1]} group: {len(g2)} birds\n")

    # Run the test
    result = two_sample_ttest(g1, g2, alpha=0.05)
    print_results(result, data1=g1, data2=g2)


# ─────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────

def main():
    print_banner()

    # Check for --demo flag
    if "--demo" in sys.argv:
        run_demo()
        return

    # Normal interactive mode
    try:
        while True:
            # Step 1: How does the user want to provide data?
            input_method = choose_input_method()

            # Step 2: Walk through the decision tree to pick a test
            test_name = run_decision_tree()
            console.print(f"\n[bold green]Selected test:[/bold green] {test_name.replace('_', ' ').title()}")

            # Step 3: Collect data and run the test
            run_test(test_name, input_method)

            # Step 4: Ask if the user wants to run another test
            console.print()
            again = input("Run another test? (y/n/q): ").strip().lower()
            if again not in ("y",):
                console.print("\n[bold]Goodbye! Good luck with your stats.[/bold]")
                break
    except KeyboardInterrupt:
        # Handles Ctrl+C pressed at any point
        console.print("\n\n[bold]Interrupted. Goodbye![/bold]")


# This guard means the script only runs when called directly,
# not when imported by another module.
if __name__ == "__main__":
    main()
