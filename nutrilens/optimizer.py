"""Step 2: cheapest daily plan that meets calories + protein (the 'diet problem' as linear programming)."""
import os
import pandas as pd
from scipy.optimize import linprog
from .targets import Profile, Targets, compute_targets

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "foods.csv")


def load_foods(path: str = DATA) -> pd.DataFrame:
    return pd.read_csv(path)


def _allowed(foods: pd.DataFrame, p: Profile) -> pd.DataFrame:
    f = foods.copy()
    if p.diet == "veg":
        f = f[f["veg"] == 1]
    elif p.diet == "egg":
        f = f[(f["veg"] == 1) | (f["name"] == "Egg")]
    if "diabetes" in {c.lower() for c in p.conditions}:
        f = f[f["category"] != "treat"]
    return f.reset_index(drop=True)


def plan_day(p: Profile, foods: pd.DataFrame | None = None, favourites: dict | None = None,
             targets: Targets | None = None) -> dict:
    """favourites: {"Sugar": 10, "Biscuits (Marie)": 16} -> minimum grams/day the user wants to keep eating."""
    foods = _allowed(load_foods() if foods is None else foods, p)
    t = targets or compute_targets(p)
    favourites = favourites or {}
    n = len(foods)

    cost = foods["price_100g_inr"].values / 100          # Rs per gram
    kcal = foods["kcal_100g"].values / 100
    prot = foods["protein_100g"].values / 100
    fat = foods["fat_100g"].values / 100
    fib = foods["fiber_100g"].values / 100
    is_veg = (foods["category"].isin(["veg", "fruit"])).astype(float).values

    # linprog uses A_ub @ x <= b_ub
    A, b = [], []
    A.append(kcal);  b.append(t.kcal * 1.05)             # kcal <= 105%
    A.append(-kcal); b.append(-t.kcal * 0.95)            # kcal >= 95%
    A.append(-prot); b.append(-t.protein_g)              # protein >= target
    A.append(9 * fat);  b.append(0.35 * t.kcal * 1.05)   # fat <= 35% of kcal
    A.append(-9 * fat); b.append(-0.20 * t.kcal * 0.95)  # fat >= 20% of kcal
    A.append(-fib);  b.append(-min(30, 14 * t.kcal / 1000))  # fibre
    A.append(-is_veg); b.append(-250)                    # >= 250 g veg + fruit
    cat = foods["category"]
    A.append(-(cat.isin(["dairy", "animal"])).astype(float).values); b.append(-200)  # >= 200 g milk/curd/paneer/egg/meat
    A.append(-(cat == "pulse").astype(float).values); b.append(-60)                 # >= 60 g dal/chana/soya (dry)

    bounds = []
    for _, r in foods.iterrows():
        lo = favourites.get(r["name"], 0)
        bounds.append((lo, max(r["max_g"], lo)))

    res = linprog(cost, A_ub=A, b_ub=b, bounds=bounds, method="highs")
    if not res.success:
        return {"feasible": False, "targets": t,
                "message": "No plan satisfies all constraints. Try a higher budget, relax diet type, or lower the goal."}

    items = []
    for g, (_, r) in zip(res.x, foods.iterrows()):
        if g >= 1:
            items.append({"food": r["name"], "grams": round(g), "portion": f'{g / r["unit_g"]:.1f} x {r["unit"]}',
                          "cost_inr": round(g * r["price_100g_inr"] / 100, 1),
                          "protein_g": round(g * r["protein_100g"] / 100, 1),
                          "kcal": round(g * r["kcal_100g"] / 100)})
    plan = pd.DataFrame(items).sort_values("cost_inr", ascending=False)
    total = {"cost_inr": round(float(cost @ res.x), 1), "protein_g": round(float(prot @ res.x), 1),
             "kcal": int(round(float(kcal @ res.x)))}
    return {"feasible": True, "targets": t, "plan": plan, "totals": total,
            "within_budget": total["cost_inr"] <= p.budget_inr_day,
            "min_budget_needed_inr": total["cost_inr"] if not favourites else None}
