import json
import urllib.request
from dataclasses import dataclass

class RuntimeErrorMB(Exception): pass
class ReturnSignal(Exception):
    def __init__(self,value): self.value=value

@dataclass
class Function:
    params: list
    body: list
    closure: object

class Interpreter:
    def __init__(self, output=print, input_fn=input, max_steps=100000):
        self.output=output; self.input_fn=input_fn; self.max_steps=max_steps; self.steps=0
        self.globals={}
        self._builtins()

    def _builtins(self):
        self.globals.update({
            "say":lambda *xs:self.output(" ".join(map(str,xs))),
            "print":lambda *xs:self.output(" ".join(map(str,xs))),
            "input":lambda prompt="":self.input_fn(str(prompt)),
            "len":len,"str":str,"int":int,"number":float,"type":lambda x:type(x).__name__,
            "push":self._push,"ask_ai":self.ask_ai,
        })
    @staticmethod
    def _push(items,value): items.append(value); return items
    def ask_ai(self,prompt,model="qwen2.5:0.5b",host="http://localhost:11434"):
        """Optional local Ollama integration."""
        data=json.dumps({"model":str(model),"prompt":str(prompt),"stream":False}).encode()
        req=urllib.request.Request(str(host).rstrip("/")+"/api/generate",data=data,headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=120) as response:
                return json.loads(response.read().decode()).get("response","")
        except Exception as exc:
            raise RuntimeErrorMB(f"Local AI request failed: {exc}") from exc
    def tick(self):
        self.steps+=1
        if self.steps>self.max_steps: raise RuntimeErrorMB("Execution step limit reached (possible infinite loop)")
    def run(self,program):
        try: self.execute_block(program.values[0],self.globals)
        except ReturnSignal: raise RuntimeErrorMB("return used outside a function")
    def execute_block(self,statements,env):
        for stmt in statements:
            self.tick(); self.execute(stmt,env)
    def execute(self,node,env):
        k,v=node.kind,node.values
        if k=="let": env[v[0]]=self.evaluate(v[1],env)
        elif k=="assign":
            target=self.find_env(env,v[0])
            if target is None: raise RuntimeErrorMB(f"Undefined variable '{v[0]}'")
            target[v[0]]=self.evaluate(v[1],env)
        elif k=="expression": self.evaluate(v[0],env)
        elif k=="if":
            branch=v[1] if self.evaluate(v[0],env) else v[2]
            if branch is not None: self.execute_block(branch,dict(env))
        elif k=="while":
            while self.evaluate(v[0],env):
                self.tick(); self.execute_block(v[1],env)
        elif k=="fn": env[v[0]]=Function(v[1],v[2],env)
        elif k=="return": raise ReturnSignal(None if v[0] is None else self.evaluate(v[0],env))
        else: raise RuntimeErrorMB(f"Unknown statement: {k}")
    @staticmethod
    def find_env(env,name):
        if name in env: return env
        parent=env.get("__parent__")
        return Interpreter.find_env(parent,name) if isinstance(parent,dict) else None
    def evaluate(self,node,env):
        k,v=node.kind,node.values
        if k=="literal": return v[0]
        if k=="variable":
            target=self.find_env(env,v[0])
            if target is None: raise RuntimeErrorMB(f"Undefined variable '{v[0]}'")
            return target[v[0]]
        if k=="list": return [self.evaluate(x,env) for x in v[0]]
        if k=="index":
            try: return self.evaluate(v[0],env)[self.evaluate(v[1],env)]
            except (IndexError,KeyError,TypeError) as exc: raise RuntimeErrorMB(f"Invalid index: {exc}") from exc
        if k=="unary":
            x=self.evaluate(v[1],env)
            return -x if v[0]=="-" else not x
        if k=="binary":
            op,a,b=v; left=self.evaluate(a,env)
            if op in ("and","&&") and not left: return left
            if op in ("or","||") and left: return left
            right=self.evaluate(b,env)
            operations={
                "+":lambda:left+right,"-":lambda:left-right,"*":lambda:left*right,
                "/":lambda:left/right,"%":lambda:left%right,"==":lambda:left==right,
                "!=":lambda:left!=right,"<":lambda:left<right,"<=":lambda:left<=right,
                ">":lambda:left>right,">=":lambda:left>=right,
                "and":lambda:bool(left and right),"&&":lambda:bool(left and right),
                "or":lambda:bool(left or right),"||":lambda:bool(left or right),
            }
            try: return operations[op]()
            except ZeroDivisionError as exc: raise RuntimeErrorMB("Division by zero") from exc
            except (TypeError,KeyError) as exc: raise RuntimeErrorMB(f"Invalid operation {op!r}: {exc}") from exc
        if k=="call":
            callee=self.evaluate(v[0],env); args=[self.evaluate(x,env) for x in v[1]]
            if isinstance(callee,Function):
                if len(args)!=len(callee.params): raise RuntimeErrorMB(f"Function expects {len(callee.params)} arguments, got {len(args)}")
                local={"__parent__":callee.closure}
                local.update(zip(callee.params,args))
                try: self.execute_block(callee.body,local)
                except ReturnSignal as result: return result.value
                return None
            if callable(callee):
                try: return callee(*args)
                except RuntimeErrorMB: raise
                except Exception as exc: raise RuntimeErrorMB(str(exc)) from exc
            raise RuntimeErrorMB("Value is not callable")
        raise RuntimeErrorMB(f"Unknown expression: {k}")
