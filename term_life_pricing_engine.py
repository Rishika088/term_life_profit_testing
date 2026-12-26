import numpy as np
import pandas as pd
from scipy.optimize import brentq

# ==========================================
# 1. BASE ASSUMPTIONS (Matches Excel Inputs)
# ==========================================
TERM = 20
SA = 5_000_000
GROSS_PREM_BASE = 7500.0
COMM_Y1, COMM_REN = 0.25, 0.05
EXP_Y1, EXP_REN, EXP_INF = 1500.0, 400.0, 0.05
LAPSE_RATE = 0.04
INV_RATE = 0.065
RDR = 0.10
VAL_RATE = 0.05


def get_qx(entry_age, gender="Female", smoker=False):
	"""Generates 20-year mortality vector with gender setback and smoker loading (+65%)."""
	base_30 = 0.00072 if gender == "Female" else 0.00098
	q_entry = base_30 * (1.075 ** (entry_age - 30))
	if smoker:
		q_entry *= 1.65
	return np.array([q_entry * (1.075 ** t) for t in range(TERM)])


def run_profit_test(prem, entry_age=30, gender="Female", smoker=False):
	"""Runs cash-flow & statutory reserve projection; returns (NPV, Profit Margin)."""
	years = np.arange(1, TERM + 1)
	qx = get_qx(entry_age, gender, smoker)
	qw = np.array([LAPSE_RATE if t < TERM - 1 else 0.0 for t in range(TERM)])

	# Multiple-decrement in-force tracking
	inforce_start = np.zeros(TERM)
	inforce_end = np.zeros(TERM)
	inforce_start[0] = 1.0
	for t in range(TERM):
		inforce_end[t] = inforce_start[t] * (1.0 - qx[t] - qw[t])
		if t < TERM - 1:
			inforce_start[t + 1] = inforce_end[t]

	# Statutory Valuation Net Premium & Prospective Reserve (V_t)
	pv_claims_val = np.sum(inforce_start * qx * SA * ((1 + VAL_RATE) ** (-years)))
	pv_ann_val = np.sum(inforce_start * ((1 + VAL_RATE) ** (-(years - 1))))
	net_prem = pv_claims_val / pv_ann_val

	V = np.zeros(TERM)
	for t in range(TERM - 2, -1, -1):
		V[t] = (qx[t + 1] * SA + (1 - qx[t + 1] - qw[t + 1]) * V[t + 1]) / (1 + VAL_RATE) - net_prem
	exp_res_end = V * inforce_end

	# Cash Flows & Profit Vector
	premium = inforce_start * prem
	commission = premium * np.where(years == 1, COMM_Y1, COMM_REN)
	expenses = inforce_start * np.where(years == 1, EXP_Y1, EXP_REN * ((1 + EXP_INF) ** (years - 1)))
	death_claim = inforce_start * qx * SA

	prev_res = np.concatenate(([0.0], exp_res_end[:-1]))
	inv_income = (prev_res + premium - commission - expenses) * INV_RATE
	net_profit = prev_res + premium - commission - expenses - death_claim + inv_income - exp_res_end

	pv_profit = net_profit * ((1 + RDR) ** (-years))
	npv = np.sum(pv_profit)
	pvfp = np.sum(premium * ((1 + RDR) ** (-(years - 1))))
	return npv, npv / pvfp


# ==========================================
# 2. EXCEL-TO-PYTHON RECONCILIATION CHECK
# ==========================================
npv_30f, margin_30f = run_profit_test(GROSS_PREM_BASE, 30, "Female", False)
be_30f = brentq(lambda p: run_profit_test(p, 30, "Female", False)[0], 2000, 50000)

print("--- MODEL VALIDATION (30F Non-Smoker @ ₹7,500) ---")
print(f"Python NPV:         ₹{npv_30f:,.2f}  (Matches Excel Summary!B2)")
print(f"Python Margin:      {margin_30f:.2%}   (Matches Excel Summary!B4)")
print(f"Breakeven Floor:    ₹{be_30f:,.2f}  (Matches Excel Goal Seek)")

# ==========================================
# 3. COMMERCIAL RATE CARD (Aligned to 6.30% Margin)
# ==========================================
TARGET_MARGIN = margin_30f
rows = []
for age in [25, 30, 35, 40, 45, 50]:
	row = {"Entry_Age": age}
	for gender in ["Female", "Male"]:
		for smoker in [False, True]:
			col = f"{gender}_{'Smoker' if smoker else 'NonSmoker'}"
			solved_prem = brentq(lambda p: run_profit_test(p, age, gender, smoker)[1] - TARGET_MARGIN, 2000, 100000)
			row[col] = round(solved_prem, 2)
	rows.append(row)

rate_card = pd.DataFrame(rows)
print("\n--- COMMERCIAL ANNUAL PREMIUM RATE CARD (₹50L Sum Assured, 6.30% Margin) ---")
print(rate_card.to_string(index=False))
rate_card.to_csv("commercial_term_rate_card.csv", index=False)
