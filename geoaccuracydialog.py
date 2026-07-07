# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoAccuracyDialog
                                 A QGIS plugin
 Generate an error matrix and measures of mapping accuracy for raster and reference data.
 ***************************************************************************/
"""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QLineEdit,
    QPushButton,
    QDialogButtonBox,
    QGroupBox,
    QSpinBox,
)
from qgis.core import QgsProject, QgsMapLayer


class GeoAccuracyDialog(QDialog):
    def __init__(self, parent=None):
        super(GeoAccuracyDialog, self).__init__(parent)
        self.setWindowTitle(self.tr("GeoAccuracy - Accuracy Assessment"))
        self.resize(480, 480)
        self.setMinimumSize(450, 450)

        # Sleek Premium Stylesheet
        self.setStyleSheet(
            """
            QDialog {
                background-color: #f8fafc;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 12px;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: #ffffff;
                color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 12px;
                padding: 0 4px;
                color: #3b82f6;
            }
            QLabel {
                color: #475569;
                font-size: 11px;
                font-weight: 500;
            }
            QComboBox {
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 20px;
                background-color: #ffffff;
                color: #1e293b;
            }
            QComboBox:hover {
                border-color: #94a3b8;
            }
            QComboBox:focus {
                border-color: #3b82f6;
            }
            QLineEdit {
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 6px 10px;
                background-color: #ffffff;
                color: #1e293b;
            }
            QLineEdit:focus {
                border-color: #3b82f6;
            }
            QSpinBox {
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 4px 8px;
                background-color: #ffffff;
                color: #1e293b;
                min-height: 20px;
            }
            QSpinBox:focus {
                border-color: #3b82f6;
            }
            QPushButton {
                background-color: #f1f5f9;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: 600;
                color: #475569;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
                border-color: #94a3b8;
                color: #1e293b;
            }
            QPushButton:pressed {
                background-color: #cbd5e1;
            }
        """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # 1. Raster Layers Selection Group Box
        layer_group = QGroupBox(self.tr("Select Input Raster Layers"), self)
        layer_layout = QVBoxLayout(layer_group)
        layer_layout.setSpacing(6)
        layer_layout.setContentsMargins(12, 12, 12, 12)

        # Reference Map selection
        layer_layout.addWidget(QLabel(self.tr("Reference Map (Ground Truth):"), self))
        self.referenceComboBox = QComboBox(self)
        self.referenceComboBox.setToolTip(
            self.tr("The ground truth or validation data (raster layer)")
        )
        layer_layout.addWidget(self.referenceComboBox)

        self.ref_info_label = QLabel(self)
        self.ref_info_label.setStyleSheet(
            "color: #64748b; font-size: 10px; padding-left: 2px;"
        )
        layer_layout.addWidget(self.ref_info_label)

        layer_layout.addSpacing(4)

        # Comparison Map selection
        layer_layout.addWidget(
            QLabel(self.tr("Comparison Map (Classification Map):"), self)
        )
        self.comparisonComboBox = QComboBox(self)
        self.comparisonComboBox.setToolTip(
            self.tr("The classified map being validated (raster layer)")
        )
        layer_layout.addWidget(self.comparisonComboBox)

        self.comp_info_label = QLabel(self)
        self.comp_info_label.setStyleSheet(
            "color: #64748b; font-size: 10px; padding-left: 2px;"
        )
        layer_layout.addWidget(self.comp_info_label)

        layer_layout.addSpacing(6)

        # Live Status Card for Spatial Alignment
        self.status_label = QLabel(self)
        self.status_label.setWordWrap(True)
        self.status_label.setText(self.tr("Select layers to analyze alignment."))
        self.status_label.setStyleSheet(
            "color: #64748b; font-weight: bold; background-color: #f1f5f9; "
            "border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px;"
        )
        layer_layout.addWidget(self.status_label)

        layout.addWidget(layer_group)

        # 2. Analysis Settings Group Box
        settings_group = QGroupBox(self.tr("Analysis Settings"), self)
        settings_layout = QHBoxLayout(settings_group)
        settings_layout.setContentsMargins(12, 12, 12, 12)

        nodata_label = QLabel(self.tr("Unclassified (NoData) Value:"), self)
        nodata_label.setToolTip(
            self.tr(
                "Pixels with this value in either raster are ignored in calculations."
            )
        )
        settings_layout.addWidget(nodata_label)

        self.noDataSpinBox = QSpinBox(self)
        self.noDataSpinBox.setRange(-32768, 65535)
        self.noDataSpinBox.setValue(0)
        self.noDataSpinBox.setToolTip(
            self.tr(
                "Integer representing unclassified/background pixels (default is 0)"
            )
        )
        settings_layout.addWidget(self.noDataSpinBox)
        settings_layout.addStretch()

        layout.addWidget(settings_group)

        # 3. Output File Path Selection Group Box
        output_group = QGroupBox(self.tr("Output Configuration"), self)
        output_layout = QVBoxLayout(output_group)
        output_layout.setContentsMargins(12, 12, 12, 12)
        output_layout.setSpacing(6)

        output_layout.addWidget(
            QLabel(self.tr("Save confusion matrix CSV and HTML Report to:"), self)
        )
        file_layout = QHBoxLayout()
        self.outFileLineEdit = QLineEdit(self)
        self.outFileLineEdit.setPlaceholderText("Select folder and filename...")
        self.outFileLineEdit.setToolTip(
            self.tr(
                "The path where the confusion matrix CSV and HTML report will be saved"
            )
        )
        file_layout.addWidget(self.outFileLineEdit)

        self.outFileSelectButton = QPushButton(self.tr("Browse..."), self)
        file_layout.addWidget(self.outFileSelectButton)
        output_layout.addLayout(file_layout)

        layout.addWidget(output_group)

        layout.addSpacing(5)

        # Standard dialog buttons
        self.buttonBox = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel, Qt.Horizontal, self
        )
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addWidget(self.buttonBox)

        # Hook up dynamic UX updates
        self.referenceComboBox.currentIndexChanged.connect(
            self.validate_and_update_info
        )
        self.comparisonComboBox.currentIndexChanged.connect(
            self.validate_and_update_info
        )
        self.outFileLineEdit.textChanged.connect(self.validate_and_update_info)

        # Initial validation trigger
        self.validate_and_update_info()

    def validate_and_update_info(self):
        self.update_layer_info()
        alignment_ok = self.check_raster_alignment()
        file_ok = bool(self.outFileLineEdit.text().strip())
        ref_ok = self.referenceComboBox.currentIndex() != -1
        comp_ok = self.comparisonComboBox.currentIndex() != -1

        ok_btn = self.buttonBox.button(QDialogButtonBox.Ok)
        if ok_btn:
            ok_btn.setEnabled(ref_ok and comp_ok and file_ok and alignment_ok)

    def data_type_to_string(self, data_type):
        """Map QGis.DataType int value to a human-readable string."""
        mapping = {
            0: "Unknown",
            1: "Byte",
            2: "UInt16",
            3: "Int16",
            4: "UInt32",
            5: "Int32",
            6: "Float32",
            7: "Float64",
            8: "CInt16",
            9: "CInt32",
            10: "CFloat32",
            11: "CFloat64",
        }
        try:
            return mapping.get(int(data_type), "Unknown")
        except Exception:
            return str(data_type)

    def update_layer_info(self):
        """Display dimensions, CRS, data type, and band count of selected layers."""
        ref_layer = self.layerFromComboBox(self.referenceComboBox)
        if ref_layer:
            crs_name = ref_layer.crs().authid() or ref_layer.crs().description()
            w = ref_layer.width()
            h = ref_layer.height()
            bands = ref_layer.bandCount()
            d_type = ref_layer.dataProvider().dataType(1)
            type_str = self.data_type_to_string(d_type)
            self.ref_info_label.setText(
                f"Dimensions: {w}x{h} | CRS: {crs_name} | Type: {type_str} | Bands: {bands}"
            )

            # Auto-detect NoData value if possible
            try:
                nodata = ref_layer.dataProvider().sourceNoDataValue(1)
                if nodata is not None and -32768 <= nodata <= 65535:
                    self.noDataSpinBox.blockSignals(True)
                    self.noDataSpinBox.setValue(int(nodata))
                    self.noDataSpinBox.blockSignals(False)
            except Exception:
                pass
        else:
            self.ref_info_label.setText(self.tr("No layer selected"))

        comp_layer = self.layerFromComboBox(self.comparisonComboBox)
        if comp_layer:
            crs_name = comp_layer.crs().authid() or comp_layer.crs().description()
            w = comp_layer.width()
            h = comp_layer.height()
            bands = comp_layer.bandCount()
            d_type = comp_layer.dataProvider().dataType(1)
            type_str = self.data_type_to_string(d_type)
            self.comp_info_label.setText(
                f"Dimensions: {w}x{h} | CRS: {crs_name} | Type: {type_str} | Bands: {bands}"
            )
        else:
            self.comp_info_label.setText(self.tr("No layer selected"))

    def check_raster_alignment(self):
        """Analyze layers for spatial alignment and update the live status card."""
        ref_layer = self.layerFromComboBox(self.referenceComboBox)
        comp_layer = self.layerFromComboBox(self.comparisonComboBox)

        if not ref_layer or not comp_layer:
            self.status_label.setText(self.tr("Select layers to analyze alignment."))
            self.status_label.setStyleSheet(
                "color: #64748b; font-weight: bold; background-color: #f1f5f9; "
                "border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px;"
            )
            return False

        # 1. Check shapes (critical block)
        ref_w, ref_h = ref_layer.width(), ref_layer.height()
        comp_w, comp_h = comp_layer.width(), comp_layer.height()

        if ref_w != comp_w or ref_h != comp_h:
            self.status_label.setText(
                f"❌ Dimension Mismatch: {ref_w}x{ref_h} vs {comp_w}x{comp_h}.\n"
                f"Resampling or alignment is required."
            )
            self.status_label.setStyleSheet(
                "color: #b91c1c; font-weight: bold; background-color: #fef2f2; "
                "border: 1px solid #fca5a5; border-radius: 6px; padding: 8px;"
            )
            return False

        # 2. Check CRS (warning)
        ref_crs = ref_layer.crs().authid() or "Unknown"
        comp_crs = comp_layer.crs().authid() or "Unknown"
        if ref_crs != comp_crs:
            self.status_label.setText(
                f"⚠️ CRS Mismatch: {ref_crs} vs {comp_crs}.\n"
                f"Direct comparison may yield incorrect spatial results."
            )
            self.status_label.setStyleSheet(
                "color: #b45309; font-weight: bold; background-color: #fffbeb; "
                "border: 1px solid #fde68a; border-radius: 6px; padding: 8px;"
            )
            return True

        # 3. Check Extents (warning)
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
            self.status_label.setText(
                self.tr(
                    "⚠️ Extent Mismatch: Spatial boundaries do not align geographically."
                )
            )
            self.status_label.setStyleSheet(
                "color: #b45309; font-weight: bold; background-color: #fffbeb; "
                "border: 1px solid #fde68a; border-radius: 6px; padding: 8px;"
            )
            return True

        # Perfect alignment!
        self.status_label.setText(self.tr("✅ Spatial Alignment & Dimensions Match."))
        self.status_label.setStyleSheet(
            "color: #15803d; font-weight: bold; background-color: #f0fdf4; "
            "border: 1px solid #bbf7d0; border-radius: 6px; padding: 8px;"
        )
        return True

    def initLayerCombobox(self, combobox, default_value):
        combobox.clear()
        project = QgsProject.instance()
        for layer_id, layer in project.mapLayers().items():
            if layer.type() == QgsMapLayer.RasterLayer:
                combobox.addItem(layer.name(), layer_id)

        # Attempt to match by ID
        idx = combobox.findData(default_value)
        if idx != -1:
            combobox.setCurrentIndex(idx)
        else:
            # Fallback to match by Name
            idx = combobox.findText(default_value)
            if idx != -1:
                combobox.setCurrentIndex(idx)
        self.validate_and_update_info()

    def layerFromComboBox(self, combobox):
        layer_id = combobox.currentData()
        if not layer_id:
            return None
        return QgsProject.instance().mapLayer(layer_id)
