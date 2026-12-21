import numpy as np
import sys
import os
import matplotlib.pyplot as plt
# Get the directory of the current script (scripts/)
current_dir = os.path.dirname(os.path.abspath(__file__))

# Get the parent directory (Project_Root/)
parent_dir = os.path.dirname(current_dir)

# Add the parent directory to sys.path
sys.path.append(parent_dir)

from cal_transfer_process.read_filter_excel import read_filter_excel    
from cal_transfer_process.calculate_radiance import calculate_radiance
from cal_transfer_process.ubol_window import read_ubol_window


from scipy.interpolate import interp1d

func4 = read_filter_excel('../filter_functions', 'Band4_LV-CIRIS.xlsx', '1', 7)
window_interp = read_ubol_window('../filter_functions', 'ubol_window_transmission.xlsx', 'Sheet1')

lambda4_start = 9e-6
lambda4_end = 1.45e-5

temp = 85.56388434

#25.758216343238328

emissivity = 1

rad_no_window = calculate_radiance(
    func4,
    lambda x: 1,
    temp,
    lambda4_start,
    lambda4_end,
    1
)

rad_with_window = calculate_radiance(
    func4,
    window_interp,
    temp,
    lambda4_start,
    lambda4_end,
    1
)

print("No window:", rad_no_window)
print("With window:", rad_with_window)
print("Ratio:", rad_with_window / rad_no_window)


temp_array = np.arange(-270, 1005, 5)

vec_calculate_rad = np.vectorize(calculate_radiance)


#calculate the apparent radiance for the entire temperature range for band i
apparent_rad = vec_calculate_rad(func4, temp_array, lambda4_start, 1.5e-5, 1)

interp_rad_temp = interp1d(apparent_rad, temp_array, bounds_error=False, fill_value=np.nan)

print(f"Brightness temperature for Band 4 at {temp}°C: {interp_rad_temp(79.43):.3e} °C")

rad_array = np.arange(0, 305, 5)
plt.figure()

plt.plot(rad_array, interp_rad_temp(rad_array))

plt.show()