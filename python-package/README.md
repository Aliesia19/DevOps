# Hello IndependentWork4

A simple Python package created as part of the IndependentWork4 project. It provides a function for displaying a greeting message.

## Features

- Provides a simple `hello()` function.
- Lightweight package with no external runtime dependencies.
- Built using Python packaging standards and setuptools.

## Requirements

- Python 3.10 or newer.
- pip.

## Installation

Install the package using pip:

```bash
pip install hello-independentwork4
```

## Usage

Import the `hello()` function and call it:

```python
from hello_package import hello

print(hello())
```

Expected output:

```text
Hello from IndependentWork4!
```

## Package Structure

```text
hello-independentwork4/
├── pyproject.toml
├── README.md
├── CHANGELOG.md
└── src/
    └── hello_package/
        ├── __init__.py
        └── greetings.py
```

## Version

Current version: **0.1.0**

See [CHANGELOG.md](CHANGELOG.md) for the project history.

## License

This project was created for educational purposes as part of the IndependentWork4 assignment.