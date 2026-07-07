# Contributing to GeoAccuracy

First off, thank you for considering contributing to **GeoAccuracy**! Below are guidelines to make contributing simple and effective.

---

## 🎨 Code Style

We follow Python **PEP 8** style guidelines:
- **Max Line Length**: Limit all lines to a maximum of 100 characters (ideally 88/100).
- **Indentation**: Use 4 spaces for indentation (no tabs).
- **Spacing**: Use exactly 2 blank lines before top-level functions and classes, and 1 blank line between methods inside classes.
- **Imports**: Group imports (standard library, third-party libraries, local module imports). Avoid wildcard imports (`from module import *`).

Before submitting a pull request, run the style linter check from the workspace root:
```bash
flake8 --config=GeoQA/setup.cfg GeoAccuracy/
```

---

## 🧪 Testing Guidelines

Ensure all tests pass before proposing updates:
```bash
python GeoAccuracy/tests/run_tests.py
```

* **Unit Tests**: Add tests inside `GeoAccuracy/tests/test_accuracy.py` for any new mathematical or validation functions.
* **Doctests**: Keep doctests in `error_matrix.py` clean, conforming to NumPy output formatting.
