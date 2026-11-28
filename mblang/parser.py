from dataclasses import dataclass
from .lexer import tokenize

@dataclass
class Node:
    kind: str
    values: tuple = ()

class ParseError(Exception):
    pass

_PRECEDENCE = {"or":1,"||":1,"and":2,"&&":2,"==":3,"!=":3,"<":4,"<=":4,">":4,">=":4,"+":5,"-":5,"*":6,"/":6,"%":6}

class Parser:
    def __init__(self, source):
        self.tokens = tokenize(source); self.i = 0

    def peek(self): return self.tokens[self.i]
    def take(self):
        t = self.peek(); self.i += 1; return t
    def is_value(self, value): return self.peek().value == value
    def match_kind(self, *kinds):
        if self.peek().kind in kinds: return self.take()
        return None
    def match_value(self, value):
        if self.is_value(value): return self.take()
        return None
    def expect_kind(self, kind):
        t = self.match_kind(kind)
        if not t: raise ParseError(f"Expected {kind}, got {self.peek().kind} at line {self.peek().line}")
        return t
    def expect_value(self, value):
        t = self.match_value(value)
        if not t: raise ParseError(f"Expected {value!r} at line {self.peek().line}")
        return t
    def separators(self):
        while self.match_kind("NEWLINE") or self.match_value(";"): pass

    def parse(self):
        body=[]; self.separators()
        while self.peek().kind != "EOF":
            body.append(self.statement()); self.separators()
        return Node("program",(body,))

    def statement(self):
        if self.match_kind("LET"):
            name=self.expect_kind("IDENT").value; self.expect_value("=")
            return Node("let",(name,self.expression()))
        if self.match_kind("IF"):
            cond=self.expression(); yes=self.block(); self.separators()
            no=self.block() if self.match_kind("ELSE") else None
            return Node("if",(cond,yes,no))
        if self.match_kind("WHILE"):
            return Node("while",(self.expression(),self.block()))
        if self.match_kind("FN"):
            name=self.expect_kind("IDENT").value; self.expect_value("("); params=[]
            if not self.is_value(")"):
                params.append(self.expect_kind("IDENT").value)
                while self.match_value(","): params.append(self.expect_kind("IDENT").value)
            self.expect_value(")")
            return Node("fn",(name,params,self.block()))
        if self.match_kind("RETURN"):
            value=None if self.peek().kind in ("NEWLINE","EOF") or self.is_value("}") else self.expression()
            return Node("return",(value,))
        expr=self.expression()
        if self.match_value("="):
            if expr.kind != "variable": raise ParseError("Assignment target must be a variable")
            return Node("assign",(expr.values[0],self.expression()))
        return Node("expression",(expr,))

    def block(self):
        self.expect_value("{"); self.separators(); body=[]
        while not self.is_value("}") and self.peek().kind != "EOF":
            body.append(self.statement()); self.separators()
        self.expect_value("}")
        return body

    def expression(self, min_prec=0):
        t=self.take()
        if t.kind in ("NUMBER","STRING"): left=Node("literal",(t.value,))
        elif t.kind in ("TRUE","FALSE","NULL"):
            left=Node("literal",({"TRUE":True,"FALSE":False,"NULL":None}[t.kind],))
        elif t.kind=="IDENT": left=Node("variable",(t.value,))
        elif t.value in ("-","!","not"): left=Node("unary",(t.value,self.expression(7)))
        elif t.value=="(":
            left=self.expression(); self.expect_value(")")
        elif t.value=="[":
            items=[]
            if not self.is_value("]"):
                items.append(self.expression())
                while self.match_value(","): items.append(self.expression())
            self.expect_value("]"); left=Node("list",(items,))
        else: raise ParseError(f"Unexpected token {t.kind} at line {t.line}")

        while True:
            if self.is_value("(") and 8 >= min_prec:
                self.take(); args=[]
                if not self.is_value(")"):
                    args.append(self.expression())
                    while self.match_value(","): args.append(self.expression())
                self.expect_value(")"); left=Node("call",(left,args)); continue
            if self.is_value("[") and 8 >= min_prec:
                self.take(); idx=self.expression(); self.expect_value("]")
                left=Node("index",(left,idx)); continue
            op=self.peek().value
            prec=_PRECEDENCE.get(op,-1)
            if self.peek().kind not in ("OP","AND","OR") or prec < min_prec: break
            self.take(); right=self.expression(prec+1)
            left=Node("binary",(op,left,right))
        return left

def parse(source): return Parser(source).parse()
