from flask import Flask, render_template, request, jsonify
import sqlite3
import ast
import operator

app = Flask(__name__)

# Supported mathematical operations
operations = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod
}

# Safely evaluate mathematical expressions
def calculate_expression(node):

    if isinstance(node, ast.Expression):
        return calculate_expression(node.body)

    elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value

    elif isinstance(node, ast.BinOp):
        left = calculate_expression(node.left)
        right = calculate_expression(node.right)

        if isinstance(node.op, ast.Div) and right == 0:
            raise ZeroDivisionError

        if isinstance(node.op, ast.Mod) and right == 0:
            raise ZeroDivisionError

        operation = operations.get(type(node.op))

        if operation is None:
            raise ValueError("Invalid operator")

        return operation(left, right)

    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = calculate_expression(node.operand)

        if isinstance(node.op, ast.USub):
            return -value

        return value

    else:
        raise ValueError("Invalid expression")


# Database connection
def connect_db():
    return sqlite3.connect("calculator.db")


# Create history table
def create_table():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expression TEXT,
            result REAL
        )
    """)

    conn.commit()
    conn.close()
create_table()

# Home page
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/calculate", methods=["POST"])
def calculate():

    try:
        data = request.get_json()
        expression = data.get("expression", "")

        tree = ast.parse(expression, mode="eval")
        result = calculate_expression(tree)

        conn = connect_db()

        conn.execute(
            "INSERT INTO history (expression, result) VALUES (?, ?)",
            (expression, result)
        )

        conn.commit()
        conn.close()

        return jsonify({"result": result})

    except ZeroDivisionError:
        return jsonify({"error": "Cannot divide by zero"})

    except Exception:
        return jsonify({"error": "Invalid calculation"})


# History route
# Calculate operation
@app.route("/history")
def get_history():

    conn = connect_db()

    records = conn.execute(
        "SELECT expression, result FROM history ORDER BY id DESC"
    ).fetchall()

    conn.close()

    history = []

    for record in records:
        history.append({
            "expression": record[0],
            "result": record[1]
        })

    return jsonify(history)
# Clear calculation history
@app.route("/clear-history", methods=["POST"])
def clear_history():

    conn = connect_db()

    conn.execute("DELETE FROM history")

    conn.commit()
    conn.close()

    return jsonify({"message": "History cleared successfully"})
if __name__ == "__main__":
    create_table()
    app.run(debug=True)
