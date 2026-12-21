# Shared constants for the LV-CIRiS calibration pipeline.

# Detector column ranges (start, end) for bands 1-4. Columns refer to images
# after the transpose in sort_images (filters run vertically); 480 columns total.
BANDS = [(0, 77), (77, 240), (240, 403), (403, 480)]

# Emissivity of the UCS and HCS calibration sources.
CAL_EMISSIVITY = 0.9981