#function to calculate blackbody radiance of external source (and apparent radiance of onboard calibration sources)

#arguments:
#- wl_um: wavelength column from filter function excel sheet
#- filt: response column from filter function excel sheet
#- temp: temperature of the calibration source in degrees Celsius
#- emissivity: emissivity of the calibration source (between 0 and 1)
#returns:
#- radiance: the calculated radiance in W m^-2 sr^-1


import numpy as np
from scipy.constants import h, c, k as kb


def planck(wl_m, T):
    
    return (2*h*c**2 / wl_m**5) / np.expm1(h*c / (wl_m*kb*T))


def calculate_radiance(wl_um, filt, temp, emissivity):
    
    #Convert wl from meters → microns to match filter function units
    wl_m = wl_um * 1e-6
    
    T = temp + 273.15 #convert from c to K
    
    integrand = filt * (emissivity * planck(wl_m, T))
                        
    return np.trapezoid(integrand, wl_m)   # W m^-2 sr^-1



