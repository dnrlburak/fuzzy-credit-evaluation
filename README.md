# Fuzzy Credit Evaluation

An explainable, hierarchical **Mamdani fuzzy inference system** implemented from scratch in pure Python for mortgage/credit amount evaluation.

![Credit Inference Output](outputs/credit_inference.png)

## System Architecture

The inference engine (`fuzzy_system.py`) uses custom triangular and trapezoidal membership functions, min-max Mamdani composition, and numerical centroid defuzzification across three linked rule bases:

1. **Applicant Evaluation (12 rules):** Combines `Income` (`$0–$100k`) and `Assets` (`$0–$1M`) → `Applicant Score` (`0–10`).
2. **House Evaluation (14 rules):** Combines `Market Value` (`$0–$1M`) and `Location` (`0–10`) → `House Score` (`0–10`).
3. **Credit Decision (15 rules):** Combines `Income`, `Interest Rate` (`0–10%`), `Applicant Score`, and `House Score` → `Credit Amount` (`$0–$500k`).

## Example Scenarios (`reference_results.csv`)

| Scenario | Income | Assets | Market Value | Location | Interest | Applicant Score | House Score | Credit Amount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Low income and assets | $10,000 | $25,000 | $100,000 | 3 | 8% | 1.620 | 3.638 | $41,666.75 |
| Moderate conditions | $35,000 | $350,000 | $250,000 | 5 | 5% | 5.000 | 7.000 | $333,333.31 |
| Reference example | $50,000 | $550,000 | $400,000 | 7 | 5% | 6.838 | 7.226 | **$327,492.92** |
| Strong applicant and house | $90,000 | $900,000 | $900,000 | 9 | 3% | 8.444 | 9.000 | $402,777.55 |
| Strong applicant, weak house | $90,000 | $900,000 | $75,000 | 1 | 3% | 8.444 | 2.500 | $247,441.77 |
| Low income, high assets | $10,000 | $800,000 | $400,000 | 7 | 8% | 5.000 | 7.226 | $257,500.43 |

<details>
<summary>View Income Membership Functions</summary>

![Income Memberships](outputs/income_memberships.png)

</details>

## Usage

The core engine requires only the Python 3.10+ standard library; `matplotlib` is only needed when generating plots (`--plots`).

```bash
# Run default reference example ($327,492.92)
python main.py

# Run all 6 benchmark scenarios and export outputs/scenarios.csv
python main.py --scenarios

# Custom evaluation with saved figures (headless)
pip install -r requirements.txt
python main.py --income 20000 --assets 350000 --market-value 400000 --location 7 --interest 5 --plots --no-show
```

## Testing

```bash
python -m unittest discover -s tests -v
```

## Author

Burak Dinarlı — Ankara University, Computer Engineering (Information Systems coursework).
