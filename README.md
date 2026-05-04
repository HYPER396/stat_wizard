# Statistical Test Wizard

A command-line Python app that guides you through choosing and running the right statistical test. Built for a university statistics/Python module.

## What it does

The wizard asks you a few simple questions about your data, picks the correct statistical test automatically, runs it using `scipy`, and explains the result in plain English — with colour-coded output in the terminal.

## Tests it can run

| Test | When to use it |
|---|---|
| One-sample t-test | Compare a sample mean to a known value |
| Welch's two-sample t-test | Compare means of two independent groups (normal data) |
| Paired t-test | Same subjects measured twice (before/after) |
| Binomial test | Test if a proportion matches an expected value (small n) |
| Z-test for proportion | Same as above, better for large samples |
| Chi-square test | Test if two categorical variables are associated |
| Wilcoxon Rank Sum | Compare two groups when data is not normally distributed |
| Sign test | Test if a sample median equals a specific value |

## Setup

**1. Create and activate a virtual environment (recommended):**
```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

**2. Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the app

```bash
python main.py
```

**Demo mode** (uses the built-in `birds.csv` dataset — no file needed):
```bash
python main.py --demo
```

## How to use it

1. The app asks how you want to provide data: **type it manually** or **load a CSV file**.
2. It asks a short series of questions about your data (What type? How many groups? etc.).
3. It picks the right test and asks for any extra info it needs (e.g. the hypothesised mean).
4. It prints the result: test statistic, p-value, decision, and a plain-English conclusion.
5. Optionally view a **histogram** or **Q-Q plot** of your data.
6. You can run as many tests as you like in one session.

## Example session

```
How would you like to provide your data?
  1  Type numbers manually
  2  Load from a CSV file
Your choice: 1

Q1. What type of data are you working with?
  1  Numerical
  2  Categorical
Your choice: 1

Q2. How many groups do you have?
  1  One group
  2  Two groups
Your choice: 1

Q3. What are you comparing your sample to?
  1  A known or hypothesised mean
  2  A hypothesised median
Your choice: 1

Enter your data: 12, 14, 11, 15, 13, 10, 16
Hypothesised population mean: 10

┌─ Statistical Test Result ──────────────────────────────┐
│ One-Sample t-Test                                       │
│                                                         │
│ H₀: The population mean equals 10                      │
│ H₁: The population mean does NOT equal 10              │
│                                                         │
│ t:       4.2164                                         │
│ p-value: 0.0059                                         │
│                                                         │
│ At α = 0.05: REJECT H₀                                 │
│                                                         │
│ There is enough evidence to conclude that the true      │
│ mean is different from 10.                              │
└─────────────────────────────────────────────────────────┘
```

## Project structure

```
stat_wizard/
├── main.py           ← start here; runs the whole app
├── decision_tree.py  ← the guided questions logic
├── data_input.py     ← handles manual entry and CSV loading
├── output.py         ← formats and prints results; optional plots
├── tests/
│   ├── __init__.py
│   ├── t_tests.py        ← one-sample, two-sample, paired t-tests
│   ├── proportions.py    ← binomial test, z-test for proportions
│   ├── chi_square.py     ← chi-square test of association
│   └── nonparametric.py  ← Wilcoxon rank sum, sign test
├── birds.csv         ← demo dataset (urban vs. rural bird song decibels)
├── requirements.txt
└── README.md
```

## Dependencies

- `scipy` — statistical tests
- `pandas` — CSV loading
- `matplotlib` — optional plots
- `rich` — terminal formatting
- `statsmodels` — z-test for proportions
