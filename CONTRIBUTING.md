# Contributing to MB Lang

Thanks for helping build MB Lang.

## Development setup

- Python 3.10+
- Clone the repository.
- Run tests: `python -m unittest discover -s tests -v`.
- Run the example: `python -m mblang examples/hello.mb`.

## Design principles

1. Keep MB Lang general-purpose. AI is a library/domain, not the entire language.
2. Keep syntax consistent and document every syntax change.
3. Add tests for new syntax and runtime behavior.
4. Avoid silently breaking existing `.mb` programs.
5. Keep the language specification independent from Python implementation details.

For substantial changes, open an issue describing the problem and proposed design first.
