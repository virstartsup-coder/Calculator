import ast
import operator as op
import tkinter as tk
from tkinter import ttk


# --- Safe expression evaluation (numbers + basic arithmetic only) ---
_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def safe_eval(expr: str) -> float:
    """
    Evaluate a basic arithmetic expression safely.
    Allowed: numbers, + - * /, parentheses, unary +/-.
    """
    node = ast.parse(expr, mode="eval")

    def _eval(n):
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.Num):  # pragma: no cover (older Python)
            return float(n.n)
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](_eval(n.left), _eval(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](_eval(n.operand))
        raise ValueError("Invalid expression")

    return _eval(node)


# --- UI ---
class CalculatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)

        self.expr = tk.StringVar(value="")
        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        pad = 10
        root = ttk.Frame(self, padding=pad)
        root.grid(row=0, column=0, sticky="nsew")

        entry = ttk.Entry(
            root,
            textvariable=self.expr,
            font=("Segoe UI", 18),
            justify="right",
            width=18,
        )
        entry.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, pad))
        entry.focus_set()

        buttons = [
            ("C", 1, 0, self.clear),
            ("⌫", 1, 1, self.backspace),
            ("(", 1, 2, lambda: self.append("(")),
            (")", 1, 3, lambda: self.append(")")),
            ("7", 2, 0, lambda: self.append("7")),
            ("8", 2, 1, lambda: self.append("8")),
            ("9", 2, 2, lambda: self.append("9")),
            ("÷", 2, 3, lambda: self.append("/")),
            ("4", 3, 0, lambda: self.append("4")),
            ("5", 3, 1, lambda: self.append("5")),
            ("6", 3, 2, lambda: self.append("6")),
            ("×", 3, 3, lambda: self.append("*")),
            ("1", 4, 0, lambda: self.append("1")),
            ("2", 4, 1, lambda: self.append("2")),
            ("3", 4, 2, lambda: self.append("3")),
            ("−", 4, 3, lambda: self.append("-")),
            ("0", 5, 0, lambda: self.append("0")),
            (".", 5, 1, lambda: self.append(".")),
            ("=", 5, 2, self.equals),
            ("+", 5, 3, lambda: self.append("+")),
        ]

        for (text, r, c, cmd) in buttons:
            btn = ttk.Button(root, text=text, command=cmd)
            btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

        # Make grid cells uniform
        for c in range(4):
            root.columnconfigure(c, weight=1)
        for r in range(1, 6):
            root.rowconfigure(r, weight=1)

    def _bind_keys(self):
        self.bind("<Return>", lambda e: self.equals())
        self.bind("<KP_Enter>", lambda e: self.equals())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>", lambda e: self.clear())

        allowed = set("0123456789.+-*/()")

        def on_key(e):
            if e.char in allowed:
                self.append(e.char)
                return "break"

        self.bind("<KeyPress>", on_key)

    def append(self, s: str):
        self.expr.set(self.expr.get() + s)

    def clear(self):
        self.expr.set("")

    def backspace(self):
        cur = self.expr.get()
        self.expr.set(cur[:-1])

    def equals(self):
        cur = self.expr.get().strip()
        if not cur:
            return
        try:
            result = safe_eval(cur)
            # Clean display: show int if it's whole
            if abs(result - int(result)) < 1e-12:
                self.expr.set(str(int(result)))
            else:
                self.expr.set(str(result))
        except ZeroDivisionError:
            self.expr.set("Cannot divide by zero")
        except Exception:
            self.expr.set("Error")


if __name__ == "__main__":
    CalculatorApp().mainloop()

