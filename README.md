# Solar Battery Control

Optimize home battery charge and discharge schedules to minimize electricity cost, given hourly prices and solar generation. The examples model a residential battery with capacity limits, power limits, and round-trip efficiency.

## What’s in this repo

| Script | Description |
|--------|-------------|
| `lacaExamp.py` | Los Angeles–style example with synthetic hourly prices and solar data. Uses **SciPy** linear programming (`linprog`, HiGHS solver). Plots price, solar, discharge, and state of charge. |
| `examp1.py` | Cambridge, MA example that pulls real weather from **Meteostat**, estimates solar from sunshine minutes, and optimizes with **CVXPY**. |
| `main.py` | Placeholder entry point. |

Both optimization examples decide when to charge and discharge the battery over 24 hours while respecting state-of-charge and power constraints.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Python **3.13** (see `.python-version`)

## Setup

From the project root:

```bash
uv sync
```

This creates a virtual environment (`.venv`) and installs dependencies from `pyproject.toml` (NumPy, SciPy, Matplotlib, CVXPY, Pyomo, Meteostat, and others).

## Run the examples

**LA example (plot):**

```bash
uv run python lacaExamp.py
```

A Matplotlib window shows electricity price, solar generation, battery discharge, and state of charge.

**Cambridge example (weather + optimization):**

```bash
uv run python examp1.py
```

Downloads hourly weather for a sample day and prints the optimized charge/discharge schedule.

**Placeholder main:**

```bash
uv run python main.py
```

## Running in VS Code / IPython

Select the project’s `.venv` as the Python interpreter, then run cells or scripts as usual. For `lacaExamp.py` and `examp1.py`, use:

```bash
uv run python <script>.py
```

so the correct environment and dependencies are used.

## Solver notes

- `lacaExamp.py` uses SciPy’s built-in **HiGHS** solver — no separate GLPK or CBC install is required.
- `examp1.py` uses **CVXPY**, which picks an available solver automatically (often ECOS or OSQP for this problem size).
- **Pyomo** is installed for modeling experiments, but external solvers such as GLPK (`glpsol`) or CBC are not bundled. On Windows, installing those binaries separately can be awkward; prefer SciPy or CVXPY for the examples above.

## Customizing

Replace the sample price and solar arrays in `lacaExamp.py`, or change location, dates, and battery parameters (`E_max`, `P_max`, `eff` / `eta`) in either script to match your system.
