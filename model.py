import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle, os

MODEL_FILE = "model.pkl"

def train_model():
    data = {
        "day": [5,10,15,20,25,28,3,8,14,22,27,30,6,12,18,24,29,2,9,16],
        "cumulative": [1200,2500,4000,5500,6800,7500,800,1800,3200,5000,6500,7800,
                       1500,3000,4500,6200,7200,600,1600,3800],
        "budget": [8000]*20,
        "overspent": [0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,1,1,0,0,0]
    }
    df = pd.DataFrame(data)
    df["pct_spent"] = df["cumulative"] / df["budget"]
    df["days_left"] = 30 - df["day"]
    df["burn_rate"] = df["cumulative"] / df["day"]

    X = df[["pct_spent", "days_left", "burn_rate"]]
    y = df["overspent"]

    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X, y)

    with open(MODEL_FILE, "wb") as f:
        pickle.dump(model, f)
    return model

def predict_risk(cumulative_spent, day_of_month, monthly_budget=8000):
    if not os.path.exists(MODEL_FILE):
        train_model()
    with open(MODEL_FILE, "rb") as f:
        model = pickle.load(f)

    pct = cumulative_spent / monthly_budget
    days_left = 30 - day_of_month
    burn = cumulative_spent / max(day_of_month, 1)
    projected = burn * 30

    risk = model.predict([[pct, days_left, burn]])[0]
    return {
        "risk": int(risk),
        "label": "⚠️ HIGH RISK" if risk else "✅ SAFE",
        "projected_spend": round(projected, 2)
    }
