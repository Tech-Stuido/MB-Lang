# MB Lang

**MB Lang is an experimental universal programming language.** The goal is one general-purpose language for scripting, automation, web services, desktop software, games, data tools, AI, and robotics.

The first implementation is a Python-based interpreter. Python is the implementation language, not the language users write: MB Lang programs use the `.mb` extension. The language specification is intended to remain independent of this first runtime.

> **Status:** early development (0.1 foundation), not yet a production-ready universal compiler.

## Quick start

Requires Python 3.10 or newer. The interpreter has no third-party runtime dependencies.

```bash
python -m mblang examples/hello.mb
python -m mblang examples/basics.mb
python -m unittest discover -s tests -v
```

Install the CLI in your active Python environment:

```bash
python -m pip install -e .
mb examples/hello.mb
```

## Example

```mb
let language = "MB Lang"
say("Hello from", language)

fn square(value) {
    return value * value
}

say(square(12))

let count = 1
while count <= 3 {
    say("Round", count)
    count = count + 1
}
```

## Universal language goals

- General-purpose programming; AI is a capability, not the whole language.
- Readable, consistent syntax and useful errors.
- Portable language specification independent of Python implementation details.
- Standard library for files, networking, data, processes, and testing.
- Package ecosystem and developer tools.
- Libraries for web, desktop, games, data science, AI, and robotics.
- Future runtime/compiler targets for performance and deployment.

## Roadmap

1. **0.1 — Core language:** lexer, parser, interpreter, values, variables, expressions, control flow, functions, CLI, and tests.
2. **0.2 — Language completeness:** lexical scopes, dictionaries, richer loops, modules, imports, exceptions, and stable specification.
3. **0.3 — Standard library:** files, paths, JSON, networking, dates, processes, and testing.
4. **0.4 — Developer tools:** formatter, language server, debugger, package manager, and editor support.
5. **0.5 — Domain libraries:** web, desktop, games, data, AI, and robotics.
6. **1.0 — Stable release:** compatibility guarantees, documentation, packaging, and supported runtime targets.

See [the language specification](docs/LANGUAGE_SPEC.md), [the roadmap](ROADMAP.md), and [contributing](CONTRIBUTING.md).

## Project structure

```text
mblang/       Lexer, parser, runtime, and CLI
examples/     Example .mb programs
tests/        Automated tests
docs/         Language design
```

## License

MIT. See [LICENSE](LICENSE).
