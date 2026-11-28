from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Token:
    kind: str
    value: object
    line: int
    column: int

class LexError(Exception):
    pass

_PATTERN = re.compile(r"""(?P<SPACE>[ \t\r]+)|(?P<NEWLINE>\n)|(?P<COMMENT>\#.*)|(?P<NUMBER>\d+(?:\.\d+)?)|(?P<STRING>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<OP>==|!=|<=|>=|&&|\|\||[+*/%<>=!-])|(?P<PUNCT>[(){}\[\],;])|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)""")
_KEYWORDS = {"let", "if", "else", "while", "fn", "return", "true", "false", "null", "and", "or", "not"}

def tokenize(source):
    out, pos, line, col = [], 0, 1, 1
    while pos < len(source):
        match = _PATTERN.match(source, pos)
        if not match:
            raise LexError(f"Unexpected character {source[pos]!r} at line {line}, column {col}")
        kind, raw = match.lastgroup, match.group()
        if kind == "NEWLINE":
            out.append(Token(kind, raw, line, col))
            line, col = line + 1, 1
        else:
            if kind not in ("SPACE", "COMMENT"):
                if kind == "NUMBER":
                    value = float(raw) if "." in raw else int(raw)
                elif kind == "STRING":
                    import ast
                    value = ast.literal_eval(raw)
                else:
                    value = raw
                if kind == "IDENT" and raw in _KEYWORDS:
                    kind = raw.upper()
                out.append(Token(kind, value, line, col))
            col += len(raw)
        pos = match.end()
    out.append(Token("EOF", None, line, col))
    return out
