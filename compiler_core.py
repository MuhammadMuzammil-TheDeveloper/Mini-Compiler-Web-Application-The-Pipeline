import re

# Token format: {"type": token_type, "value": lexeme, "position": start_index}
KEYWORDS = {"int", "float", "double", "char"}
TOKEN_SPECIFICATION = [
    ("WHITESPACE", r"\s+"),
    ("FLOAT",      r"\d+\.\d+"),
    ("INTEGER",    r"\d+"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("ASSIGN",     r"="),
    ("ARITH_OP",   r"[+\-*/]"),
    ("SEPARATOR",  r"[;,()]"),
]

def tokenize(source):
    """Convert source text into tokens; return (tokens, lexical_error)."""
    tokens = []
    position = 0

    while position < len(source):
        matched = False
        for token_type, pattern in TOKEN_SPECIFICATION:
            match = re.match(pattern, source[position:])
            if not match:
                continue

            value = match.group(0)
            matched = True
            if token_type != "WHITESPACE":
                if token_type == "IDENTIFIER" and value in KEYWORDS:
                    token_type = "KEYWORD"
                tokens.append({
                    "type": token_type,
                    "value": value,
                    "position": position
                })
            position += len(value)
            break

        if not matched:
            bad_character = source[position]
            return [], {
                "message": f"Illegal character '{bad_character}' at position {position}.",
                "position": position,
                "character": bad_character
            }

    return tokens, None


def build_symbol_table(tokens):
    """Build unique identifier entries in order of first declaration."""
    symbols = []
    declared_names = set()

    for index, token in enumerate(tokens):
        if token["type"] != "KEYWORD":
            continue
        if index + 1 >= len(tokens):
            continue

        next_token = tokens[index + 1]
        if next_token["type"] == "IDENTIFIER":
            name = next_token["value"]
            if name not in declared_names:
                symbols.append({
                    "id": len(symbols) + 1,
                    "name": name,
                    "type": token["value"]
                })
                declared_names.add(name)

    return symbols


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def current_token(self):
        if self.current < len(self.tokens):
            return self.tokens[self.current]
        return None

    def error(self, expected):
        token = self.current_token()
        if token is None:
            position = self.tokens[-1]["position"] + len(self.tokens[-1]["value"]) if self.tokens else 0
            found = "end of input"
        else:
            position = token["position"]
            found = repr(token["value"])
        raise SyntaxError(
            f"Syntax error at position {position}: expected {expected}, found {found}."
        )

    def match(self, token_type, expected=None, value=None):
        token = self.current_token()
        if token is not None and token["type"] == token_type and value in (None, token["value"]):
            self.current += 1
            return token
        self.error(expected or token_type)

    def parse_program(self):
        if not self.tokens:
            self.error("a declaration (int, float, double, or char)")

        while self.current_token() is not None:
            self.parse_declaration()

    def parse_declaration(self):
        token = self.current_token()
        if token is None or token["type"] != "KEYWORD":
            self.error("a data type (int, float, double, or char)")
        self.current += 1

        self.match("IDENTIFIER", "an identifier")
        self.match("ASSIGN", "'='")
        self.parse_expression()
        self.match("SEPARATOR", "';'", ";")

    def parse_expression(self):          # expr -> term rest
        self.parse_term()
        while (self.current_token() is not None
               and self.current_token()["type"] == "ARITH_OP"):   # rest -> op term rest
            self.current += 1
            self.parse_term()

    def parse_term(self):                # term -> id | num
        token = self.current_token()
        if token is None or token["type"] not in ("IDENTIFIER", "INTEGER", "FLOAT"):
            self.error("an identifier, integer, or float")
        self.current += 1


def parse(tokens):
    """Return a syntax verdict dictionary instead of raising into Flask."""
    try:
        Parser(tokens).parse_program()
        return {"success": True, "message": "Declaration is syntactically CORRECT."}
    except SyntaxError as exc:
        return {"success": False, "message": str(exc)}


# ---------- Part 2 ----------
# decl -> type id = expr ;    expr -> term rest
# rest -> op term rest | ε    term -> id | num
EPS = "ε"
NONTERMINALS = ("decl", "expr", "rest", "term")
TERMINALS = ("type", "id", "num", "=", "op", ";", "$")
LL1 = {
    ("decl", "type"): ["type", "id", "=", "expr", ";"],
    ("expr", "id"): ["term", "rest"],
    ("expr", "num"): ["term", "rest"],
    ("rest", "op"): ["op", "term", "rest"],
    ("rest", ";"): [EPS],
    ("term", "id"): ["id"],
    ("term", "num"): ["num"],
}


def _terminal(token):
    kinds = {"KEYWORD": "type", "IDENTIFIER": "id", "INTEGER": "num",
             "FLOAT": "num", "ARITH_OP": "op"}
    return kinds.get(token["type"], token["value"])


def _declarations(tokens):
    """Split a syntactically valid program after every ';'."""
    group = []
    for token in tokens:
        group.append(token)
        if token["value"] == ";":
            yield group
            group = []


def first_follow():
    return [
        {"name": "decl", "first": "type", "follow": "$"},
        {"name": "expr", "first": "id, num", "follow": ";"},
        {"name": "rest", "first": "op, ε", "follow": ";"},
        {"name": "term", "first": "id, num", "follow": "op, ;"},
    ]


def ll1_table():
    rows = [{"name": n, "cells": [
        f"{n} → {' '.join(LL1[n, t])}" if (n, t) in LL1 else "" for t in TERMINALS
    ]} for n in NONTERMINALS]
    return {"terminals": TERMINALS, "rows": rows}


def ll1_trace(tokens):
    """One table-driven parse per declaration."""
    traces = []
    for group in _declarations(tokens):
        stack = ["$", "decl"]
        remaining = group + [{"type": "END", "value": "$"}]
        rows = []
        while stack:
            top, look = stack[-1], _terminal(remaining[0])
            row = [" ".join(stack), " ".join(t["value"] for t in remaining)]
            if top == look == "$":
                rows.append(row + ["ACCEPT"])
                stack.pop()
            elif top == look:
                rows.append(row + [f"Match {remaining.pop(0)['value']}"])
                stack.pop()
            elif (top, look) in LL1:
                body = LL1[top, look]
                rows.append(row + [f"{top} → {' '.join(body)}"])
                stack.pop()
                stack.extend(s for s in reversed(body) if s != EPS)
            else:
                rows.append(row + ["ERROR"])
                break
        traces.append(rows)
    return traces


def shift_reduce_trace(tokens):
    """Bottom-up parse of each expression with E -> E op T | T, T -> id | num."""
    traces = []
    for group in _declarations(tokens):
        remaining = group[3:-1] + [{"type": "END", "value": "$"}]
        stack, shown, rows = [], [], []   # stack: grammar symbols; shown: text

        def record(action):
            rows.append([" ".join(["$"] + shown),
                         " ".join(t["value"] for t in remaining), action])

        while True:
            if stack and stack[-1] in ("id", "num"):
                record(f"Reduce T → {stack[-1]}")
                stack[-1] = shown[-1] = "T"
            elif stack[-3:] == ["E", "op", "T"]:
                record(f"Reduce E → E {shown[-2]} T")
                del stack[-2:], shown[-2:]
            elif stack == ["T"]:
                record("Reduce E → T")
                stack[0] = shown[0] = "E"
            elif len(remaining) > 1:
                token = remaining[0]
                record(f"Shift {token['value']}")
                remaining.pop(0)
                stack.append(_terminal(token))
                shown.append(token["value"])
            else:
                record("ACCEPT" if stack == ["E"] else "ERROR")
                break
        traces.append(rows)
    return traces


def generate_tac(tokens):
    """Generate TAC with standard precedence (* and / before + and -)."""
    code, count = [], 0
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2}

    def emit(values, operators):
        nonlocal count
        right = values.pop()
        left = values.pop()
        operator = operators.pop()
        count += 1
        target = f"$t{count}"  # Prefix prevents clashes with user identifiers.
        code.append({"target": target, "left": left, "op": operator, "right": right})
        values.append(target)

    for group in _declarations(tokens):
        name, body = group[1]["value"], group[3:-1]
        values, operators = [], []

        for token in body:
            value = token["value"]
            if token["type"] in ("IDENTIFIER", "INTEGER", "FLOAT"):
                values.append(value)
            elif token["type"] == "ARITH_OP":
                while (operators and
                       precedence[operators[-1]] >= precedence[value]):
                    emit(values, operators)
                operators.append(value)
        
        while operators:
            emit(values, operators)

        result = values[-1]
        code.append({"target": name, "left": result, "op": None, "right": None})
    return code


def format_tac(code):
    lines = []
    for q in code:
        line = f"{q['target']} = {q['left']}"
        if q["op"]:
            line += f" {q['op']} {q['right']}"
        lines.append(line.replace("$", ""))
    return lines


def _fold(left, op, right):
    """Return the constant result as text, or None if it cannot be folded."""
    number = r"-?\d+(\.\d+)?"
    if not (re.fullmatch(number, left) and re.fullmatch(number, right)):
        return None
    try:
        a, b = (float(x) if "." in x else int(x) for x in (left, right))
        if op == "/":
            if b == 0:
                return None
            if isinstance(a, int) and isinstance(b, int):   # C-style truncation
                q = abs(a) // abs(b)
                return str(q if (a < 0) == (b < 0) else -q)
            value = a / b
        else:
            value = a + b if op == "+" else a - b if op == "-" else a * b
        text = str(value)
        return text if re.fullmatch(number, text) else None
    except (ValueError, OverflowError):
        return None


def optimize_tac(code):
    known, result = {}, []
    for q in code:
        q = dict(q)
        q["left"] = known.get(q["left"], q["left"])
        if q["op"]:
            q["right"] = known.get(q["right"], q["right"])
            value = _fold(q["left"], q["op"], q["right"])
            if value is not None:
                known[q["target"]] = value
                if q["target"].startswith("$"):
                    continue
                q.update(left=value, op=None, right=None)
        result.append(q)
    return result


def generate_target(code):
    names = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV"}
    lines = []
    for q in code:
        lines.append(f"LOAD R1, {q['left']}")
        if q["op"]:
            lines.append(f"{names[q['op']]} R1, {q['right']}")
        lines.append(f"STORE R1, {q['target']}")
    return [line.replace("$", "") for line in lines]
