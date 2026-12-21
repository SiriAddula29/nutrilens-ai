from nutrilens.targets import Profile, compute_targets
from nutrilens.optimizer import plan_day

def prof(**kw):
    base = dict(age=21, sex="male", height_cm=172, weight_kg=65, activity="moderate", goal="maintain", diet="veg", budget_inr_day=120)
    base.update(kw); return Profile(**base)

def test_targets_reasonable():
    t = compute_targets(prof())
    assert 2200 < t.kcal < 2800 and t.protein_g == 78

def test_plan_meets_protein_and_budget():
    r = plan_day(prof())
    assert r["feasible"]
    assert r["totals"]["protein_g"] >= r["targets"].protein_g - 1
    assert r["within_budget"]

def test_favourites_kept():
    r = plan_day(prof(), favourites={"Sugar": 15})
    assert r["feasible"]
    assert r["plan"].set_index("food").loc["Sugar", "grams"] >= 15

def test_diabetes_removes_treats():
    r = plan_day(prof(conditions=["diabetes"]))
    assert "Sugar" not in set(r["plan"]["food"])

def test_kidney_caps_protein():
    assert compute_targets(prof(conditions=["kidney"])).protein_g == round(0.8 * 65)
