#this function creates radiance -> brightness temperature look-up tables (interpolators) for each band

import numpy as np
from scipy.interpolate import interp1d

from cal_transfer_process.calculate_radiance import calculate_radiance

#input the wavelength range and transmissions from each band's filter excel sheet
def btemp_lt(wl_um, filt):
    
    #list to hold btemp LUT interpolator functions for each band
    rad_temp_interp_funcs = [[] for _ in range(4)]
    
    emissivity = 1

    #in units C
    temp_array = np.arange(-270, 1005, 5)
    
    for i in range(4):
        
        #obtain the blackbody radiance across the temperature range 
        apparent_rad = np.array([
            calculate_radiance(wl_um[i], filt[i], T, emissivity) for T in temp_array
        ])

        #create an interpolator function for radiance -> brightness temperature
        interp_rad_temp = interp1d(apparent_rad, temp_array, bounds_error=False, fill_value=np.nan)
        
        rad_temp_interp_funcs[i] = interp_rad_temp

    return rad_temp_interp_funcs