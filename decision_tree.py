# decision_tree.py
# Guides the user through a series of questions to determine which statistical test to run.
# Each question offers numbered options so the user just types 1, 2, or 3.

import sys
from rich.console import Console
from rich.panel import Panel

console = Console()


def ask(question, options):
    """
    Displays a numbered question and returns the user's integer choice.

    question -- the question text to show
    options  -- list of answer strings, e.g. ["One group", "Two groups"]
    """
    console.print(f"\n[bold yellow]{question}[/bold yellow]")
    for i, opt in enumerate(options, start=1):
        console.print(f"  [cyan]{i}[/cyan]  {opt}")
    console.print(f"  [dim]q  Quit[/dim]")

    while True:
        raw = input("Your choice: ").strip()
        if raw.lower() in ("q", "quit", "exit"):
            console.print("\n[bold]Goodbye! Good luck with your stats.[/bold]")
            sys.exit(0)
        try:
            choice = int(raw)
            if 1 <= choice <= len(options):
                return choice
            else:
                console.print(f"[red]Please enter a number between 1 and {len(options)}.[/red]")
        except ValueError:
            console.print("[red]Please type the number of your choice (e.g. 1, 2, 3).[/red]")


def run_decision_tree():
    """
    Walks the user through the decision tree and returns the name of the
    statistical test they should run.

    Return values (strings) map directly to cases in main.py:
        "one_sample_ttest"
        "two_sample_ttest"
        "paired_ttest"
        "binomial_test"
        "z_test_proportion"
        "chi_square_test"
        "wilcoxon_rank_sum"
        "sign_test"
    """

    console.print(Panel(
        "Answer the questions below to find the right statistical test.\n"
        "Type the [bold cyan]number[/bold cyan] next to your answer and press Enter.",
        title="[bold]Decision Tree[/bold]",
        border_style="yellow",
        expand=False,
    ))

    # ── Q1: What kind of data? ────────────────────────────────
    q1 = ask(
        "Q1. What type of data are you working with?",
        [
            "Numerical  (measurements, scores, counts that can be averaged)",
            "Categorical  (groups, yes/no answers, categories)",
        ]
    )

    # ── Categorical branch ────────────────────────────────────
    if q1 == 2:
        q5 = ask(
            "Q2. What are you trying to find out?",
            [
                "Testing if a proportion matches an expected value  (e.g. is the coin fair?)",
                "Testing if two categorical variables are related / associated",
                "Comparing proportions between two separate groups",
            ]
        )
        if q5 == 1:
            return "binomial_test"
        elif q5 == 2:
            return "chi_square_test"
        else:
            return "z_test_proportion"

    # ── Numerical branch ──────────────────────────────────────
    q2 = ask(
        "Q2. How many groups or samples do you have?",
        [
            "One group  (comparing my sample to a known or expected value)",
            "Two groups  (comparing two sets of measurements)",
        ]
    )

    # One group
    if q2 == 1:
        q3 = ask(
            "Q3. What are you comparing your sample to?",
            [
                "A known or hypothesised mean  (e.g. 'is the average height 170 cm?')",
                "A hypothesised median  (e.g. 'is the median score 50?')",
            ]
        )
        if q3 == 1:
            return "one_sample_ttest"
        else:
            return "sign_test"

    # Two groups
    q4 = ask(
        "Q3. What describes your two groups best?",
        [
            "Same subjects measured twice  (before/after, repeated measures)",
            "Two independent groups — data looks roughly normal (bell-shaped)",
            "Two independent groups — data has outliers or is NOT normal",
        ]
    )
    if q4 == 1:
        return "paired_ttest"
    elif q4 == 2:
        return "two_sample_ttest"
    else:
        return "wilcoxon_rank_sum"
