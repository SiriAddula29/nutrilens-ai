# NutriLens AI
Budget-aware nutrition planner + food recognition + RAG assistant.
Phase 1 (this starter): profile -> calorie/protein targets -> cheapest plan that meets them.

    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python run_demo.py
    pytest
    streamlit run app.py

NOTE: data/foods.csv values and prices are approximate placeholders. Replace with IFCT 2017 / your local market prices.
This is not medical advice.
