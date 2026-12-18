#this function calculates the gain for each band using the first UCS and HCS images of the sequence
#this is the method that should be followed for lunar datasets
#but this does not work for ambient/lab datasets as the HCS does not work as expected in these conditions (due to convection)
#for those, load the TVAC-derived gain instead (see main script LV_CIRiS_final_piepline.py)

import numpy as np


from group_img_blocks import group_img_blocks
from cal_transfer_process.calculate_radiance import calculate_radiance



#this function is used to pick out one type of calibration source;
#group into blocks if necessary (e.g., if there are multiple UCS images with consecutive IDs);
#then average the DN and temperature of the first block for the calibration source type 
#this function may be unnecessary for the lunar datasets as there may only be one image per scene 

def first_block_mean(frames, cal_type, max_gap=1):

    #first filter the frames to only include those of the specified calibration source type (cal_type)
    #then sort the filtered frames by image ID (item[2])
    #f[0] - image array, f[1] - calibration source, f[2] - img ID, f[3], f[4] - temperatures from the two sensors
    selected = sorted([f for f in frames if f[1] == cal_type], key=lambda f: f[2])
    block = group_img_blocks(selected, max_gap)[0]

    #calculate the mean DN and mean temperature of the first block
    dn = np.mean([f[0] for f in block], axis=0)
    temp = np.mean([(f[3] + f[4]) / 2 for f in block])   
    
    return dn, temp



#this function calculates the gain for each band using the first UCS and HCS images of the sequence
#the radiances of the images are calculated using the Planck function and the cal-transfer slopes and intercepts

def calculate_gain(cal_img, wl_um, filt,
                 ucs_slopemaps, ucs_intcptmaps, hcs_slopemaps, hcs_intcptmaps,
                 emissivity=0.9981):
    
    #the gains are saved separately for each band
    gains = []
    
    for i in range(4):

        # Average the DN and temperature of each source's first block
        ucs_dn, ucs_temp = first_block_mean(cal_img[i], 1)
        hcs_dn, hcs_temp = first_block_mean(cal_img[i], 2)
        
        print(f"Band {i}: UCS T = {ucs_temp:.3f} C, HCS T = {hcs_temp:.3f} C")

        # Apparent radiance → true radiance via the cal-transfer maps
        ucs_rad = calculate_radiance(wl_um[i], filt[i], ucs_temp, emissivity) * ucs_slopemaps[i] + ucs_intcptmaps[i]
        hcs_rad = calculate_radiance(wl_um[i], filt[i], hcs_temp, emissivity) * hcs_slopemaps[i] + hcs_intcptmaps[i]

        gains.append((ucs_rad - hcs_rad) / (ucs_dn - hcs_dn))

    return gains