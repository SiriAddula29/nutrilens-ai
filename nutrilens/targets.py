"""Step 1: turn a user profile into daily calorie / protein targets."""
from dataclasses import dataclass, field

ACTIVITY = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}
PROTEIN_PER_KG = {"maintain": 1.2, "gain": 1.6, "lose": 1.6}


@dataclass
class Profile:
    age: int
    sex: str            # "male" | "female"
    height_cm: float
    weight_kg: float
    activity: str = "light"
    goal: str = "maintain"          # maintain | gain | lose
    diet: str = "veg"               # veg | egg | nonveg
    budget_inr_day: float = 150
    conditions: list = field(default_factory=list)  # e.g. ["diabetes", "kidney"]


@dataclass
class Targets:
    kcal: float
    protein_g: float
    warnings: list


def bmr(p: Profile) -> float:
    """Mifflin-St Jeor equation."""
    base = 10 * p.weight_kg + 6.25 * p.height_cm - 5 * p.age
    return base + (5 if p.sex == "male" else -161)


def compute_targets(p: Profile) -> Targets:
    warnings = []
    conds = {c.lower() for c in p.conditions}

    if p.age < 18:
        warnings.append("Under 18: needs differ. Use this only as a rough guide and ask a doctor/dietitian.")
    if "pregnancy" in conds:
        warnings.append("Pregnancy/lactation needs medical supervision. Please consult a doctor.")

    tdee = bmr(p) * ACTIVITY[p.activity]
    adjust = {"maintain": 0, "gain": 300, "lose": -400}[p.goal]
    floor = 1500 if p.sex == "male" else 1200
    kcal = max(tdee + adjust, floor)

    protein = PROTEIN_PER_KG[p.goal] * p.weight_kg
    if "kidney" in conds:
        protein = 0.8 * p.weight_kg
        warnings.append("Kidney condition: protein capped at 0.8 g/kg. Follow your doctor's advice.")
    if "diabetes" in conds:
        warnings.append("Diabetes: sugar/treats are excluded and fibre is prioritised. Confirm with your doctor.")
    if "hypertension" in conds:
        warnings.append("Hypertension: keep added salt low (not modelled here).")

    return Targets(kcal=round(kcal), protein_g=round(protein), warnings=warnings)
