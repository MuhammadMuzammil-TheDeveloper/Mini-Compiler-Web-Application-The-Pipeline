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

    def match(self, token_type, expected=None):
        token = self.current_token()
        if token is not None and token["type"] == token_type:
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
        self.match("SEPARATOR", "';'")

    def parse_expression(self):
        self.parse_term()
        while self.current_token() is not None:
            token = self.current_token()
            if token["type"] == "ARITH_OP" and token["value"] in ("+", "-"):
                self.current += 1
                self.parse_term()
            else:
                break

    def parse_term(self):
        self.parse_factor()
        while self.current_token() is not None:
            token = self.current_token()
            if token["type"] == "ARITH_OP" and token["value"] in ("*", "/"):
                self.current += 1
                self.parse_factor()
            else:
                break

    def parse_factor(self):
        token = self.current_token()
        if token is None:
            self.error("an identifier, integer, float, or '('")
        if token["type"] in ("IDENTIFIER", "INTEGER", "FLOAT"):
            self.current += 1
            return
        if token["type"] == "SEPARATOR" and token["value"] == "(":
            self.current += 1
            self.parse_expression()
            self.match("SEPARATOR", "')'")
            return
        self.error("an identifier, integer, float, or '('")


def parse(tokens):
    """Return a syntax verdict dictionary instead of raising into Flask."""
    try:
        Parser(tokens).parse_program()
        return {"success": True, "message": "Declaration is syntactically CORRECT."}
    except SyntaxError as exc:
        return {"success": False, "message": str(exc)}
