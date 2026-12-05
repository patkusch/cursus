# Working in cursus

Write the process down. Get the Visio flow chart. See the sentence behind every box.

## Run the tests

You need Python 3.11 or newer.

```bash
pip install -e ".[dev]"
python -m pytest -q
```

Every test should pass before you start and after you finish.

## Where things are

- `cursus/`: the code (the package)
- `tests/`: the tests
- `examples/`: worked examples
- `bench/`: the reference processes and the scoreboard

## Before you commit

- Make sure the tests pass.
- Put changes people will notice in `CHANGELOG.md`.
- Do not put real passwords, keys or private data in test files or examples. Use made-up ones.
