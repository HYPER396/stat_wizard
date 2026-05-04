# data_input.py
# Handles all data collection from the user — either typed manually or loaded from a CSV file.

import sys
import pandas as pd
from rich.console import Console
from rich.table import Table

console = Console()


def _quit_if_asked(raw):
    """Exits the program cleanly if the user typed q, quit, or exit."""
    if raw.strip().lower() in ("q", "quit", "exit"):
        console.print("\n[bold]Goodbye! Good luck with your stats.[/bold]")
        sys.exit(0)


# ─────────────────────────────────────────────
# MANUAL ENTRY
# ─────────────────────────────────────────────

def get_numbers_from_user(prompt="Enter your data (comma-separated numbers): "):
    """
    Asks the user to type numbers separated by commas.
    Keeps re-asking until valid numbers are provided.
    Returns a list of floats.
    """
    while True:
        raw = input(prompt).strip()
        _quit_if_asked(raw)
        try:
            # Split on commas, strip whitespace from each part, convert to float
            values = [float(x.strip()) for x in raw.split(",") if x.strip() != ""]
            if len(values) == 0:
                console.print("[red]No values found. Please enter at least one number.[/red]")
                continue
            # Warn if the sample is very small
            if len(values) < 5:
                console.print(
                    f"[yellow]Warning: only {len(values)} value(s) entered. "
                    "Results may be unreliable with such a small sample.[/yellow]"
                )
            return values
        except ValueError:
            console.print("[red]Could not parse that. Please enter numbers only, separated by commas.[/red]")


# ─────────────────────────────────────────────
# CSV FILE LOADING
# ─────────────────────────────────────────────

def load_csv(filepath=None):
    """
    Loads a CSV file and returns a pandas DataFrame.
    If no filepath is given, prompts the user to enter one.
    """
    if filepath is None:
        filepath = input("Enter the path to your CSV file (or q to quit): ").strip()
        _quit_if_asked(filepath)

    try:
        df = pd.read_csv(filepath)
        console.print(f"\n[green]CSV loaded successfully![/green] ({len(df)} rows, {len(df.columns)} columns)")
        return df
    except FileNotFoundError:
        console.print(f"[red]File not found: '{filepath}'. Please check the path and try again.[/red]")
        return None
    except Exception as e:
        console.print(f"[red]Error reading CSV: {e}[/red]")
        return None


def show_columns(df):
    """
    Displays the column names of a DataFrame in a neat table so the user can choose one.
    """
    table = Table(title="Available Columns", show_header=True, header_style="bold cyan")
    table.add_column("Number", style="dim", width=8)
    table.add_column("Column Name")
    table.add_column("Type", style="dim")

    for i, col in enumerate(df.columns, start=1):
        table.add_row(str(i), col, str(df[col].dtype))

    console.print(table)


def pick_column(df, prompt="Select a column by number: "):
    """
    Lets the user pick one column from the DataFrame by entering its number.
    Cleans the column (drops NaN values) and returns it as a list of floats.
    """
    show_columns(df)

    while True:
        try:
            raw = input(prompt).strip()
            _quit_if_asked(raw)
            choice = int(raw)
            if 1 <= choice <= len(df.columns):
                col_name = df.columns[choice - 1]
                series = df[col_name]

                # Drop missing values and warn the user
                n_before = len(series)
                series = series.dropna()
                n_after = len(series)

                if n_before != n_after:
                    console.print(
                        f"[yellow]Warning: {n_before - n_after} missing value(s) were removed "
                        f"from column '{col_name}'.[/yellow]"
                    )

                # Try to convert the column to numeric values
                try:
                    values = series.astype(float).tolist()
                except ValueError:
                    console.print(
                        f"[red]Column '{col_name}' does not contain numeric data. "
                        "Please choose a numeric column.[/red]"
                    )
                    continue

                if len(values) < 5:
                    console.print(
                        f"[yellow]Warning: only {len(values)} value(s) in this column. "
                        "Results may be unreliable.[/yellow]"
                    )

                console.print(f"[green]Using column:[/green] '{col_name}' ({len(values)} values)")
                return values
            else:
                console.print(f"[red]Please enter a number between 1 and {len(df.columns)}.[/red]")
        except ValueError:
            console.print("[red]Please enter a valid number.[/red]")


# ─────────────────────────────────────────────
# INTEGER / PROPORTION INPUT HELPERS
# ─────────────────────────────────────────────

def get_integer(prompt, min_val=0, max_val=None):
    """
    Prompts the user for an integer, with optional min/max bounds.
    Keeps re-asking until a valid integer is entered.
    """
    while True:
        try:
            raw = input(prompt).strip()
            _quit_if_asked(raw)
            value = int(raw)
            if value < min_val:
                console.print(f"[red]Value must be at least {min_val}.[/red]")
                continue
            if max_val is not None and value > max_val:
                console.print(f"[red]Value must be at most {max_val}.[/red]")
                continue
            return value
        except ValueError:
            console.print("[red]Please enter a whole number.[/red]")


def get_float(prompt, min_val=None, max_val=None):
    """
    Prompts the user for a decimal number, with optional bounds.
    Used for things like hypothesised means or proportions.
    """
    while True:
        try:
            raw = input(prompt).strip()
            _quit_if_asked(raw)
            value = float(raw)
            if min_val is not None and value < min_val:
                console.print(f"[red]Value must be at least {min_val}.[/red]")
                continue
            if max_val is not None and value > max_val:
                console.print(f"[red]Value must be at most {max_val}.[/red]")
                continue
            return value
        except ValueError:
            console.print("[red]Please enter a valid number (e.g. 0.5 or 3.14).[/red]")
