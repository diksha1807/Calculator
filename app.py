import ast
import math
import operator

import streamlit as st


st.set_page_config(page_title="Calc | Everyday calculator", page_icon="✳️", layout="centered")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "round": round,
}
CONSTANTS = {"pi": math.pi, "e": math.e}


def evaluate(expression: str) -> float:
    """Evaluate a small, safe arithmetic language without Python eval()."""
    if len(expression) > 180:
        raise ValueError("Expression is too long.")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Check the expression and try again.") from exc

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent is too large.")
            result = OPERATORS[type(node.op)](left, right)
            if not math.isfinite(result):
                raise ValueError("Result is outside the supported range.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](visit(node.operand))
        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError(f"Unknown value: {node.id}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name not in FUNCTIONS or node.keywords or len(node.args) not in (1, 2):
                raise ValueError("That function or argument list is not supported.")
            if name != "round" and len(node.args) != 1:
                raise ValueError(f"{name}() takes one argument.")
            if name == "round" and len(node.args) > 2:
                raise ValueError("round() takes one or two arguments.")
            args = [visit(arg) for arg in node.args]
            try:
                return FUNCTIONS[name](*args)
            except (ValueError, OverflowError) as exc:
                raise ValueError("That value is outside the function's domain.") from exc
        raise ValueError("Only basic math and the listed functions are allowed.")

    try:
        result = visit(tree)
    except ZeroDivisionError as exc:
        raise ValueError("Cannot divide by zero.") from exc
    if not math.isfinite(result):
        raise ValueError("Result is outside the supported range.")
    return result


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&display=swap');
:root { --ink:#171918; --muted:#737a76; --line:#e7e9e7; --mint:#d5f35c; --paper:#fbfcfa; }
.stApp { background:var(--paper); color:var(--ink); font-family:'DM Sans',sans-serif; }
.block-container { max-width:760px; padding-top:3.2rem; }
.brand { color:#68716c; font-size:.78rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; }
h1 { letter-spacing:-.055em; font-size:3.2rem !important; margin:.35rem 0 0 !important; }
.subtitle { color:var(--muted); margin:0 0 2.2rem; }
.panel { background:white; border:1px solid var(--line); border-radius:22px; padding:1.45rem; box-shadow:0 16px 40px rgba(23,25,24,.045); }
.result { background:#f3f6ef; border:1px solid #e8eee0; border-radius:16px; padding:1rem 1.15rem; margin-top:1rem; }
.result-label { color:#6a736b; font-size:.7rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
.result-number { color:var(--ink); font-family:'DM Mono',monospace; font-size:2.25rem; letter-spacing:-.05em; overflow-wrap:anywhere; }
div[data-testid="stTextInput"] input { font-family:'DM Mono',monospace; font-size:1.1rem; border-radius:12px; }
.stButton>button { border-radius:12px; border:1px solid var(--line); font-weight:600; }
.stButton>button[kind="primary"] { background:var(--mint); color:var(--ink); border:0; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="brand">✳ &nbsp; CALC / 01</div>', unsafe_allow_html=True)
st.title("A little math, made simple.")
st.markdown('<p class="subtitle">A calm, capable calculator for the everyday and beyond.</p>', unsafe_allow_html=True)

if "expression" not in st.session_state:
    st.session_state.expression = ""
if "history" not in st.session_state:
    st.session_state.history = []

st.markdown('<div class="panel">', unsafe_allow_html=True)
with st.form("calculator", clear_on_submit=False):
    expression = st.text_input(
        "Expression", value=st.session_state.expression,
        placeholder="Try  (128 × 1.08) / 4  or  sqrt(144)",
        label_visibility="collapsed", key="expression_input",
    )
    st.caption("Use +  −  *  /  %  **   ·   sqrt, sin, cos, tan, log, ln, abs, round   ·   pi, e")
    left, right = st.columns([1, 3])
    calculate = left.form_submit_button("Calculate  ↗", type="primary", use_container_width=True)
    clear = right.form_submit_button("Clear", use_container_width=True)

if clear:
    st.session_state.expression = ""
    st.session_state.pop("last_result", None)
    st.rerun()
if calculate:
    st.session_state.expression = expression
    try:
        value = evaluate(expression)
        display = f"{value:,.12g}"
        st.session_state.last_result = display
        st.session_state.history.insert(0, (expression, display))
        st.session_state.history = st.session_state.history[:8]
    except (ValueError, TypeError, OverflowError) as exc:
        st.session_state.error = str(exc)
        st.session_state.pop("last_result", None)

if "last_result" in st.session_state:
    st.markdown(f'<div class="result"><div class="result-label">Your result</div><div class="result-number">{st.session_state.last_result}</div></div>', unsafe_allow_html=True)
if "error" in st.session_state:
    st.error(st.session_state.pop("error"))
st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.history:
    st.markdown("### Recent calculations")
    for expression, result in st.session_state.history:
        st.markdown(f"`{expression}`　 **= {result}**")

st.markdown("<br><div style='color:#8b928e;font-size:.78rem'>Built with Python + Streamlit &nbsp; · &nbsp; Degrees are evaluated in radians</div>", unsafe_allow_html=True)
