#!/usr/bin/env python3
"""Map Lean source text into the detector candidate format.

Takes a Lean source file (def and theorem declarations) plus a context
dict, and produces a detector candidate dict plus a mapping report.

What comes from the source, parsed, never guessed:
  - the answer term, from the answer def body, as a term tree
  - every local helper def body, as term trees (the detector unfolds them)
  - sorry and admit flags, from a token scan of the whole source
  - proof_uses_answer, whether the answer def name appears in any
    theorem proof
  - source_target_const, the const names in the theorem conclusion
    other than the answer def name, for the report only

What comes from the context, because source text alone does not carry
it without a real elaborator:
  - problem class, target symbol, ground set, feasible set,
    constraint predicates, statements, hypotheses, axioms, definition

Supported Lean term grammar (anything else is unmapped, never dropped):
  - numerals, variables, constants, dotted names
  - application by juxtaposition, parentheses, unary minus on numerals
    (folds to a negative numeral, so (-1)^n matches the detector)
  - + - * / ^, with ^ right-associative
  - Real.log, Real.exp, Finset.card, x.card, s.powerset, s.filter p,
    Finset.univ with a type ascription, (e : T) ascriptions
  - Finset sum notation: sum x in s, body and sum x with membership in s, body
  - if c then a else b, fun x => body, |e| as card
  - = and ~[atTop] in conclusions
  - def and theorem declarations with binders (x : T), (x y : T),
    {x : T}, [x : T], and bare names

A def whose body uses a construct outside this grammar, a def with a
tactic body (by ...), or a def with no parseable body is recorded as
unmapped with a reason. When the answer def itself, or any helper the
answer transitively refers to, is unmapped, the mapping reports
mapped False. The submitter blocks that submission with
MAPPING_INCOMPLETE. Unreferenced unmapped defs are noted, not blocking.

Stdlib only. No network, no subprocess, no file reads beyond the
source string passed in. This module never executes Lean code.
"""

import re

KEYWORDS = {
    "def", "theorem", "noncomputable", "private", "protected",
    "if", "then", "else", "fun", "sorry", "admit", "by", "in",
    "let", "where", "match", "do",
}


class MappingError(Exception):
    """Raised when a term or declaration cannot be mapped."""


class Token:
    def __init__(self, kind, value):
        self.kind = kind  # IDENT, NUM, SYM, KW
        self.value = value

    def __repr__(self):
        return "Token(%s, %r)" % (self.kind, self.value)


def tokenize(source):
    """Tokenize Lean source. Comments are skipped."""
    tokens = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch.isspace():
            i += 1
            continue
        if source.startswith("--", i):
            end = source.find("\n", i)
            i = n if end == -1 else end + 1
            continue
        if source.startswith("/-", i):
            end = source.find("-/", i + 2)
            if end == -1:
                raise MappingError("unterminated block comment")
            i = end + 2
            continue
        if ch.isdigit():
            j = i
            while j < n and (source[j].isdigit() or source[j] == "."):
                j += 1
            text = source[i:j]
            try:
                value = float(text) if "." in text else int(text)
            except ValueError:
                raise MappingError("bad number %r" % text)
            tokens.append(Token("NUM", value))
            i = j
            continue
        if ch.isalpha() or ch == "_" or ord(ch) > 127:
            j = i
            while j < n and (source[j].isalnum() or source[j] in "_'."
                             or ord(source[j]) > 127):
                j += 1
            text = source[i:j]
            kind = "KW" if text in KEYWORDS else "IDENT"
            tokens.append(Token(kind, text))
            i = j
            continue
        matched = None
        for sym in (":=", "=>", "\u2211", "\u2208"):
            if source.startswith(sym, i):
                matched = sym
                break
        if matched is None:
            if ch in "|(){}[]+-*/^=, :.<>~":
                matched = ch
            else:
                raise MappingError("unexpected character %r" % ch)
        tokens.append(Token("SYM", matched))
        i += len(matched)
    return tokens


def type_label(type_tokens):
    """Render a parsed type token span as a detector type label.

    Finset (Fin n) becomes "Fin n". Nat and the natural-number symbol
    become "Nat". Real and the real symbol become "R". Anything else
    is joined with spaces. Unknown types become "unknown".
    """
    if not type_tokens:
        return "unknown"
    words = [str(t.value) for t in type_tokens]
    text = " ".join(words)
    text = text.replace("( ", "(").replace(" )", ")")
    if text in ("\u2115", "Nat"):
        return "Nat"
    if text in ("\u211d", "Real"):
        return "R"
    if text in ("Type", "Sort"):
        return "Type"
    match = re.match(r"^Finset \((.+)\)$", text)
    if match:
        return match.group(1)
    match = re.match(r"^Finset (.+)$", text)
    if match:
        return match.group(1)
    return text


class Parser:
    """Recursive-descent parser over tokens, for one expression."""

    def __init__(self, tokens, bound):
        self.tokens = tokens
        self.pos = 0
        self.bound = set(bound)

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def next(self):
        token = self.peek()
        self.pos += 1
        return token

    def expect(self, value):
        token = self.next()
        if token is None or token.value != value:
            raise MappingError("expected %r, got %r" % (
                value, None if token is None else token.value))
        return token

    def at(self, value):
        token = self.peek()
        return token is not None and token.value == value

    def parse_expr(self):
        """Lowest precedence: = and ~[atTop]."""
        left = self.parse_add()
        while True:
            if self.at("="):
                self.next()
                right = self.parse_add()
                left = {"op": "eq", "a": left, "b": right}
            elif self.at("~"):
                self.next()
                self.expect("[")
                self.next()
                self.expect("]")
                right = self.parse_add()
                left = {"op": "asymptotic", "a": left, "b": right}
            else:
                return left

    def parse_add(self):
        left = self.parse_mul()
        while self.at("+") or self.at("-"):
            op = self.next().value
            right = self.parse_mul()
            left = {"op": "add" if op == "+" else "sub", "a": left, "b": right}
        return left

    def parse_mul(self):
        left = self.parse_pow()
        while self.at("*") or self.at("/"):
            op = self.next().value
            right = self.parse_pow()
            left = {"op": "mul" if op == "*" else "div", "a": left, "b": right}
        return left

    def parse_pow(self):
        base = self.parse_unary()
        if self.at("^"):
            self.next()
            exp = self.parse_pow()
            return {"op": "pow", "base": base, "exp": exp}
        return base

    def parse_unary(self):
        if self.at("-"):
            self.next()
            operand = self.parse_unary()
            if isinstance(operand, dict) and operand.get("op") == "num":
                return {"op": "num", "value": -operand["value"]}
            return {"op": "neg", "arg": operand}
        return self.parse_app()

    def _starts_atom(self, token):
        if token is None:
            return False
        if token.kind in ("NUM", "IDENT"):
            return True
        return token.value in ("(", "\u2211", "if", "fun", "|")

    def parse_app(self):
        head = self.parse_primary()
        args = []
        while self._starts_atom(self.peek()):
            args.append(self.parse_primary())
        if not args:
            return head
        node = {"op": "app", "fn": head, "args": args}
        return _postprocess_app(node)

    def parse_primary(self):
        token = self.next()
        if token is None:
            raise MappingError("unexpected end of term")
        if token.kind == "NUM":
            return {"op": "num", "value": token.value}
        if token.value == "(":
            inner = self.parse_expr()
            if self.at(":"):
                self.next()
                type_tokens = self._read_type_tokens()
                label = type_label(type_tokens)
                if isinstance(inner, dict) and inner.get("op") == "univ":
                    inner = dict(inner)
                    inner["type"] = label
            self.expect(")")
            return self._field_access(inner)
        if token.value == "|":
            inner = self.parse_expr()
            self.expect("|")
            return {"op": "card", "set": inner}
        if token.value == "\u2211":
            return self._parse_sum()
        if token.value == "if":
            return self._parse_ite()
        if token.value == "fun":
            return self._parse_lam()
        if token.kind == "IDENT":
            return self._ident_node(token.value)
        raise MappingError("unexpected token %r" % (token.value,))

    def _read_type_tokens(self):
        """Read tokens up to the matching close paren, at depth 0."""
        collected = []
        depth = 0
        while True:
            token = self.next()
            if token is None:
                raise MappingError("unterminated type ascription")
            if token.value == "(":
                depth += 1
            elif token.value == ")":
                if depth == 0:
                    self.pos -= 1
                    return collected
                depth -= 1
            collected.append(token)

    def _field_access(self, node):
        while self.at("."):
            self.next()
            field = self.next()
            if field is None or field.kind != "IDENT":
                raise MappingError("expected field name after '.'")
            # The tokenizer glues dotted chains, so one field token
            # can hold several parts, as in .powerset.filter.
            for part in field.value.split("."):
                if part == "card":
                    node = {"op": "card", "set": node}
                elif part == "powerset":
                    node = {"op": "powerset", "set": node}
                elif part == "filter":
                    pred = self.parse_primary()
                    node = {"op": "filter", "set": node, "pred": pred}
                else:
                    raise MappingError(
                        "unsupported field access .%s" % part)
        return node

    def _ident_node(self, name):
        # Fold a dotted chain left to right. A known field suffix
        # folds onto the base; anything else is a plain dotted const.
        if "." in name:
            parts = name.split(".")
            if parts[-1] == "card" and len(parts) >= 2:
                return {"op": "card",
                        "set": self._ident_node(".".join(parts[:-1]))}
            if parts[-1] == "powerset" and len(parts) >= 2:
                return {"op": "powerset",
                        "set": self._ident_node(".".join(parts[:-1]))}
            if parts[-1] == "filter":
                raise MappingError(
                    "bare .filter needs a predicate argument")
            if name == "Finset.univ":
                return {"op": "univ", "type": "unknown"}
            return {"op": "const", "name": name}
        return self._name_node(name)

    def _name_node(self, name):
        if name in self.bound:
            return {"op": "var", "name": name}
        return {"op": "const", "name": name}

    def _parse_sum(self):
        var_token = self.next()
        if var_token is None or var_token.kind != "IDENT":
            raise MappingError("expected a bound variable after sum")
        var = var_token.value
        if self.at("\u2208"):
            self.next()
        elif self.at("in"):
            self.next()
        else:
            raise MappingError("expected membership after sum binder")
        set_tokens = []
        depth = 0
        while True:
            token = self.next()
            if token is None:
                raise MappingError("unterminated sum set")
            if token.value in ("(", "{", "["):
                depth += 1
            elif token.value in (")", "}", "]"):
                depth -= 1
            elif token.value == "," and depth == 0:
                break
            set_tokens.append(token)
        set_parser = Parser(set_tokens, self.bound)
        set_node = set_parser.parse_expr()
        if set_parser.pos != len(set_tokens):
            raise MappingError("trailing tokens in sum set")
        body_parser = Parser(self.tokens[self.pos:], self.bound | {var})
        body = body_parser.parse_expr()
        self.pos += body_parser.pos
        return {"op": "sum", "var": var, "set": set_node, "body": body}

    def _parse_ite(self):
        cond_tokens = []
        depth = 0
        while True:
            token = self.next()
            if token is None:
                raise MappingError("unterminated if condition")
            if token.value == "then" and depth == 0:
                break
            if token.value in ("(", "{", "["):
                depth += 1
            elif token.value in (")", "}", "]"):
                depth -= 1
            cond_tokens.append(token)
        cond_parser = Parser(cond_tokens, self.bound)
        cond = cond_parser.parse_expr()
        then_branch = self.parse_expr()
        self.expect("else")
        else_branch = self.parse_expr()
        return {"op": "ite", "cond": cond, "then": then_branch,
                "else": else_branch}

    def _parse_lam(self):
        var_token = self.next()
        if var_token is None or var_token.kind != "IDENT":
            raise MappingError("expected a bound variable after fun")
        self.expect("=>")
        body_parser = Parser(self.tokens[self.pos:],
                             self.bound | {var_token.value})
        body = body_parser.parse_expr()
        self.pos += body_parser.pos
        return {"op": "lam", "var": var_token.value, "body": body}


def _postprocess_app(node):
    """Rewrite known dotted applications into detector ops."""
    fn = node.get("fn")
    args = node.get("args") or []
    if isinstance(fn, dict) and fn.get("op") == "const" and len(args) == 1:
        name = fn.get("name")
        if name == "Real.log":
            return {"op": "log", "arg": args[0]}
        if name == "Real.exp":
            return {"op": "exp", "arg": args[0]}
        if name == "Finset.card":
            return {"op": "card", "set": args[0]}
    return node


def _normalize_ops(node):
    """Map parser-only ops onto detector ops.

    The parser emits "sub" for subtraction; the detector schema has no
    sub op, so a - b becomes a + (-b). This keeps term equality with
    the Job 2 candidate format.
    """
    if isinstance(node, dict):
        if node.get("op") == "sub":
            return {"op": "add", "a": _normalize_ops(node["a"]),
                    "b": _negate(_normalize_ops(node["b"]))}
        return {k: _normalize_ops(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_normalize_ops(item) for item in node]
    return node


def _negate(node):
    if isinstance(node, dict) and node.get("op") == "num":
        return {"op": "num", "value": -node["value"]}
    return {"op": "neg", "arg": node}


def _split_declarations(tokens):
    """Split top-level tokens into declarations.

    Returns a list of (kind, name, tokens) where kind is def or
    theorem. A declaration starts at a def or theorem keyword at
    depth 0 and runs to the next one or to end of file.
    """
    decls = []
    i = 0
    n = len(tokens)
    while i < n:
        token = tokens[i]
        if token.kind == "KW" and token.value in ("def", "theorem"):
            kind = token.value
            j = i + 1
            while j < n and tokens[j].value in ("noncomputable",):
                j += 1
            if j >= n or tokens[j].kind != "IDENT":
                raise MappingError("expected a name after %s" % kind)
            name = tokens[j].value
            start = j + 1
            depth = 0
            k = start
            while k < n:
                t = tokens[k]
                if t.value in ("(", "{", "["):
                    depth += 1
                elif t.value in (")", "}", "]"):
                    depth -= 1
                elif depth == 0 and t.kind == "KW" and t.value in (
                        "def", "theorem"):
                    break
                k += 1
            decls.append((kind, name, tokens[start:k]))
            i = k
        else:
            i += 1
    return decls


def _parse_binders(tokens, pos):
    """Parse binders starting at pos. Returns (binders, new pos).

    Each binder is (name, type label or None). Bare names have no type.
    """
    binders = []
    while pos < len(tokens):
        token = tokens[pos]
        if token.value in ("(", "{", "["):
            close = {"(": ")", "{": "}", "[": "]"}[token.value]
            depth = 0
            j = pos
            inner = []
            while j < len(tokens):
                t = tokens[j]
                if t.value in ("(", "{", "["):
                    depth += 1
                elif t.value in (")", "}", "]"):
                    depth -= 1
                    if depth == 0:
                        break
                inner.append(t)
                j += 1
            if j >= len(tokens):
                raise MappingError("unterminated binder")
            names = []
            type_tokens = []
            seen_colon = False
            for t in inner[1:]:
                if t.value == ":" and not seen_colon:
                    seen_colon = True
                    continue
                if seen_colon:
                    type_tokens.append(t)
                elif t.kind == "IDENT":
                    names.append(t.value)
            label = type_label(type_tokens) if seen_colon else None
            for name in names:
                binders.append((name, label))
            pos = j + 1
        elif token.kind == "IDENT":
            binders.append((token.value, None))
            pos += 1
        else:
            break
    return binders, pos


def _find_assign(tokens):
    """Find the := that separates signature from body, at depth 0."""
    depth = 0
    for i, token in enumerate(tokens):
        if token.value in ("(", "{", "["):
            depth += 1
        elif token.value in (")", "}", "]"):
            depth -= 1
        elif token.value == ":=" and depth == 0:
            return i
    return None


def _parse_def(name, tokens):
    """Parse one def declaration. Returns (binders, type label, body)."""
    binders, pos = _parse_binders(tokens, 0)
    type_label_value = None
    if pos < len(tokens) and tokens[pos].value == ":":
        pos += 1
        type_tokens = []
        while pos < len(tokens) and tokens[pos].value != ":=":
            type_tokens.append(tokens[pos])
            pos += 1
        type_label_value = type_label(type_tokens)
    assign = _find_assign(tokens)
    if assign is None:
        raise MappingError("def %s has no :=" % name)
    body_tokens = tokens[assign + 1:]
    if body_tokens and body_tokens[0].value == "by":
        raise MappingError("def %s has a tactic body" % name)
    parser = Parser(body_tokens, {b[0] for b in binders})
    body = parser.parse_expr()
    if parser.pos != len(body_tokens):
        raise MappingError("trailing tokens in def %s body" % name)
    return binders, type_label_value, _normalize_ops(body)


def _parse_theorem(name, tokens):
    """Parse one theorem declaration.

    Returns (binders, conclusion node, proof tokens).
    """
    binders, pos = _parse_binders(tokens, 0)
    if pos >= len(tokens) or tokens[pos].value != ":":
        raise MappingError("theorem %s has no statement" % name)
    assign = _find_assign(tokens)
    if assign is None:
        raise MappingError("theorem %s has no :=" % name)
    stmt_tokens = tokens[pos + 1:assign]
    parser = Parser(stmt_tokens, {b[0] for b in binders})
    conclusion = parser.parse_expr()
    if parser.pos != len(stmt_tokens):
        raise MappingError("trailing tokens in theorem %s statement" % name)
    proof_tokens = tokens[assign + 1:]
    return binders, _normalize_ops(conclusion), proof_tokens


def _walk_names(node, found):
    if isinstance(node, dict):
        if node.get("op") == "const" and "name" in node:
            found.add(node["name"])
        for value in node.values():
            _walk_names(value, found)
    elif isinstance(node, list):
        for item in node:
            _walk_names(item, found)


def _referenced_defs(answer_body, defs):
    """Names of defs the answer body refers to, transitively."""
    seen = set()
    frontier = []
    names = set()
    _walk_names(answer_body, names)
    for name in names:
        if name in defs and name not in seen:
            frontier.append(name)
    while frontier:
        name = frontier.pop()
        if name in seen:
            continue
        seen.add(name)
        names = set()
        _walk_names(defs[name], names)
        for other in names:
            if other in defs and other not in seen:
                frontier.append(other)
    return seen


def map_source(source, context):
    """Map Lean source text plus context into a detector candidate.

    context carries: class, target_symbol, ground_set, feasible_set,
    constraint_preds, source_statement, submitted_statement,
    proved_statement, hypotheses, axioms, definition, answer_def.

    Returns (candidate, mapping_report). The candidate follows the
    Job 2 detector format. The report says what came from the source,
    what came from the context, and what could not be mapped.
    """
    tokens = tokenize(source)
    token_values = [t.value for t in tokens]
    has_sorry = "sorry" in token_values
    has_admit = "admit" in token_values

    decls = _split_declarations(tokens)
    defs = {}
    defs_unmapped = []
    def_types = {}
    theorems = []
    for kind, name, body_tokens in decls:
        if kind == "def":
            try:
                _binders, type_value, body = _parse_def(name, body_tokens)
                defs[name] = body
                def_types[name] = type_value
            except MappingError as exc:
                defs_unmapped.append({"name": name, "reason": str(exc)})
        else:
            try:
                binders, conclusion, proof_tokens = _parse_theorem(
                    name, body_tokens)
                theorems.append({
                    "name": name,
                    "binders": binders,
                    "conclusion": conclusion,
                    "proof_tokens": [t.value for t in proof_tokens],
                })
            except MappingError as exc:
                defs_unmapped.append({"name": name, "reason": str(exc)})

    answer_def = context.get("answer_def")
    if answer_def is None:
        if defs:
            answer_def = sorted(defs)[0]
        else:
            raise MappingError("no def found in source and no answer_def given")

    answer_body = defs.get(answer_def)
    answer_unmapped = answer_body is None
    referenced = set()
    if answer_body is not None:
        referenced = _referenced_defs(answer_body, defs)
    unmapped_names = {entry["name"] for entry in defs_unmapped}
    blocking_unmapped = [
        name for name in ([answer_def] + sorted(referenced))
        if name in unmapped_names
    ]

    proof_uses_answer = False
    for theorem in theorems:
        if answer_def in theorem["proof_tokens"]:
            proof_uses_answer = True
            break

    source_target_consts = set()
    for theorem in theorems:
        _walk_names(theorem["conclusion"], source_target_consts)
    source_target_consts.discard(answer_def)
    for name in list(defs):
        source_target_consts.discard(name)

    candidate = {
        "id": context.get("id", "mapped"),
        "class": context.get("class"),
        "expected": context.get("expected"),
        "note": context.get("note", ""),
        "target_symbol": context.get("target_symbol"),
        "ground_set": context.get("ground_set"),
        "feasible_set": context.get("feasible_set"),
        "constraint_preds": context.get("constraint_preds") or [],
        "answer": ({"op": "def", "name": answer_def}
                   if answer_body is not None else None),
        "defs": defs,
        "source_statement": context.get("source_statement"),
        "submitted_statement": context.get("submitted_statement"),
        "proved_statement": context.get("proved_statement"),
        "hypotheses": context.get("hypotheses") or [],
        "axioms": context.get("axioms") or [],
        "sorry": has_sorry,
        "admit": has_admit,
        "proof_uses_answer": proof_uses_answer,
        "definition": context.get("definition"),
    }

    mapping = {
        "mapped": not answer_unmapped and not blocking_unmapped,
        "answer_def": answer_def,
        "answer_unmapped": answer_unmapped,
        "blocking_unmapped": blocking_unmapped,
        "defs_mapped": sorted(defs),
        "defs_unmapped": defs_unmapped,
        "def_types": def_types,
        "source_target_consts": sorted(source_target_consts),
        "from_source": ["answer", "defs", "sorry", "admit",
                        "proof_uses_answer"],
        "from_context": ["class", "target_symbol", "ground_set",
                         "feasible_set", "constraint_preds",
                         "source_statement", "submitted_statement",
                         "proved_statement", "hypotheses", "axioms",
                         "definition"],
    }
    return candidate, mapping
