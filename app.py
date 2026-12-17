from flask import Flask, render_template, request
from compiler_core import tokenize, build_symbol_table, parse

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    source_code = ""
    tokens = []
    symbol_table = []
    lexical_error = None
    syntax_result = None
    compiled = False

    if request.method == "POST":
        source_code = request.form.get("source_code", "").strip()
        compiled = True

        # Phase 1: Lexical Analysis
        tokens, lexical_error = tokenize(source_code)

        # Phases 2 and 3 run only when lexical analysis succeeds.
        if lexical_error is None:
            symbol_table = build_symbol_table(tokens)
            syntax_result = parse(tokens)

    return render_template(
        "index.html",
        source_code=source_code,
        tokens=tokens,
        symbol_table=symbol_table,
        lexical_error=lexical_error,
        syntax_result=syntax_result,
        compiled=compiled,
    )

if __name__ == "__main__":
    app.run(debug=True)
