#this function destripes individual image slices and stitches them together 
#to create a full panorama for each band
#this is the most basic stitching method

import numpy as np
from scipy.ndimage import median_filter

def stitch_radiance_panoramas_lc(radiance_btemp):

    #container for the original and de-striped sliced columns of each band
    pan_slices = [[] for _ in range(4)]
    pan_slices_clean = [[] for _ in range(4)]
    
    #container for the original and denoised final panoramas of each band
    band_pans = [None for _ in range(4)]
    band_pans_clean = [None for _ in range(4)]

    #loop through each band
    for band_idx in range(4):

        #iterate through the tuples (data, id) in each band
        for rad_array, img_id in radiance_btemp[band_idx]:

            #use the last 20 columns for band 4, 
            #middle 20 columns for band 3 and 2, 
            #and first 20 columns for band 1
            if band_idx == 0: #band1

                pan_slice = rad_array[:, 10:30]

                #get the median row and column profiles of each slice 
                row_means = np.nanmedian(pan_slice, axis=1)
                col_means = np.nanmedian(pan_slice, axis=0)

                #apply a median filter to the row and col profiles to preserve the actual features of the scene
                #and isolate the noisy stripes 
                row_off = row_means - median_filter(row_means, size=9, mode="nearest")
                col_off = col_means - median_filter(col_means, size=9,  mode="nearest")

                #subtract the isolated stripes from each row and column of the slice
                pan_slice_clean = pan_slice - row_off[:, None] - col_off[None, :]


            elif band_idx == 1: #band2

                pan_slice = rad_array[:, 49:69]
                row_means = np.nanmedian(pan_slice, axis=1)
                col_means = np.nanmedian(pan_slice, axis=0)

                row_off = row_means - median_filter(row_means, size=7, mode="nearest")
                col_off = col_means - median_filter(col_means, size=9,  mode="nearest")

                pan_slice_clean = pan_slice - row_off[:, None] - col_off[None, :]


            elif band_idx == 2: #band3

                pan_slice = rad_array[:, 69:89]
                row_means = np.nanmedian(pan_slice, axis=1)
                col_means = np.nanmedian(pan_slice, axis=0)

                row_off = row_means - median_filter(row_means, size=7, mode="nearest")
                col_off = col_means - median_filter(col_means, size=9,  mode="nearest")

                pan_slice_clean = pan_slice - row_off[:, None] - col_off[None, :]


            elif band_idx == 3: #band4

                pan_slice = rad_array[:, -20:]
                row_means = np.nanmedian(pan_slice, axis=1)
                col_means = np.nanmedian(pan_slice, axis=0)

                row_off = row_means - median_filter(row_means, size=5, mode="nearest")
                col_off = col_means - median_filter(col_means, size=9,  mode="nearest")

                pan_slice_clean = pan_slice - row_off[:, None] - col_off[None, :]

            #collect the original and de-striped slices per band
            pan_slices[band_idx].append(pan_slice)
            pan_slices_clean[band_idx].append(pan_slice_clean)

        #reverse order before stitching as each slice needs to be attached to the right edge
        #of the following slice
        #pan_slices[band_idx] = pan_slices[band_idx][::-1]
        #pan_slices_clean[band_idx] = pan_slices_clean[band_idx][::-1]
        
        #concatenate the slices together to create the full panorama for this band
        band_pan = np.concatenate(pan_slices[band_idx], axis=1)
        band_pan_clean = np.concatenate(pan_slices_clean[band_idx], axis=1)
        
        #flip the panorama horizontally to account for the scene select mirror flip
        band_pan_flip = np.fliplr(band_pan)
        band_pan_clean_flip = np.fliplr(band_pan_clean)
        
        band_pans[band_idx] = band_pan_flip
        band_pans_clean[band_idx] = band_pan_clean_flip

    return band_pans, band_pans_clean