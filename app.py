import json
import os
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)
DATA_FILE = "expenses.json"

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>Expense Tracker</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 650px; margin: 40px auto; padding: 0 16px; }
    form { display: flex; gap: 8px; margin-bottom: 20px; }
    input, button { padding: 8px 10px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
  </style>
</head>
<body>
  <h1>Expense Tracker</h1>
  <p><strong>Total Spent:</strong> ₹{{ total }}</p>

  <form method="POST" action="/add">
    <input type="text" name="title" placeholder="Title (e.g. Lunch)" required>
    <input type="number" name="amount" step="0.01" min="0.01" placeholder="Amount" required>
    <input type="text" name="category" placeholder="Category (e.g. Food)" required>
    <button type="submit">Add</button>
  </form>

  <table>
    <tr>
      <th>Title</th>
      <th>Category</th>
      <th>Amount (₹)</th>
      <th>Action</th>
    </tr>
    {% for item in expenses %}
    <tr>
      <td>{{ item.title }}</td>
      <td>{{ item.category }}</td>
      <td>{{ item.amount }}</td>
      <td><a href="/delete/{{ item.id }}">Delete</a></td>
    </tr>
    {% endfor %}
  </table>
</body>
</html>
"""

def load_expenses():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_expenses(expenses):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2)

@app.route("/")
def index():
    expenses = load_expenses()
    total = round(sum(item["amount"] for item in expenses), 2)
    return render_template_string(HTML_PAGE, expenses=expenses, total=total)

@app.route("/add", methods=["POST"])
def add_expense():
    expenses = load_expenses()
    next_id = max([item["id"] for item in expenses], default=0) + 1
    expenses.append({
        "id": next_id,
        "title": request.form["title"].strip(),
        "category": request.form["category"].strip(),
        "amount": float(request.form["amount"])
    })
    save_expenses(expenses)
    return redirect("/")

@app.route("/delete/<int:item_id>")
def delete_expense(item_id):
    expenses = [item for item in load_expenses() if item["id"] != item_id]
    save_expenses(expenses)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
