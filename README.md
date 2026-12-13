# Calc — everyday calculator

A small, polished scientific calculator built with Python and Streamlit. It supports arithmetic, parentheses, powers, modulo, common math functions, constants, and a short calculation history.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Supported input

- Operators: `+`, `-`, `*`, `/`, `%`, `**`, and parentheses
- Functions: `sqrt`, `sin`, `cos`, `tan`, `log` (base 10), `ln`, `abs`, `round`
- Constants: `pi`, `e`
- Trigonometric functions use radians

Expressions are parsed with Python's AST and evaluated from a small allowlist; arbitrary Python code is not executed.

## Deploy

The app is ready for [Streamlit Community Cloud](https://share.streamlit.io/): push this repository to GitHub, select the repository and `app.py` as the entry point, then deploy.
