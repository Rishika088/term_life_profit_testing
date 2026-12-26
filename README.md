```markdown
# 20-Year Term Life Insurance Profit-Testing & Pricing Engine

An actuarial cash-flow projection and statutory reserving model built in **Excel** and validated in **Python** for a ₹50 Lakh, 20-year level term life product.

## Key Features
- **Multi-Decrement Cash-Flow Model (Excel):** Tracks surviving in-force policies under mortality ($q_x$) and lapse ($q_x^{(w)}$) decrements, initial/renewal commissions, inflating expenses, and investment income.
- **Statutory Reserving ($V_t$):** Calculates prospective net premium reserves at a prudent 5.0% valuation interest rate, capturing Year-1 New Business Strain (`-₹1,900.95`).
- **Sensitivity & Break-Even Analysis:** Uses Excel Goal Seek (`₹6,970.85` breakeven floor) and a 25-scenario two-way Data Table (Lapse Rate vs. Risk Discount Rate).
- **Excel-to-Python Reconciliation & Rate Card:** Replicates spreadsheet outputs to the exact paisa (`₹3,449.47` NPV, `6.30%` Profit Margin) and uses `scipy.optimize.brentq` to solve a 24-segment commercial rate card across ages 25–50, gender, and smoker status.

## Repository Files
- `Term_Life_Profit_Testing.xlsx` — Complete 3-tab Excel model (`Assumptions`, `Cashflows`, `Summary`)
- `term_life_pricing_engine.py` — Python validation & multi-segment pricing script
- `commercial_term_rate_card.csv` — Generated 24-cell annual premium schedule
- `Term_Life_Pricing_Case_Study.pdf` — 2-page executive summary with charts and risk takeaways
```
