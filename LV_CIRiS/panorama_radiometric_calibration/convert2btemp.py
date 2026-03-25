#this function uses the btemp lut interpolators from b_temp_lt.py and converts
#the radiance data from convert2radiance.py to brightness temperatures

from b_temp_lt import btemp_lt

def btemp_calibration(final_radiance):
    
    final_btemp = [[] for _ in range(4)]

    for band_idx in range(4):

        #initialize the interpolator for the current band
        interp_rad_temp = btemp_lt()[band_idx]

        #iterate through the tuples (data, id) in each band
        for rad_array, img_id in final_radiance[band_idx]:
            
            #flatten the 2D array to 1D
            #apply the Brightness Temp interpolation
            #reshape back to the original 2D shape
            science_btemp = interp_rad_temp(rad_array.ravel()).reshape(rad_array.shape)
            
            #append the btemps and corresponding image ids to correct band position in list
            final_btemp[band_idx].append((science_btemp, img_id))

    return tuple(final_btemp)