from flask import Flask, render_template, request, redirect, url_for, flash
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Needed for flash messages

# Files to store data
HISTORY_FILE = "history.txt"
BALANCE_FILE = "balance.txt"
STOCK_FILE = "stock.txt"

# Helper functions
def read_file(filename, default_value=0):
    """Read a single value from a file, return default if file does not exist or invalid."""
    if not os.path.exists(filename):
        return default_value
    try:
        with open(filename, "r") as f:
            return float(f.read())
    except:
        return default_value

def write_file(filename, value):
    """Write a single value to a file."""
    try:
        with open(filename, "w") as f:
            f.write(str(value))
    except Exception as e:
        print(f"Error writing to {filename}: {e}")

def append_history(entry):
    """Append a new line to history."""
    try:
        with open(HISTORY_FILE, "a") as f:
            f.write(entry + "\n")
    except Exception as e:
        print(f"Error writing to history: {e}")

def read_history(from_line=None, to_line=None):
    """Read history, optionally from a range."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            lines = f.readlines()
        lines = [line.strip() for line in lines]
        if from_line is not None and to_line is not None:
            from_line = max(0, from_line)
            to_line = min(len(lines), to_line)
            lines = lines[from_line:to_line]
        return lines
    except Exception as e:
        print(f"Error reading history: {e}")
        return []

# Routes
@app.route("/", methods=["GET", "POST"])
def main():
    stock = read_file(STOCK_FILE)
    balance = read_file(BALANCE_FILE)

    if request.method == "POST":
        form_type = request.form.get("form_type")

        try:
            if form_type == "purchase":
                quantity = int(request.form.get("quantity", 0))
                price = float(request.form.get("price", 0))
                if quantity <= 0 or price <= 0:
                    raise ValueError("Quantity and price must be positive.")
                total_cost = quantity * price
                if balance < total_cost:
                    raise ValueError("Insufficient balance for this purchase.")
                stock += quantity
                balance -= total_cost
                write_file(STOCK_FILE, stock)
                write_file(BALANCE_FILE, balance)
                append_history(f"Purchase: {quantity} units at {price} each. Total cost: {total_cost}")

            elif form_type == "sale":
                quantity = int(request.form.get("quantity", 0))
                price = float(request.form.get("price", 0))
                if quantity <= 0 or price <= 0:
                    raise ValueError("Quantity and price must be positive.")
                if stock < quantity:
                    raise ValueError("Not enough stock for this sale.")
                stock -= quantity
                balance += quantity * price
                write_file(STOCK_FILE, stock)
                write_file(BALANCE_FILE, balance)
                append_history(f"Sale: {quantity} units at {price} each. Revenue: {quantity * price}")

            elif form_type == "balance_change":
                amount = float(request.form.get("amount", 0))
                balance += amount
                write_file(BALANCE_FILE, balance)
                append_history(f"Balance change: {amount}")

            return redirect(url_for("main"))

        except Exception as e:
            flash(str(e))

    return render_template("main.html", stock=stock, balance=balance)

@app.route("/history/")
@app.route("/history/<int:line_from>/<int:line_to>/")
def history(line_from=None, line_to=None):
    try:
        hist = read_history(line_from, line_to)
    except Exception as e:
        flash(f"Error retrieving history: {e}")
        hist = []
    return render_template("history.html", history=hist)

if __name__ == "__main__":
    app.run(debug=True)
