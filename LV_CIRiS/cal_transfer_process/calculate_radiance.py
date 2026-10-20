#function to calculate blackbody radiance of external source (and apparent radiance of onboard calibration sources)
#read_filter_excel.py must be run first in the main script to create the spec_interp function that is passed in here
#arguments:
#- spec_interp: the interpolating function for the filter response curve obtained from read_filter_excel.py
#- temp: temperature of the calibration source in degrees Celsius
#- lambda1: lower wavelength limit of filter range in microns
#- lambda2: upper wavelength limit of filter range in microns
#- emissivity: emissivity of the calibration source (between 0 and 1)
#returns:
#- radiance: the calculated radiance in W m^-2 sr^-1

#%%
import numpy as np
from scipy.integrate import quad


def calculate_radiance(spec_interp, window_interp, temp, lambda1, lambda2, emissivity):


    def integral_func(wl, T):
    
        h = 6.626e-34
        c = 2.998e8
        kb = 1.381e-23

        planck = ((2 * h * c**2) / wl**5) / (np.exp((h * c) / (wl * kb * T)) - 1)

        # Convert wl from meters → microns to match spec_interp
        wl_um = wl * 1e6
        
        return planck * spec_interp(wl_um) * window_interp(wl_um)
    

    T = temp + 273.15 #convert from c to K
    
    radiance, error = quad(integral_func, lambda1, lambda2, args=(T,), limit=5000)
    #print(temp)
    #print(f"Integrated radiance: {radiance:.3e} W m^-2 sr^-1, error estimate: {error:.3e} ({error/radiance:.2%})")

    #multiply radiance by the emissivity of the external blackbody source
    return(radiance * emissivity)


