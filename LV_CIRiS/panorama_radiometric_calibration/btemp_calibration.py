#this function converts calibrated radiance images to brightness temperature using a LUT for each band

from btemp_lt import btemp_lt

#input the final radiance tuples (final radiance, image id) container of four bands, the wavelengths (wl_um), and the transmissions(filt) from the filter excel
def btemp_calibration(final_radiance, wl_um, filt):

    final_btemp = [[] for _ in range(4)]

    #call the btemp_lt function to create the LUTs for each band
    luts = btemp_lt(wl_um, filt) 
    
    for band_idx in range(4):

        #get the LUT interpolator for the current band
        interp_rad_temp = luts[band_idx]  

        for rad_array in final_radiance[band_idx]:

            flat_rad = rad_array.ravel()

            #extract the temperature for the corresponding radiance value and reset shape of 2d array
            science_btemp = interp_rad_temp(flat_rad).reshape(rad_array.shape)
                        
            final_btemp[band_idx].append(science_btemp)
        
    return tuple(final_btemp)
