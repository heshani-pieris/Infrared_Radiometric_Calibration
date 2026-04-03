#function to stitch images together to create a full panorama for each band
#this is the most basic stitching method 

#arguments:
#- radiance_btemp: list of tuples for each band, where each tuple is (radiance/btemp array, image id)
#obtained from convert2radiance.py or convert2btemp.py
import numpy as np

def stitch_radiance_panoramas(radiance_btemp):

    #container for sliced columns of each band
    pan_slices = [[] for _ in range(4)]

    #container for final panoramas of each band
    band_pans = [None for _ in range(4)]

    for band_idx in range(4):

        #iterate through the tuples (data, id) in each band
        for rad_array, img_id in radiance_btemp[band_idx]:
            
            #use the last 24 columns for band 4, 
            #middle 24 columns for band 3 and 2, 
            #and first 24 columns for band 1

            if band_idx == 0: #band4
                pan_slice = rad_array[:, -24:]

            elif band_idx == 1: #band3
                pan_slice = rad_array[:, 69:93]

            elif band_idx == 2: #band2
                pan_slice = rad_array[:, 69:93]

            elif band_idx == 3: #band1
                pan_slice = rad_array[:, 0:24]
            
            pan_slices[band_idx].append(pan_slice)

        #reverse order before stitching as each slice needs to be attached to the right edge
        #of the following slice
        pan_slices[band_idx] = pan_slices[band_idx][::-1]

        #concatenate the slices together to create the full panorama for this band
        band_pan = np.concatenate(pan_slices[band_idx], axis=1)

        #flip the panorama horizontally to account for the scene select mirror flip
        band_pan = np.fliplr(band_pan)

        band_pans[band_idx] = band_pan

    return band_pans