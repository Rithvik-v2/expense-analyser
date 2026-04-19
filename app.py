from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from database import init_db, add_transaction, get_all_transactions, get_category_totals, get_budgets
from model import predict_risk, train_model
from datetime import datetime

app = Flask(__name__)
CORS(app)

init_db()
train_model()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/add", methods=["POST"])
def add():
    data = request.json
    add_transaction(data["date"], data["category"], float(data["amount"]), data.get("note",""))
    return jsonify({"status": "ok"})

@app.route("/dashboard", methods=["GET"])
def dashboard():
    totals = get_category_totals()
    budgets = get_budgets()
    total_spent = sum(totals.values())
    day = datetime.now().day
    risk = predict_risk(total_spent, day)
    categories = list(budgets.keys())
    spent = [totals.get(c, 0) for c in categories]
    limits = [budgets[c] for c in categories]
    return jsonify({
        "categories": categories,
        "spent": spent,
        "limits": limits,
        "total_spent": total_spent,
        "total_budget": 8000,
        "risk": risk
    })

@app.route("/transactions", methods=["GET"])
def transactions():
    rows = get_all_transactions()
    return jsonify([{"id":r[0],"date":r[1],"category":r[2],"amount":r[3],"note":r[4]} for r in rows])

if __name__ == "__main__":
    app.run(debug=True)