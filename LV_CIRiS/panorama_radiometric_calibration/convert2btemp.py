from b_temp_lt import btemp_lt

def btemp_calibration(final_radiance):
    
    final_btemp = [[] for _ in range(4)]

    for band_idx in range(4):

        # Initialize the interpolator once
        interp_rad_temp = btemp_lt()[band_idx]

        # Iterate directly through the tuples (data, id) in each band
        for rad_array, img_id in final_radiance[band_idx]:
            
            # 1. Flatten the 2D array to 1D
            # 2. Apply the Brightness Temp interpolation
            # 3. Reshape back to the original (640, 49) or similar
            science_btemp = interp_rad_temp(rad_array.ravel()).reshape(rad_array.shape)
            
            # Store as a tuple
            final_btemp[band_idx].append((science_btemp, img_id))

    return tuple(final_btemp)