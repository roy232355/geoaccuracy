# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoAccuracy
                                 A QGIS plugin
 Generate an error matrix and measures of mapping accuracy for raster and reference data.
                             -------------------
        copyright            : (C) 2014 by Jared Kibele
        email                : jkibele@gmail.com
 ***************************************************************************/
"""
import os
import os.path
import datetime
import numpy as np
from qgis.PyQt.QtCore import QSettings, Qt, QUrl
from qgis.PyQt.QtWidgets import QAction, QFileDialog, QMessageBox, QApplication
from qgis.PyQt.QtGui import QIcon, QDesktopServices
from qgis.core import Qgis

# Fallback imports supporting QGIS plugin environment and local unit testing
try:
    from GeoAccuracy.geoaccuracydialog import GeoAccuracyDialog
    from GeoAccuracy.raster_handling import RasterDS
    from GeoAccuracy.error_matrix import error_matrix
except ImportError:
    from .geoaccuracydialog import GeoAccuracyDialog
    from .raster_handling import RasterDS
    from .error_matrix import error_matrix


def get_plugin_version():
    """Retrieve the plugin version dynamically from metadata.txt."""
    try:
        metadata_path = os.path.join(os.path.dirname(__file__), "metadata.txt")
        if os.path.exists(metadata_path):
            import configparser

            config = configparser.ConfigParser()
            config.read(metadata_path, encoding="utf-8")
            return config.get("general", "version", fallback="1.0.0")
    except Exception:
        pass
    return "1.0.0"


class GeoAccuracy(object):

    def __init__(self, iface):
        # Save reference to the QGIS interface
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)

        # Create the dialog and keep reference
        self.dlg = GeoAccuracyDialog()

    def initGui(self):
        # Create action that will start plugin configuration
        icon_path = os.path.join(self.plugin_dir, "icon.png")
        self.action = QAction(
            QIcon(icon_path),
            self.dlg.tr("Accuracy Assessment"),
            self.iface.mainWindow(),
        )
        # connect the action to the run method
        self.action.triggered.connect(self.run)

        # Add toolbar button and menu item
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(self.dlg.tr("&Accuracy Assessment"), self.action)

        # Hook the select button to a file dialog
        self.dlg.outFileSelectButton.clicked.connect(self.showFileSelectDialog)

    def showFileSelectDialog(self):
        settings = QSettings()
        default_dir = settings.value(
            "GeoAccuracy/last_output_dir", os.path.expanduser("~")
        )
        fname, _ = QFileDialog.getSaveFileName(
            self.dlg, self.dlg.tr("Save CSV File"), default_dir, "CSV Files (*.csv)"
        )
        if fname:
            self.dlg.outFileLineEdit.setText(fname)

    def unload(self):
        # Remove the plugin menu item and icon
        self.iface.removePluginMenu(self.dlg.tr("&Accuracy Assessment"), self.action)
        self.iface.removeToolBarIcon(self.action)

    # run method that performs all the real work
    def run(self):
        # Load user settings/preferences
        settings = QSettings()
        last_dir = settings.value("GeoAccuracy/last_output_dir", "")
        last_ref = settings.value("GeoAccuracy/last_ref_layer", "")
        last_comp = settings.value("GeoAccuracy/last_comp_layer", "")

        # populate the combo boxes with loaded layers
        self.dlg.initLayerCombobox(self.dlg.referenceComboBox, last_ref)
        self.dlg.initLayerCombobox(self.dlg.comparisonComboBox, last_comp)

        # Set default output file path if we have a saved directory
        if last_dir and not self.dlg.outFileLineEdit.text().strip():
            self.dlg.outFileLineEdit.setText(
                os.path.join(last_dir, "accuracy_matrix.csv")
            )

        # show the dialog
        self.dlg.show()
        # Run the dialog event loop
        result = self.dlg.exec_()

        # See if OK was pressed
        if result == 1:
            ref_layer = self.dlg.layerFromComboBox(self.dlg.referenceComboBox)
            comp_layer = self.dlg.layerFromComboBox(self.dlg.comparisonComboBox)

            if not ref_layer or not comp_layer:
                QMessageBox.warning(
                    self.dlg,
                    self.dlg.tr("Warning"),
                    self.dlg.tr(
                        "Please select both reference and comparison raster layers."
                    ),
                )
                return

            filename = self.dlg.outFileLineEdit.text().strip()
            if not filename:
                QMessageBox.warning(
                    self.dlg,
                    self.dlg.tr("Warning"),
                    self.dlg.tr(
                        "Please specify a valid path to save the output CSV matrix."
                    ),
                )
                return

            # Check CRS compatibility
            if ref_layer.crs() != comp_layer.crs():
                reply = QMessageBox.question(
                    self.dlg,
                    self.dlg.tr("CRS Mismatch Warning"),
                    self.dlg.tr(
                        "The reference layer and comparison layer have different Coordinate Reference Systems.\n\n"
                        f"Reference CRS: {ref_layer.crs().authid()}\n"
                        f"Comparison CRS: {comp_layer.crs().authid()}\n\n"
                        "This may lead to spatial misalignment. Do you want to proceed anyway?"
                    ),
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                if reply == QMessageBox.No:
                    return

            # Check Extents compatibility
            ref_ext = ref_layer.extent()
            comp_ext = comp_layer.extent()
            tol_x = ref_layer.rasterUnitsPerPixelX() * 1e-2
            tol_y = ref_layer.rasterUnitsPerPixelY() * 1e-2
            x_min_ok = abs(ref_ext.xMinimum() - comp_ext.xMinimum()) < tol_x
            x_max_ok = abs(ref_ext.xMaximum() - comp_ext.xMaximum()) < tol_x
            y_min_ok = abs(ref_ext.yMinimum() - comp_ext.yMinimum()) < tol_y
            y_max_ok = abs(ref_ext.yMaximum() - comp_ext.yMaximum()) < tol_y
            extents_match = x_min_ok and x_max_ok and y_min_ok and y_max_ok
            if not extents_match:
                reply = QMessageBox.question(
                    self.dlg,
                    self.dlg.tr("Extent Mismatch Warning"),
                    self.dlg.tr(
                        "The reference and comparison layers do not have matching geographic extents.\n\n"
                        "This may lead to spatial misalignment or unaligned comparisons. "
                        "Do you want to proceed anyway?"
                    ),
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                if reply == QMessageBox.No:
                    return

            # Set override wait cursor for processing feedback
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                # Get RasterDS objects to access GDAL band arrays
                try:
                    ref_ds = RasterDS(ref_layer)
                    comp_ds = RasterDS(comp_layer)
                except Exception as e:
                    QApplication.restoreOverrideCursor()
                    QMessageBox.critical(
                        self.dlg,
                        self.dlg.tr("Error"),
                        self.dlg.tr(f"Failed to load datasets: {str(e)}"),
                    )
                    return

                if ref_ds.gdal_ds is None or comp_ds.gdal_ds is None:
                    QApplication.restoreOverrideCursor()
                    QMessageBox.critical(
                        self.dlg,
                        self.dlg.tr("Error"),
                        self.dlg.tr(
                            "Could not read one or both raster datasets. "
                            "Ensure they are valid local raster files."
                        ),
                    )
                    return

                # Check for multiple bands and warn the user
                if ref_ds.gdal_ds.RasterCount > 1 or comp_ds.gdal_ds.RasterCount > 1:
                    QApplication.restoreOverrideCursor()
                    msg = []
                    if ref_ds.gdal_ds.RasterCount > 1:
                        msg.append(
                            f"Reference layer has {ref_ds.gdal_ds.RasterCount} bands."
                        )
                    if comp_ds.gdal_ds.RasterCount > 1:
                        msg.append(
                            f"Comparison layer has {comp_ds.gdal_ds.RasterCount} bands."
                        )
                    msg.append(
                        "Only the first band will be analyzed. Do you want to proceed?"
                    )

                    reply = QMessageBox.warning(
                        self.dlg,
                        self.dlg.tr("Multiple Bands Detected"),
                        self.dlg.tr("\n".join(msg)),
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.Yes,
                    )
                    if reply == QMessageBox.No:
                        return
                    QApplication.setOverrideCursor(Qt.WaitCursor)

                ref_arr = ref_ds.band_array[0]
                comp_arr = comp_ds.band_array[0]

                # Check for shape mismatches
                if ref_arr.shape != comp_arr.shape:
                    QApplication.restoreOverrideCursor()
                    QMessageBox.critical(
                        self.dlg,
                        self.dlg.tr("Dimension Mismatch"),
                        self.dlg.tr(
                            f"Reference map ({ref_arr.shape[0]}x{ref_arr.shape[1]}) and "
                            f"Comparison map ({comp_arr.shape[0]}x{comp_arr.shape[1]}) "
                            f"have different dimensions.\n\n"
                            f"Please align or resample the rasters before comparing."
                        ),
                    )
                    return

                # Get custom NoData value from settings
                nodata_val = self.dlg.noDataSpinBox.value()

                # Compare non-zero values (excluding unclassified value in both layers)
                idx = np.where((ref_arr != nodata_val) & (comp_arr != nodata_val))
                if len(idx[0]) == 0:
                    QApplication.restoreOverrideCursor()
                    QMessageBox.warning(
                        self.dlg,
                        self.dlg.tr("Warning"),
                        self.dlg.tr(
                            "No overlapping classified pixels found between layers."
                        ),
                    )
                    return

                # Calculate and save error matrix
                try:
                    em = error_matrix(
                        ref_arr[idx], comp_arr[idx], unclassified=nodata_val
                    )
                    em.title = f"{ref_layer.name()} (ref) vs. {comp_layer.name()}"

                    # Compile metadata report header
                    plugin_ver = get_plugin_version()
                    metadata = {
                        "Analysis Date": datetime.datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        ),
                        "QGIS Version": Qgis.QGIS_VERSION.split("-")[0],
                        "Plugin Name": "GeoAccuracy",
                        "Plugin Version": plugin_ver,
                        "Reference Layer Name": ref_layer.name(),
                        "Reference Layer Source": ref_layer.source(),
                        "Comparison Layer Name": comp_layer.name(),
                        "Comparison Layer Source": comp_layer.source(),
                    }

                    # Save both CSV matrix and companion HTML Report Package
                    em.save_csv(filename, metadata=metadata)

                    html_filename = os.path.splitext(filename)[0] + "_report.html"
                    em.save_html(html_filename, metadata=metadata)

                    # Save user preferences
                    settings.setValue(
                        "GeoAccuracy/last_output_dir", os.path.dirname(filename)
                    )
                    settings.setValue("GeoAccuracy/last_ref_layer", ref_layer.id())
                    settings.setValue("GeoAccuracy/last_comp_layer", comp_layer.id())

                    QApplication.restoreOverrideCursor()

                    # Success preview message box with direct URL launch options
                    msgBox = QMessageBox(self.dlg)
                    msgBox.setIcon(QMessageBox.Information)
                    msgBox.setWindowTitle(self.dlg.tr("Success"))
                    msgBox.setText(
                        self.dlg.tr("Accuracy Assessment completed successfully!")
                    )
                    msgBox.setInformativeText(
                        f"Overall Accuracy: {em.overall_accuracy:.1f}%\n"
                        f"Cohen's Kappa: {em.kappa:.3f}\n"
                        f"Balanced Accuracy: {em.balanced_accuracy:.1f}%\n"
                        f"Matthews Corr (MCC): {em.mcc:.3f}\n"
                        f"Macro F1-Score: {em.macro_f1:.1f}%\n\n"
                        f"CSV Output: {filename}\n"
                        f"HTML Report: {html_filename}"
                    )

                    open_report_btn = msgBox.addButton(
                        self.dlg.tr("Open HTML Report"), QMessageBox.ActionRole
                    )
                    open_folder_btn = msgBox.addButton(
                        self.dlg.tr("Open Folder"), QMessageBox.ActionRole
                    )
                    msgBox.addButton(QMessageBox.Ok)

                    msgBox.exec_()

                    if msgBox.clickedButton() == open_report_btn:
                        QDesktopServices.openUrl(QUrl.fromLocalFile(html_filename))
                    elif msgBox.clickedButton() == open_folder_btn:
                        QDesktopServices.openUrl(
                            QUrl.fromLocalFile(os.path.dirname(filename))
                        )

                except Exception as e:
                    QApplication.restoreOverrideCursor()
                    QMessageBox.critical(
                        self.dlg,
                        self.dlg.tr("Error"),
                        self.dlg.tr(
                            f"An error occurred while compiling results: {str(e)}"
                        ),
                    )
            except Exception as e:
                QApplication.restoreOverrideCursor()
                QMessageBox.critical(
                    self.dlg,
                    self.dlg.tr("Error"),
                    self.dlg.tr(f"Unexpected error: {str(e)}"),
                )
