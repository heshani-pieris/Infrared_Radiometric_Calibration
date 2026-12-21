#this function is used to account for the atmospheric attenuation of the IR between the source and the detector 
#this mostly affects band 1 as it falls at the edge of the largest absorption feature 
#**this is only relevant for ambient datasets**


import numpy as np

from cal_transfer_process.calculate_radiance import planck

#input filter transmission (filt) and wavelenght range (wl_um) of each band and 
#the air transmission (air_tau) and wavelength range (air_wl_um) of air attenuation data (read_airtrans_csv.py)
def air_transmittance(wl_um, filt, air_wl_um, air_tau):
    
    #interpolate to find the air transmission values at the filter wavelengths 
    tau = np.interp(wl_um, air_wl_um, air_tau, left=np.nan, right=np.nan)
    
    if np.isnan(tau).any():
        raise ValueError("Air transmission data doesn't cover the full filter range.")

    filter_int   = np.trapezoid(filt, wl_um)
    weighted_int = np.trapezoid(tau * filt, wl_um)
    
    return weighted_int / filter_int, weighted_int, filter_int, tau

#calculate the radiance emitted by the air in the line-of-sight of detector and source
def calculate_air_radiance(wl_um, filt, tau, temp):
    
    wl_m = wl_um * 1e-6
    
    T = temp + 273.15
    
    integrand = filt * (1-tau) * planck(wl_m, T)
                        
    return np.trapezoid(integrand, wl_m)   # W m^-2 sr^-1

#calculate the true radiance of the source at the source after accounting for the loss of radiance through atmospheric attenuation
def emitted_air_radiance(final_radiance, wl_um, filt, air_wl_um, air_tau, temp_air):
        
    emi_rad = [[] for _ in range(4)]

    for i in range(4):

        #transmission of the air over the filter wavelength range 
        tau_bar, _, _, tau_spec = air_transmittance(wl_um[i], filt[i], air_wl_um, air_tau)

        #radiane of air in line-of-sight
        path_rad = calculate_air_radiance(wl_um[i], filt[i], tau_spec, temp_air)

        #emitted radiance at the source 
        for rad_array, img_id in final_radiance[i]:
            emi_rad[i].append(((rad_array - path_rad) / tau_bar, img_id))

    return tuple(emi_rad)