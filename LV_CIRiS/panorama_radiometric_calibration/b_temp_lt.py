import sys
import os
import numpy as np

# Get the directory of the current script (scripts/)
current_dir = os.path.dirname(os.path.abspath(__file__))

# Get the parent directory (Project_Root/)
parent_dir = os.path.dirname(current_dir)

# Add the parent directory to sys.path
sys.path.append(parent_dir)

from cal_transfer_process.calculate_radiance import calculate_radiance
from cal_transfer_process.read_filter_excel import read_filter_excel
from scipy.interpolate import interp1d

def btemp_lt():

    lambda_ranges = [(9e-6, 1.5e-5), (7e-6, 8.6e-6), (6.8e-6, 8.2e-6), (6.5e-6, 8e-6)]  # Example wavelength ranges for each band

    transmission_funcs = [
        read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7),
        read_filter_excel('../filter_functions', 'Band3_LV-CIRIS.xlsx', '26', 9),
        read_filter_excel('../filter_functions', 'Band2_LV-CIRIS.xlsx', '24', 9),
        read_filter_excel('../filter_functions', 'Band1_LV-CIRIS.xlsx', '14', 9)
    ]

    emissivity = 0.9981

    rad_temp_interp_funcs = [[] for _ in range(4)]

    temp_array = np.arange(-270, 1005, 5)

    vec_calculate_rad = np.vectorize(calculate_radiance)

    for i in range(4):
        # Calculate the apparent radiance for the entire temperature range for band i
        apparent_rad = vec_calculate_rad(transmission_funcs[i], temp_array, lambda_ranges[i][0], lambda_ranges[i][1], emissivity)

        interp_rad_temp = interp1d(apparent_rad, temp_array, bounds_error=False, fill_value=np.nan)

        rad_temp_interp_funcs[i] = interp_rad_temp
        
    return rad_temp_interp_funcs