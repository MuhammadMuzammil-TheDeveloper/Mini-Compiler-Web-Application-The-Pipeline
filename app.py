from flask import Flask, render_template, request
from compiler_core import (tokenize, build_symbol_table, parse, first_follow,
                           ll1_table, ll1_trace, shift_reduce_trace, generate_tac,
                           format_tac, optimize_tac, generate_target)

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    source_code = ""
    tokens = []
    symbol_table = []
    lexical_error = None
    syntax_result = None
    compiled = False
    optimize = False
    part2 = {}

    if request.method == "POST":
        source_code = request.form.get("source_code", "").strip()
        compiled = True
        optimize = "optimize" in request.form

        # Phase 1: Lexical Analysis
        tokens, lexical_error = tokenize(source_code)

        # Phases 2 and 3 run only when lexical analysis succeeds.
        if lexical_error is None:
            symbol_table = build_symbol_table(tokens)
            syntax_result = parse(tokens)

            # Phases 4-5 tables depend only on the grammar, so they survive a
            # syntax error. Traces and code need a successful parse.
            part2 = {"sets": first_follow(), "table": ll1_table()}
            if syntax_result["success"]:
                code = generate_tac(tokens)
                part2["ll1"] = ll1_trace(tokens)
                part2["sr"] = shift_reduce_trace(tokens)
                part2["tac"] = format_tac(code)
                if optimize:
                    code = optimize_tac(code)
                    part2["optimized"] = format_tac(code)
                part2["target"] = generate_target(code)

    return render_template(
        "index.html",
        source_code=source_code,
        tokens=tokens,
        symbol_table=symbol_table,
        lexical_error=lexical_error,
        syntax_result=syntax_result,
        compiled=compiled,
        optimize=optimize,
        part2=part2,
    )

if __name__ == "__main__":
    app.run(debug=True)
