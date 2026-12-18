import tkinter as tk
import math
import ast
import operator

# =========================
# Calculator Settings
# =========================
root = tk.Tk()
root.title("3D Scientific Calculator")
root.geometry("500x650")
root.minsize(320, 450)
root.configure(bg="#171923")

expression = tk.StringVar()

# Supported mathematical operations
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

functions = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "factorial": math.factorial,
}

# =========================
# Safe Mathematical Parser
# =========================
def calculate_node(node):
    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Invalid number")
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in operators:
        left = calculate_node(node.left)
        right = calculate_node(node.right)
        return operators[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in operators:
        return operators[type(node.op)](calculate_node(node.operand))

    if isinstance(node, ast.Name):
        constants = {"pi": math.pi, "e": math.e}
        if node.id in constants:
            return constants[node.id]
        raise ValueError("Unknown constant")

    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        name = node.func.id
        if name not in functions or len(node.args) != 1:
            raise ValueError("Invalid function")
        if node.keywords:
            raise ValueError("Invalid arguments")
        return functions[name](calculate_node(node.args[0]))

    raise ValueError("Invalid expression")


def calculate():
    try:
        text = expression.get().replace("×", "*").replace("÷", "/")
        text = text.replace("^", "**")
        tree = ast.parse(text, mode="eval")
        result = calculate_node(tree.body)

        if isinstance(result, complex):
            raise ValueError("Complex result")
        if not math.isfinite(result):
            raise ValueError("Invalid result")

        expression.set(str(result))
    except Exception:
        expression.set("Error")


# =========================
# Button Actions
# =========================
def press(value):
    current = expression.get()

    if current == "Error":
        current = ""
        expression.set("")

    if value == "AC":
        expression.set("")
    elif value == "DEL":
        expression.set(current[:-1])
    elif value == "=":
        calculate()
    elif value == "√":
        expression.set(current + "sqrt(")
    elif value in ("sin", "cos", "tan", "log", "ln"):
        expression.set(current + value + "(")
    elif value == "x²":
        expression.set(current + "^2")
    elif value == "π":
        expression.set(current + "pi")
    elif value == "e":
        expression.set(current + "e")
    elif value == "n!":
        expression.set(current + "factorial(")
    elif value == "×":
        expression.set(current + "×")
    elif value == "÷":
        expression.set(current + "÷")
    else:
        expression.set(current + value)


# =========================
# Display Screen
# =========================
display = tk.Entry(
    root,
    textvariable=expression,
    font=("Arial", 25, "bold"),
    justify="right",
    bg="#252A3A",
    fg="#FFFFFF",
    insertbackground="white",
    relief="sunken",
    bd=6
)
display.grid(
    row=0, column=0, columnspan=5,
    sticky="nsew", padx=10, pady=12, ipady=18
)

# =========================
# Calculator Buttons
# =========================
buttons = [
    ["sin", "cos", "tan", "log", "ln"],
    ["√", "x²", "^", "n!", "π"],
    ["AC", "DEL", "(", ")", "÷"],
    ["7", "8", "9", "×", "%"],
    ["4", "5", "6", "-", "e"],
    ["1", "2", "3", "+", "0"],
    [".", "00", "=", "", ""],
]

special = {
    "AC": "#E74C3C",
    "DEL": "#E67E22",
    "=": "#16A085",
    "÷": "#6C63FF",
    "×": "#6C63FF",
    "+": "#6C63FF",
    "-": "#6C63FF",
    "^": "#6C63FF",
}

all_buttons = []

for r, row in enumerate(buttons, start=1):
    for c, label in enumerate(row):
        if not label:
            continue

        button = tk.Button(
            root,
            text=label,
            font=("Arial", 14, "bold"),
            bg=special.get(label, "#34394B"),
            fg="white",
            activebackground="#8B5CF6",
            activeforeground="white",
            relief="raised",
            bd=4,
            cursor="hand2",
            command=lambda value=label: press(value)
        )

        button.grid(
            row=r, column=c,
            sticky="nsew",
            padx=4, pady=4,
            ipadx=2, ipady=4
        )

        all_buttons.append(button)

# =========================
# Auto-sizing Layout
# =========================
for col in range(5):
    root.grid_columnconfigure(col, weight=1, uniform="columns")

for row in range(1, 8):
    root.grid_rowconfigure(row, weight=1, uniform="rows")

root.grid_rowconfigure(0, weight=1)

def resize_widgets(event):
    if event.widget != root:
        return

    # Automatically adjust button font sizes
    font_size = max(8, min(18, event.width // 28))

    for button in all_buttons:
        button.configure(font=("Arial", font_size, "bold"))

    display.configure(
        font=("Arial", max(12, min(28, event.width // 20)), "bold")
    )

root.bind("<Configure>", resize_widgets)

# Keyboard support
def keyboard_input(event):
    if event.char in "0123456789.+-*/()%":
        expression.set(expression.get() + event.char)
    elif event.keysym == "Return":
        calculate()
    elif event.keysym == "Escape":
        expression.set("")
    elif event.keysym == "BackSpace":
        expression.set(expression.get()[:-1])

root.bind("<Key>", keyboard_input)

root.mainloop()