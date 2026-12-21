from nutrilens.targets import Profile
from nutrilens.optimizer import plan_day
p = Profile(age=21, sex="male", height_cm=172, weight_kg=65, activity="moderate", goal="maintain", diet="veg", budget_inr_day=120)
r = plan_day(p, favourites={"Sugar": 10})
print(r["targets"]); print(r["plan"].to_string(index=False)); print(r["totals"], "within budget:", r["within_budget"])
