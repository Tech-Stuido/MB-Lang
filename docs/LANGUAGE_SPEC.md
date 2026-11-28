# MB Lang — Language Specification (Draft 0.1)

This document describes the syntax supported by the initial interpreter. It is a draft and will evolve through documented language versions.

## Source files and comments

Source files use the `.mb` extension and UTF-8 encoding. A hash starts a comment through the end of a line.

## Values and variables

The initial interpreter supports integers, floating-point numbers, strings, booleans, null, and lists.

```mb
let title = "MB Lang"
let count = 3
let ratio = 2.5
let enabled = true
let nothing = null
let values = [1, 2, 3]
count = count + 1
```

## Expressions

Arithmetic: `+`, `-`, `*`, `/`, `%`.

Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`.

Boolean operators: `and`, `or`, `not`; symbolic forms `&&`, `||`, and `!` are also recognized.

## Conditions

```mb
if count > 3 {
    say("large")
} else {
    say("small")
}
```

## Loops

```mb
let index = 0
while index < 3 {
    say(index)
    index = index + 1
}
```

## Functions

```mb
fn multiply(a, b) {
    return a * b
}
say(multiply(6, 7))
```

## Built-ins

- `say(...values)` and `print(...values)`
- `input(prompt)`
- `len(value)`, `str(value)`, `int(value)`, `number(value)`, `type(value)`
- `push(list, value)`
- `ask_ai(prompt, model, host)`: optional local Ollama HTTP integration

## Current limitations

This is a language foundation, not a complete universal runtime. Modules, classes, dictionaries, exceptions, static typing, compiler backends, and a package manager are not implemented yet. The interpreter's execution-step limit is protection against accidental infinite loops, not a security sandbox for untrusted code.
