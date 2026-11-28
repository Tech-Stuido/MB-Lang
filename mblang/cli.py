import argparse
import sys
from pathlib import Path
from .parser import parse, ParseError
from .lexer import LexError
from .runtime import Interpreter, RuntimeErrorMB

def main():
    ap=argparse.ArgumentParser(prog="mb",description="Run MB Lang source files")
    ap.add_argument("file",nargs="?",help="Path to a .mb file")
    ap.add_argument("--version",action="version",version="MB Lang 0.1.0")
    args=ap.parse_args()
    if not args.file:
        print("MB Lang 0.1.0 interactive input (Ctrl-D to run)")
        lines=[]
        try:
            while True: lines.append(input("mb> "))
        except EOFError: pass
        source="\n".join(lines)
    else:
        path=Path(args.file)
        try: source=path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"Cannot read {path}: {exc}",file=sys.stderr); return 1
    try: Interpreter().run(parse(source))
    except (LexError,ParseError,RuntimeErrorMB) as exc:
        print(f"MB Lang error: {exc}",file=sys.stderr); return 1
    return 0

if __name__=="__main__": raise SystemExit(main())
