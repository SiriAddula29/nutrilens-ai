import streamlit as st
from nutrilens.targets import Profile
from nutrilens.optimizer import plan_day, load_foods

st.set_page_config(page_title="NutriLens AI", page_icon="🥗")
st.title("🥗 NutriLens AI: healthy eating on a budget")

with st.sidebar:
    age = st.number_input("Age", 10, 80, 21)
    sex = st.selectbox("Sex", ["male", "female"])
    height = st.number_input("Height (cm)", 120, 220, 172)
    weight = st.number_input("Weight (kg)", 30, 150, 65)
    activity = st.selectbox("Activity", ["sedentary", "light", "moderate", "active"], index=1)
    goal = st.selectbox("Goal", ["maintain", "gain", "lose"])
    diet = st.selectbox("Diet", ["veg", "egg", "nonveg"])
    budget = st.slider("Daily food budget (Rs)", 50, 400, 120, 10)
    conditions = st.multiselect("Health conditions", ["diabetes", "kidney", "hypertension", "pregnancy"])
    foods = load_foods()
    treats = st.multiselect("Foods I don't want to give up", foods["name"].tolist())

p = Profile(age, sex, height, weight, activity, goal, diet, budget, conditions)
fav = {name: 10 for name in treats}
r = plan_day(p, favourites=fav)

for w in r["targets"].warnings:
    st.warning(w)
c1, c2 = st.columns(2)
c1.metric("Target calories", f'{r["targets"].kcal} kcal')
c2.metric("Target protein", f'{r["targets"].protein_g} g')

if not r["feasible"]:
    st.error(r["message"])
else:
    t = r["totals"]
    st.success(f'Plan cost: Rs {t["cost_inr"]} / day | protein {t["protein_g"]} g | {t["kcal"]} kcal')
    if not r["within_budget"]:
        st.error(f'This needs Rs {t["cost_inr"]}/day, above your Rs {budget} budget. Raise the budget or relax a goal.')
    st.dataframe(r["plan"], hide_index=True)
