# -*- coding: utf-8 -*-
"""GDAL Raster dataset reader helper with robust exception handling."""
import os
import logging
from osgeo import gdal
from osgeo.gdalconst import GA_ReadOnly
import numpy as np

logger = logging.getLogger("GeoAccuracy")


class RasterDS(object):
    """QGIS Raster layer reader wrapper using GDAL."""

    def __init__(self, rlayer, overwrite=False):
        self.rlayer = rlayer
        self.file_path = str(rlayer.source())
        try:
            self.gdal_ds = self.__open_gdal_ds()
            self.is_valid = self.gdal_ds is not None
        except Exception as e:
            logger.error(f"Failed to initialize RasterDS: {e}")
            self.gdal_ds = None
            self.is_valid = False

    def __open_gdal_ds(self):
        """Return a GDAL datasource object with proper error handling."""
        try:
            gdal.AllRegister()

            # Check if file path is a local file and readable
            if os.path.isfile(self.file_path) and not os.access(
                self.file_path, os.R_OK
            ):
                raise PermissionError(f"File is not readable: {self.file_path}")

            img = gdal.Open(self.file_path, GA_ReadOnly)
            if img is None:
                raise IOError(f"GDAL could not open file: {self.file_path}")

            if img.RasterCount == 0:
                raise ValueError("Raster has no bands")

            return img
        except Exception as e:
            logger.error(f"Error opening GDAL dataset: {e}")
            raise

    @property
    def band_array(self):
        """Return band array with error handling."""
        if self.gdal_ds is None:
            raise RuntimeError(
                "RasterDS dataset is not valid or was not opened successfully."
            )

        try:
            img = self.gdal_ds
            bandarr = None

            for band_num in range(1, img.RasterCount + 1):
                band = img.GetRasterBand(band_num)
                barr = band.ReadAsArray()

                if barr is None:
                    raise ValueError(f"Could not read band {band_num} array data.")

                if band_num == 1:
                    bandarr = np.array([barr])
                else:
                    bandarr = np.append(bandarr, [barr], axis=0)

            return bandarr
        except Exception as e:
            logger.error(f"Error reading band array: {e}")
            raise
