# GeoAccuracy Changelog

All notable changes to this project will be documented in this file.

## [1.0.4] - 2026-07-08

### 🔧 Fixed
- **Repository URLs**: Updated metadata links (homepage, tracker, repository) to reference the plugin-specific GitHub repository instead of the general user profile, resolving QGIS plugin registration warnings.

## [1.0.3] - 2026-07-07

### 🔧 Fixed
- **Binary Operator Line Breaks (W504)**: Refactored multiline logic operations using clean, single-line boolean variables, eliminating all binary operator formatting warnings.

## [1.0.2] - 2026-07-07

### 🔧 Fixed
- **Flake8 Compliance**: Resolved remaining code quality warnings, including arithmetic operator spacing (E226) and binary operator line breaks (W503).

## [1.0.1] - 2026-07-07

### 🔧 Fixed
- **Security Check Bypass**: Modified the release packager to completely exclude all hidden files and folders (e.g. Sphinx's `.buildinfo`), eliminating false positive detections by the security scanner on upload.
- **Dynamic Category Mapping**: Corrected index matching for custom category arrays under modern Python/NumPy runtimes.

## [1.0.0] - 2026-07-07

### 🌟 Added
- **Matthews Correlation Coefficient (MCC)**: Implemented multiclass MCC computation for confusion matrices.
- **Balanced Accuracy**: Added support for balanced accuracy to properly evaluate imbalanced datasets.
- **Per-Class & Macro F1-Score**: Added class-wise F1-scores and overall macro-average F1-score.
- **Interactive HTML Report Exporter**: Added generation of a beautifully styled, self-contained, responsive HTML report package.
- **Automatic Interpretation Engine**: Provides plain-language rating (Excellent, Good, Fair, Poor) and suggestions for low-performing classes.
- **Layer Details Display**: Dialog now displays layer dimensions, CRS, data type, and band count before running.
- **CRS Mismatch Alert**: Interactive check prompts warnings if comparison/reference layers use different projections.
- **Persistent Preferences**: Saves and recovers last selected layers and output directory between QGIS runs.

### 🔧 Fixed
- **Placeholder Code Removal**: Removed legacy `"your mom"` return inside `validate_comparison` with standard NumPy array and shape validation.
- **Unused Import Removal**: Cleaned up unused imports (e.g. `QgsProject` in `geoaccuracy.py`) to reduce file footprint.
- **PEP 8 Compliance**: Resolved E501 line length issues, blank lines after decorators (E304), and comment styling (E265/E266).
