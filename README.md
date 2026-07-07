# GeoAccuracy QGIS Plugin

**GeoAccuracy** is a professional accuracy assessment QGIS plugin designed to compare classified raster maps (e.g., land cover classification) against reference raster maps (e.g., ground truth data). 

It generates a detailed confusion matrix (error matrix) and compiles key mapping accuracy statistics, helping GIS analysts and remote sensing researchers interpret classification quality, export standard-compliant reports, and diagnose classification deficiencies.

---

## 🌟 Key Features

* **Advanced Mapping Metrics**:
  * **Overall Accuracy (OA)**: Percentage of correctly classified pixels.
  * **Cohen's Kappa**: Classification agreement corrected for chance.
  * **Balanced Accuracy**: Arithmetic mean of recalls, ideal for highly imbalanced class distributions.
  * **Matthews Correlation Coefficient (MCC)**: High-quality multiclass correlation metric.
  * **Macro F1-Score**: Overall classification harmonic mean across all classes.
  * **Per-Class user's accuracy (Precision), producer's accuracy (Recall), and F1-scores**.
* **Automatic Interpretation Engine**:
  * Evaluates overall classification rating (Excellent, Good, Fair, Poor).
  * Automatically flags categories with low F1-scores and provides actionable suggestions (e.g., collecting more training samples).
* **One-Click Report Package**:
  * Exports both a standard-compliant **CSV confusion matrix** and a premium, responsive **HTML Assessment Report** featuring interactive styles and tables.
* **Friendly UX**:
  * Automatically displays layer dimensions, Coordinate Reference Systems (CRS), data type, and band count prior to processing.
  * Warns users in case of CRS mismatches.
  * Persists output directory and selected layers between QGIS runs.

---

## 🚀 Quick Start Guide

1. Open a QGIS project containing your **Reference raster** (ground truth) and your **Comparison raster** (classified map).
2. Click the **GeoAccuracy** toolbar icon or select `Plugins > Accuracy Assessment` from the menu.
3. In the dialog:
   * Select your **Reference Map** raster.
   * Select your **Comparison Map** raster.
   * Specify a file path to save the output CSV matrix.
4. Click **OK**.
5. Upon successful completion, the plugin saves a CSV matrix and a companion HTML report (`_report.html`) to your specified folder.

---

## 💻 Requirements

* **QGIS Version**: `3.28` LTR or higher (up to `4.99`).
* **Python**: `3.8` or higher.
* **Dependencies**: NumPy and GDAL (pre-installed inside standard QGIS installations).

---

## 📄 License

This plugin is licensed under the GPL v2 or later.
