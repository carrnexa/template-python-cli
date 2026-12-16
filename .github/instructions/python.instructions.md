---
description: "Python style for CarrNexa projects: explicit control flow with guard clauses, named intermediates, explicit state checks, typed Google-style docstrings, and concept-based layout. Use when writing or editing Python code."
applyTo: "**/*.py"
---
# Python Style

## Structure

- Typer commands exit with a member of `ExitCode` rather than a bare integer.
- Modules under `src/` start with `from __future__ import annotations`.
- Define helpers before the code that uses them so a file reads top-down.
- End each module with `__all__`, listing only the names meant to be imported by other modules, and order it by where each name is defined in the file rather than alphabetically. Leave out entry points and internal helpers such as `main`.

## Control Flow

Code should read top to bottom and state exactly what it does.

- Use guard clauses and early returns for invalid or no-op cases instead of nesting the main path inside `if`/`else`. Give each guard its own check.
- Do not use conditional expressions (`a if condition else b`) or `x or default` fallbacks. Assign the default first, then override it in an explicit `if`.
- Check state explicitly: compare lengths (`len(items) == 0`) and identity (`value is None`) instead of relying on truthiness.
- Declare a variable before the `with`, `if`, `for`, or `try` block that assigns it when it is used after the block, with a neutral initial value and a type annotation where needed.
- Avoid nested calls inside arguments or `return`. Give intermediate results descriptive names on their own lines. A single call with simple arguments is fine inline.
- Prefer a plain `for` loop over comprehensions with nested loops, conditions, or tuple unpacking.

## Layout

- Use blank lines to group statements that belong to the same concept. This is a judgment call, not a fixed rule. Small, simple functions can stay dense. In longer functions, end a group after a finished block (`for`, `with`, or an `if` body) before the next statement, and keep an assignment next to the guard that checks it. When a longer group needs internal structure but still belongs together, label its sub-steps with short comments instead of splitting it apart.
- Separate the final `return` from the code before it with a blank line, unless it returns a variable created on the line directly above.

## Documentation

- Public functions and classes use Google-style docstrings with typed arguments, such as `name (str): The name of the branch.`, plus `Returns:` and `Raises:` sections where they apply.
- Docstrings describe contracts and behavior, not implementation steps.
- Inline comments explain why, not what. Single-sentence comments start with a capital letter and have no trailing period.

## Testing

- Tests live under `tests/`, mirroring the layout of the code they cover, and run with pytest.
- Name tests after the behavior they verify, such as `test_example_command_fails_with_fail_flags`.
- Test behavior and edge cases rather than restating the implementation. Use `pytest.mark.parametrize` for the same check across several inputs.
